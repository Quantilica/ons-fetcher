"""Falha de descoberta do catálogo vira erro do ``sync`` e do ``check`` (sem rede)."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import conftest
import pytest
from quantilica.cli.sdk import FetcherApp
from typer.testing import CliRunner

from ons_fetcher import catalog
from ons_fetcher.constants import R1_DATASETS_META
from ons_fetcher.plugin import EXPECTED_EMPTY_GROUPS, app, fetcher

runner = CliRunner()


@pytest.fixture(autouse=True)
def estado_limpo() -> None:
    """O app é um singleton: ``list``/``check`` de outros testes anotam falhas."""
    fetcher._falhas_descoberta.clear()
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
    assert set(EXPECTED_EMPTY_GROUPS) == {"programacao", "indicadores"}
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
    fetcher.listar_grupo("carga")
    assert fetcher._falhas_descoberta
    fetcher.download_datasets([], tmp_path)
    assert fetcher._falhas_descoberta == {}
    assert fetcher.download_datasets([], tmp_path) == (0, 0, [])


def test_erro_cita_so_as_primeiras_causas(tmp_path: Path) -> None:
    fetcher._falhas_descoberta["carga"] = [f"c{i}: erro" for i in range(8)]
    _, total, erros = fetcher.download_datasets([], tmp_path)
    assert total == 1
    ((eid, msg),) = erros
    assert eid == "descoberta:carga"
    assert "c4: erro" in msg and "c5: erro" not in msg
    assert "(+3 falha(s))" in msg


def test_check_com_falha_de_descoberta_sai_1_e_nao_grava_plano(
    tmp_path: Path, renomeados: set[str]
) -> None:
    """Modo de plano: sem isto o ``check`` saía 0 e o ``sync --from-plan`` também."""
    renomeados.add("carga_energia_di")
    plano = tmp_path / "plano.json"
    res = runner.invoke(
        app, ["check", "carga", "-o", str(tmp_path / "bruto"), "--out", str(plano)]
    )
    assert res.exit_code == 1
    assert not plano.exists()
    assert fetcher._falhas_descoberta == {}  # consumidas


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
