"""Testes do ``discover`` do ONS com amostra gravada do package_search."""

from __future__ import annotations

import copy
import json
from pathlib import Path

from ons_fetcher.catalog import CATALOG
from ons_fetcher.discover import discover, parse_period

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
    report = discover(_packages())
    assert report.new_packages == []
    assert report.moved_dirs == []
    assert report.new_periods == {}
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

    report = discover(packages)

    assert report.new_periods == {}
    assert report.moved_dirs == []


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

    report = discover(packages)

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
    report = discover(client=OnsClient(client=http))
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
