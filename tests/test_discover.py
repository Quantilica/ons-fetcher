"""Testes do ``discover`` do ONS com amostra gravada do package_search."""

from __future__ import annotations

import copy
import datetime as dt
import json
from pathlib import Path

import pytest

from ons_fetcher.catalog import CATALOG
from ons_fetcher.discover import DIAS_SEM_PUBLICAR_ALERTA, discover, parse_period

FIXTURE = Path(__file__).parent / "fixtures" / "package_search_amostra.json"
ULTIMOS = (
    Path(__file__).parent
    / "fixtures"
    / ("ons_ultimo_arquivo_por_conjunto_2026-12-25.json")
)


def _packages() -> list[dict]:
    return json.loads(FIXTURE.read_text(encoding="utf-8"))["packages"]


def test_parse_period() -> None:
    assert parse_period("CARGA_ENERGIA_2024.parquet") == "2024"
    assert parse_period("GERACAO_USINA-2_2024_03.csv") == "2024-03"
    assert parse_period("BALANCO_DESSEM_GERAL_2025_05_23.parquet") == "2025-05-23"
    assert parse_period("CAPACIDADE_GERACAO.csv") is None


def test_sem_novidades_na_amostra() -> None:
    """A amostra gravada coincide com o snapshot: nada novo; ausentes = removidos."""
    report = discover(_packages(), today=dt.date(2026, 11, 5))
    assert report.new_packages == []
    assert report.moved_dirs == []
    assert report.new_periods == {}
    assert report.stalled_daily == []
    assert report.known == 5  # ambiente-colaborativo é excluído, não conta
    assert "carga-energia" not in report.removed_packages


def test_snapshot_cobre_o_ultimo_periodo_publicado_em_2026_12_25() -> None:
    """O instantâneo vai até o último arquivo que o CKAN listava em 2026-12-25.

    A fixture guarda, por conjunto periódico, o nome do arquivo do período mais
    novo então publicado; com um instantâneo anterior a ele, cada conjunto sai
    em ``new_periods``.
    """
    base = "https://ons-aws-prod-opendata.s3.amazonaws.com/dataset"
    ultimos = json.loads(ULTIMOS.read_text(encoding="utf-8"))
    por_slug = {ds.ckan_slug: ds for ds in CATALOG.values()}
    packages = [
        {
            "name": slug,
            "resources": [
                {"url": f"{base}/{por_slug[slug].s3_dir}/{nome}"} for nome in nomes
            ],
        }
        for slug, nomes in ultimos.items()
    ]

    report = discover(packages, today=dt.date(2026, 12, 25))

    assert report.new_periods == {}
    assert report.moved_dirs == []
    assert report.stalled_daily == []


def test_detecta_pacote_novo_periodo_novo_e_diretorio_movido() -> None:
    """Pacote inédito, ano posterior ao snapshot e s3_dir alterado são reportados."""
    packages = _packages()
    base = "https://ons-aws-prod-opendata.s3.amazonaws.com/dataset"
    carga = next(p for p in packages if p["name"] == "carga-energia")
    carga["resources"].append(
        {
            "url": f"{base}/carga_energia_di/CARGA_ENERGIA_2031.parquet",
            "format": "PARQUET",
        }
    )
    cmo = next(p for p in packages if p["name"] == "cmo-semanal")
    moved = copy.deepcopy(cmo)
    for res in moved["resources"]:
        res["url"] = res["url"].replace("/cmo_se/", "/cmo_se_novo/")
    packages[packages.index(cmo)] = moved
    packages.append(
        {
            "name": "conjunto-inedito",
            "title": "Conjunto inédito",
            "resources": [
                {
                    "url": f"{base}/inedito_ho/INEDITO_2026_01.parquet",
                    "format": "PARQUET",
                }
            ],
        }
    )

    report = discover(packages, today=dt.date(2026, 11, 5))

    assert [p["ckan_slug"] for p in report.new_packages] == ["conjunto-inedito"]
    assert report.new_packages[0]["s3_dir"] == "inedito_ho"
    assert report.new_periods["carga-energia"] == ["2031"]
    assert report.moved_dirs == [
        {"ckan_slug": "cmo-semanal", "catalogo": "cmo_se", "atual": "cmo_se_novo"}
    ]
    assert report.has_changes


