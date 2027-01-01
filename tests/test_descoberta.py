"""Falha de descoberta do catálogo vira erro do ``sync`` e do ``check`` (sem rede)."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import conftest
import pytest
from quantilica.cli import discovery
from quantilica.cli.sdk import CheckPlanItem, FetcherApp
from typer.testing import CliRunner

from ons_fetcher import catalog
from ons_fetcher.constants import R1_DATASETS_META
from ons_fetcher.plugin import EXPECTED_EMPTY_GROUPS, app, fetcher

runner = CliRunner()


@pytest.fixture(autouse=True)
def estado_limpo() -> None:
    """O app é um singleton: ``list``/``check`` de outros testes anotam falhas."""
    fetcher.discovery.pending.clear()
    catalog._FAILURES.clear()


@pytest.fixture
def renomeados(monkeypatch: pytest.MonkeyPatch) -> set[str]:
    """Diretórios do bucket cujos objetos o ONS 'renomeou' (o padrão não casa)."""
    quebrados: set[str] = set()

    def keys(s3_dir: str) -> list[dict[str, Any]]:
        if s3_dir in quebrados:
            return [
                {"name": f"NOME_NOVO_{ano}.parquet", "size": 10} for ano in (2023, 2024)
            ]
        return conftest._fake_keys(s3_dir)

    monkeypatch.setattr(catalog, "_keys", keys)
    return quebrados


@pytest.fixture(autouse=True)
def head_simulado(monkeypatch: pytest.MonkeyPatch) -> None:
    """Sem rede: o ``check`` de cada entrada não faz ``HEAD`` no bucket."""

    def head(entry: dict, output_dir: Path, policy: Any) -> CheckPlanItem:
        return CheckPlanItem(
            dataset=entry["group"], id=entry["id"], url=entry["url"], partition=None,
            local_path=str(output_dir / entry["id"]), remote_etag=None,
            remote_last_modified=None, remote_size=None, local_exists=False,
            action="download", reason="not-present", entry=dict(entry),
        )  # fmt: skip

    monkeypatch.setattr(fetcher, "_check_entry_http", head)


@pytest.fixture(autouse=True)
def download_simulado(monkeypatch: pytest.MonkeyPatch) -> list[str]:
    """Sem rede: o download de cada entrada dá certo e anota o id."""
    baixados: list[str] = []

    def baixa(self: Any, entry: dict, output_dir: Path, **kw: Any) -> Path:
        baixados.append(entry["id"])
        return output_dir / entry["id"]

    monkeypatch.setattr(FetcherApp, "download_entry", baixa)
    return baixados


def _dirs(grupo: str) -> set[str]:
    return {m["s3_dir"] for m in R1_DATASETS_META.values() if m["group"] == grupo}


def _sync(tmp_path: Path, *grupos: str):
    resumo = tmp_path / "resumo.json"
    res = runner.invoke(
        app,
        ["sync", *grupos, "-o", str(tmp_path / "bruto"), "--summary-json", str(resumo)],
    )
    dados = json.loads(resumo.read_text()) if resumo.exists() else None
    return res, dados


def test_sync_sem_falha_sai_0(tmp_path: Path, download_simulado: list[str]) -> None:
    res, resumo = _sync(tmp_path, "carga")
    assert res.exit_code == 0
    assert download_simulado
    assert resumo is not None and resumo["errors"] == []


def test_um_dataset_renomeado_com_outros_baixando_sai_3(
    tmp_path: Path, renomeados: set[str], download_simulado: list[str]
) -> None:
    renomeados.add("carga_energia_di")  # carga-energia
    res, resumo = _sync(tmp_path, "carga")
    assert res.exit_code == 3
    assert download_simulado  # os outros conjuntos do grupo baixaram
    assert resumo is not None
    (erro,) = resumo["errors"]
    assert erro["id"] == "descoberta:carga"
    assert "carga-energia" in erro["message"]
    assert "NOME_NOVO_2023.parquet" in erro["message"]
    assert resumo["failed"] == 1
    assert resumo["total"] == resumo["succeeded"] + 1


def test_grupo_inteiro_renomeado_sai_1_com_a_causa(
    tmp_path: Path, renomeados: set[str]
) -> None:
    renomeados.update(_dirs("precos"))
    res, resumo = _sync(tmp_path, "precos")
    assert res.exit_code == 1
    assert resumo is not None
    assert "catálogo vazio" in resumo["error"]
    (erro,) = resumo["errors"]
    assert erro["id"] == "descoberta:precos"
    assert "cmo-semanal" in erro["message"] and "cvu-usitermica" in erro["message"]


def test_falha_so_vale_para_o_grupo_pedido(
    tmp_path: Path, renomeados: set[str]
) -> None:
    renomeados.add("carga_energia_di")
    res, resumo = _sync(tmp_path, "hidrologia")  # não é o grupo quebrado
    assert res.exit_code == 0
    assert resumo is not None and resumo["errors"] == []


def test_apelido_do_grupo_tambem_conta(tmp_path: Path, renomeados: set[str]) -> None:
    renomeados.update(_dirs("precos"))
    res, resumo = _sync(tmp_path, "cmo")  # alias de precos
    assert res.exit_code == 1
    assert resumo is not None
    assert [e["id"] for e in resumo["errors"]] == ["descoberta:precos"]


def test_grupos_so_de_catalogo_sao_vazios_por_desenho(tmp_path: Path) -> None:
    assert set(EXPECTED_EMPTY_GROUPS) == {
        "programacao",
        "indicadores",
        "estudos-gt-novomodelo-ct-pmo-pld",
    }
    sem_r1 = {
        g
        for g in catalog.GROUPS
        if not any(m["group"] == g for m in R1_DATASETS_META.values())
    }
    assert set(EXPECTED_EMPTY_GROUPS) == sem_r1
    assert fetcher.expected_empty_groups == frozenset(EXPECTED_EMPTY_GROUPS)
    res, resumo = _sync(tmp_path, "programacao")
    assert res.exit_code == 0
    assert resumo is not None and resumo["errors"] == []


def test_falha_nao_vaza_para_o_download_seguinte(
    tmp_path: Path, renomeados: set[str]
) -> None:
    renomeados.add("carga_energia_di")
    discovery.list_group(fetcher, "carga", tolerant=False)
    assert fetcher.discovery.pending
    assert discovery.take_errors(fetcher)
    assert fetcher.discovery.pending == {}
    assert discovery.take_errors(fetcher) == []


def test_erro_cita_so_as_primeiras_causas(tmp_path: Path) -> None:
    fetcher.discovery.pending["carga"] = [
        discovery.DiscoveryFailure("carga", f"c{i}", "erro") for i in range(8)
    ]
    erros = discovery.take_errors(fetcher)
    ((eid, msg),) = erros
    assert eid == "descoberta:carga"
    assert "c4: erro" in msg and "c5: erro" not in msg
    assert "(+3 falha(s))" in msg


def _check(tmp_path: Path, *grupos: str):
    plano = tmp_path / "plano.json"
    res = runner.invoke(
        app,
        ["check", *grupos, "-o", str(tmp_path / "bruto"), "--out", str(plano)],
    )
    return res, plano


def _sync_do_plano(tmp_path: Path, plano: Path):
    """Segundo processo: estado limpo, sem listagem (só o plano)."""
    catalog._GROUP_CACHE.clear()
    catalog._FAILURES.clear()
    fetcher.discovery.pending.clear()
    resumo = tmp_path / "resumo.json"
    res = runner.invoke(
        app,
        [
            "sync",
            "--from-plan",
            str(plano),
            "-o",
            str(tmp_path / "bruto"),
            "--summary-json",
            str(resumo),
        ],
    )
    return res, json.loads(resumo.read_text())


def test_check_com_falha_de_descoberta_sai_0_e_grava_o_item_no_plano(
    tmp_path: Path, renomeados: set[str]
) -> None:
    """A falha vira ``skip-unavailable``/``listing-error``; o plano dos demais fica."""
    renomeados.add("carga_energia_di")
    res, plano = _check(tmp_path, "carga")
    assert res.exit_code == 0, res.output
    itens = json.loads(plano.read_text())["items"]
    por_id = {i["id"]: i for i in itens}
    erro = por_id["listing-error:carga:carga-energia"]
    assert erro["action"] == "skip-unavailable"
    assert erro["reason"] == "listing-error"
    assert erro["dataset"] == "carga"
    assert erro["entry"]["error_class"] == "PadraoNaoCasa"
    assert "NOME_NOVO_2023.parquet" in erro["entry"]["error"]
    assert any(i["action"] != "skip-unavailable" for i in itens)  # plano dos demais
    assert fetcher.discovery.pending == {}  # o check não deixa pendência


def test_check_plano_e_sync_from_plan_saem_3_com_o_erro(
    tmp_path: Path, renomeados: set[str], download_simulado: list[str]
) -> None:
    renomeados.add("carga_energia_di")
    res, plano = _check(tmp_path, "carga")
    assert res.exit_code == 0
    res, resumo = _sync_do_plano(tmp_path, plano)
    assert res.exit_code == 3, res.output
    assert download_simulado
    (erro,) = resumo["errors"]
    assert erro["id"] == "listing-error:carga:carga-energia"
    assert erro["message"].startswith("PadraoNaoCasa: ")
    assert "NOME_NOVO_2023.parquet" in erro["message"]
    assert resumo["failed"] == 1


def test_check_plano_e_sync_from_plan_saem_1_se_nada_baixa(
    tmp_path: Path, renomeados: set[str]
) -> None:
    renomeados.update(_dirs("precos"))
    res, plano = _check(tmp_path, "precos")
    assert res.exit_code == 0, res.output
    itens = json.loads(plano.read_text())["items"]
    assert {i["action"] for i in itens} == {"skip-unavailable"}
    assert len(itens) == 3
    res, resumo = _sync_do_plano(tmp_path, plano)
    assert res.exit_code == 1, res.output
    assert sorted(e["id"] for e in resumo["errors"]) == [
        "listing-error:precos:cmo-semanal",
        "listing-error:precos:cmo-semi-horario",
        "listing-error:precos:cvu-usitermica",
    ]


def test_listagem_do_bucket_que_falha_no_check_tambem_vira_item(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    def keys(s3_dir: str) -> list[dict[str, Any]]:
        if s3_dir == "carga_energia_di":
            raise RuntimeError("HTTP 503 do bucket")
        return conftest._fake_keys(s3_dir)

    monkeypatch.setattr(catalog, "_keys", keys)
    res, plano = _check(tmp_path, "carga")
    assert res.exit_code == 0, res.output
    erro = next(
        i
        for i in json.loads(plano.read_text())["items"]
        if i["reason"] == "listing-error"
    )
    assert erro["entry"]["error_class"] == "RuntimeError"
    assert "503" in erro["entry"]["error"]
    res, resumo = _sync_do_plano(tmp_path, plano)
    assert res.exit_code == 3


def test_sync_direto_continua_com_o_erro_descoberta_do_grupo(
    tmp_path: Path, renomeados: set[str]
) -> None:
    """Só o ``check`` tolera: no ``sync`` direto a sentinela não é baixada."""
    renomeados.add("carga_energia_di")
    res, resumo = _sync(tmp_path, "carga")
    assert res.exit_code == 3
    assert [e["id"] for e in resumo["errors"]] == ["descoberta:carga"]


def test_tolerancia_so_vale_dentro_do_check(
    tmp_path: Path, renomeados: set[str]
) -> None:
    renomeados.add("carga_energia_di")
    assert catalog._TOLERANT_LISTING is False
    _check(tmp_path, "carga")
    assert catalog._TOLERANT_LISTING is False  # restaurada
    entradas = discovery.list_group(fetcher, "carga", tolerant=False)
    assert all(e.get("type") != "listing-error" for e in entradas)


def test_check_so_olha_os_grupos_pedidos(
    tmp_path: Path, renomeados: set[str], monkeypatch: pytest.MonkeyPatch
) -> None:
    from quantilica.cli.sdk import CheckPlan

    monkeypatch.setattr(
        FetcherApp,
        "check_datasets",
        lambda self, entries, output_dir, workers=4: CheckPlan(
            fetcher="ons", output_dir=str(output_dir), generated_at="", items=[]
        ),
    )
    renomeados.add("carga_energia_di")
    res = runner.invoke(app, ["check", "hidrologia", "-o", str(tmp_path)])
    assert res.exit_code == 0


@pytest.mark.parametrize("comando", ["sync", "pipeline"])
@pytest.mark.parametrize("total", [False, True])
def test_dry_run_com_falha_de_descoberta_sai_1(
    tmp_path: Path,
    renomeados: set[str],
    download_simulado: list[str],
    comando: str,
    total: bool,
) -> None:
    renomeados.update(_dirs("precos") if total else {"carga_energia_di"})
    grupo = "precos" if total else "carga"
    resumo = tmp_path / "resumo.json"
    res = runner.invoke(
        app,
        [
            comando,
            grupo,
            "-o",
            str(tmp_path / "bruto"),
            "--dry-run",
            "--summary-json",
            str(resumo),
        ],
    )
    assert res.exit_code == 1, res.output
    erros = json.loads(resumo.read_text())["errors"]
    assert [e["id"] for e in erros] == [f"descoberta:{grupo}"]
    assert download_simulado == []