def test_discover_pelo_cliente_chama_o_ckan_no_endereco_certo() -> None:
    """``discover()`` sem pacotes consulta o CKAN real (transporte simulado)."""
    import httpx2
    from quantilica.core.http import HttpClient

    from ons_fetcher.client import OnsClient

    vistos: list[str] = []
    pacotes = _packages()

    def handler(request: httpx2.Request) -> httpx2.Response:
        vistos.append(str(request.url).split("?")[0])
        corpo = {"success": True, "result": {"count": len(pacotes), "results": pacotes}}
        return httpx2.Response(200, json=corpo)

    http = HttpClient(
        attempts=1, retry_base_delay=0.0, transport=httpx2.MockTransport(handler)
    )
    report = discover(client=OnsClient(client=http), today=dt.date(2026, 11, 5))
    assert vistos == ["https://dados.ons.org.br/api/3/action/package_search"]
    assert report.known == 5


def test_resposta_vazia_vira_erro() -> None:
    import pytest

    with pytest.raises(RuntimeError, match="não devolveu pacotes"):
        discover([])


def test_comando_discover_fonte_fora_do_ar_sai_2_com_a_causa(monkeypatch) -> None:
    from typer.testing import CliRunner

    from ons_fetcher import discover as d
    from ons_fetcher import plugin

    def falha(*args, **kwargs):
        raise TimeoutError("package_search demorou demais")

    monkeypatch.setattr(d, "discover", falha)
    r = CliRunner().invoke(plugin.app, ["discover", "--json"])
    assert r.exit_code == 2
    assert "package_search demorou demais" in r.output


BASE = "https://ons-aws-prod-opendata.s3.amazonaws.com/dataset"


def _pacote_diario(*dias: str, slug: str = "balanco_dessem_geral") -> dict:
    """Pacote do CKAN de um conjunto diário com um arquivo por dia (``AAAA-MM-DD``)."""
    return {
        "name": slug,
        "resources": [
            {"url": f"{BASE}/{slug}/DicionarioDados.pdf"},
            *(
                {
                    "url": f"{BASE}/{slug}/BALANCO_DESSEM_GERAL_{d.replace('-', '_')}"
                    ".parquet"
                }
                for d in dias
            ),
        ],
    }


def test_limite_de_dias_sem_publicar_e_uma_constante_nomeada() -> None:
    assert DIAS_SEM_PUBLICAR_ALERTA == 7


def test_diario_em_dia_nao_alerta_nem_vira_novidade() -> None:
    """Dia novo no CKAN não é novidade; o último dia dentro do limite não para."""
    hoje = dt.date(2026, 12, 25)
    limite = hoje - dt.timedelta(days=DIAS_SEM_PUBLICAR_ALERTA)
    report = discover([_pacote_diario("2026-12-01", limite.isoformat())], today=hoje)
    assert report.stalled_daily == []
    assert report.new_periods == {}
    assert not any(
        [
            report.new_packages,
            report.moved_dirs,
            report.new_periods,
            report.stalled_daily,
        ]
    )


def test_diario_parado_um_dia_alem_do_limite_alerta() -> None:
    hoje = dt.date(2026, 12, 25)
    ultimo = hoje - dt.timedelta(days=DIAS_SEM_PUBLICAR_ALERTA + 1)
    report = discover([_pacote_diario("2026-12-01", ultimo.isoformat())], today=hoje)
    assert report.stalled_daily == [
        {
            "ckan_slug": "balanco_dessem_geral",
            "ultimo_dia": "2026-12-17",
            "dias_sem_publicar": 8,
        }
    ]
    assert report.has_changes
    assert report.to_dict()["stalled_daily"] == report.stalled_daily


def test_diario_parado_na_virada_de_ano() -> None:
    """O limite atravessa 31/12 para 01/01: a conta é por data, não por ano."""
    pacote = _pacote_diario("2026-12-24")
    # 2026-12-24 até 2027-01-01: 8 dias, parado
    parado = discover([pacote], today=dt.date(2027, 1, 1))
    assert [s["dias_sem_publicar"] for s in parado.stalled_daily] == [8]
    # 2026-12-24 até 2026-12-31: 7 dias, ainda no limite
    assert discover([pacote], today=dt.date(2026, 12, 31)).stalled_daily == []
    # o dia mais recente é o de 2027, mesmo listado antes dos de 2026
    pacote = _pacote_diario("2027-01-03", "2026-12-30", "2026-12-31")
    assert discover([pacote], today=dt.date(2027, 1, 9)).stalled_daily == []


def test_diario_sem_nenhum_dia_listado_e_falha_de_leitura() -> None:
    pacote = _pacote_diario()  # só o dicionário
    with pytest.raises(RuntimeError, match="balanco_dessem_geral.*leitura falhou"):
        discover([pacote], today=dt.date(2026, 12, 25))


def test_diario_so_com_data_impossivel_no_nome_e_falha_de_leitura() -> None:
    pacote = _pacote_diario("2026-02-30")
    with pytest.raises(RuntimeError, match="não lista nenhum dia"):
        discover([pacote], today=dt.date(2026, 12, 25))


def test_conjunto_removido_do_ckan_nao_conta_como_diario_vazio() -> None:
    """Pacote que some do CKAN já é ``removed_packages``, não falha de leitura."""
    report = discover([_packages()[1]], today=dt.date(2026, 12, 25))
    assert "balanco_dessem_geral" in report.removed_packages


def test_conjuntos_que_partilham_o_pacote_aparecem_uma_vez_em_removidos() -> None:
    """``newave-resultados-pmo`` e ``-media-`` vêm do mesmo pacote do CKAN."""
    report = discover(_packages(), today=dt.date(2026, 11, 5))
    assert report.removed_packages.count("newave-resultados-pmo") == 1
    assert len(report.removed_packages) == len(set(report.removed_packages))


def _relatorio_com_diario_parado() -> object:
    from ons_fetcher.discover import DiscoverReport

    return DiscoverReport(
        stalled_daily=[
            {
                "ckan_slug": "programacao_diaria",
                "ultimo_dia": "2026-12-10",
                "dias_sem_publicar": 15,
            }
        ],
        known=33,
    )


def test_comando_discover_mostra_o_diario_parado_e_sai_1_com_fail_on_change(
    monkeypatch,
) -> None:
    from typer.testing import CliRunner

    from ons_fetcher import discover as d
    from ons_fetcher import plugin

    monkeypatch.setattr(d, "discover", lambda *a, **k: _relatorio_com_diario_parado())
    r = CliRunner().invoke(plugin.app, ["discover", "--fail-on-change"])
    assert r.exit_code == 1
    assert "DIÁRIO PARADO programacao_diaria" in r.output
    assert "2026-12-10" in r.output and "Sem novidades" not in r.output


def test_comando_discover_diretorio_diario_vazio_sai_2_com_a_causa(
    monkeypatch,
) -> None:
    from typer.testing import CliRunner

    from ons_fetcher import discover as d
    from ons_fetcher import plugin

    monkeypatch.setattr(
        d,
        "discover",
        lambda *a, **k: discover([_pacote_diario()], today=dt.date(2026, 12, 25)),
    )
    r = CliRunner().invoke(plugin.app, ["discover", "--json"])
    assert r.exit_code == 2
    assert "balanco_dessem_geral" in r.output and "não lista nenhum dia" in r.output
