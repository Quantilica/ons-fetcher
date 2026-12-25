"""PMO e NEWAVE: catálogo, descoberta e conversão com recortes do dado real.

Os Parquet de ``tests/fixtures`` (``newave-*`` e ``previsao-carga-global-pmo``)
são linhas do dado publicado pelo ONS (bucket público, coleta de 2026-12-24 e 25), sem
mudança: a matriz do PMO, a previsão de UNSI, os resultados do NEWAVE (completo e do
cenário médio) e a previsão de carga global. Nenhum traz dado pessoal.
"""

from __future__ import annotations

import json
import logging
from datetime import date
from pathlib import Path
from typing import Any

import polars as pl
import pytest

pytest.importorskip("quantilica.analytics.lake")

import pyarrow.parquet as pq  # noqa: E402
from quantilica.core.identifiers import check_dataset_id  # noqa: E402

from ons_fetcher import lake as lake_mod  # noqa: E402
from ons_fetcher.catalog import (  # noqa: E402
    CATALOG,
    GROUPS,
    catalog_rows,
    expand_group,
    list_datasets,
)
from ons_fetcher.constants import R1_DATASETS_META  # noqa: E402
from ons_fetcher.lake import contrato, converter  # noqa: E402

FIXTURES = Path(__file__).parent / "fixtures"

# dataset -> (arquivo do recorte, nome do bruto como o fetcher grava, partição)
RECORTES = {
    "newave-matriz-pmo": ("newave-matriz-pmo_2026-12.parquet", "2026-12"),
    "newave-previsao-unsi-pmo": ("newave-previsao-unsi-pmo_2026-12.parquet", "2026-12"),
    "newave-resultados-pmo": ("newave-resultados-pmo_2025-12.parquet", "2025-12"),
    "newave-resultados-media-pmo": (
        "newave-resultados-media-pmo_2026-12.parquet",
        "2026-12",
    ),
    "previsao-carga-global-pmo": ("previsao-carga-global-pmo.parquet", ""),
}
NOVOS = tuple(RECORTES)


def _bruto(tmp_path: Path, dataset_id: str, *, csv: bool = False) -> Path:
    """Grava o recorte no bruto, na pasta e com o nome que o fetcher usa."""
    arquivo, periodo = RECORTES[dataset_id]
    df = pl.read_parquet(FIXTURES / arquivo)
    nome = f"{dataset_id}_{periodo}@20261225" if periodo else f"{dataset_id}@20261225"
    pasta = tmp_path / "raw" / dataset_id
    pasta.mkdir(parents=True)
    if csv:
        destino = pasta / f"{nome}.csv"
        df.write_csv(destino, separator=";")
    else:
        destino = pasta / f"{nome}.parquet"
        df.write_parquet(destino)
    return destino


def _converte(tmp_path: Path, dataset_id: str, *, csv: bool = False):
    _bruto(tmp_path, dataset_id, csv=csv)
    lake = tmp_path / "lake"
    result = converter.convert(tmp_path / "raw", lake, datasets=[dataset_id])
    return result, lake


def _le(lake: Path, dataset_id: str) -> pl.DataFrame:
    [parquet] = sorted((lake / "ons" / dataset_id).rglob("*.parquet"))
    return pl.read_parquet(parquet)


# --- catálogo -------------------------------------------------------------------


@pytest.mark.parametrize("dataset_id", [*NOVOS, "estudos-gt-novomodelo-ct-pmo-pld"])
def test_ids_novos_seguem_a_gramatica(dataset_id: str) -> None:
    assert check_dataset_id(dataset_id, source_id="ons", strict=True) == []
    # group == dataset_id == pasta do bruto
    assert dataset_id in GROUPS
    assert CATALOG[dataset_id].group == dataset_id


def test_cinco_conjuntos_baixam_e_o_dos_estudos_do_gt_so_e_listado() -> None:
    assert {r["slug"] for r in catalog_rows("pmo", "r1")} == set(NOVOS)
    [gt] = catalog_rows("pmo", "listed")
    assert gt["slug"] == "estudos-gt-novomodelo-ct-pmo-pld"
    assert gt["ckan_slug"] == "dados-dos-estudos-do-gt-novomodelo-ct-pmo-pld"
    assert tuple(gt["formats"]) == ("zip",)
    assert "36,5 GB" in gt["note"]
    # o sync não baixa o que é só listado
    assert list_datasets("estudos-gt-novomodelo-ct-pmo-pld") == []
    assert set(R1_DATASETS_META) >= set(NOVOS)


def test_apelidos_do_pmo() -> None:
    todos = list(NOVOS) + ["estudos-gt-novomodelo-ct-pmo-pld"]
    assert sorted(expand_group("pmo")) == sorted(todos)
    assert sorted(expand_group("planejamento-da-operacao")) == sorted(todos)
    assert sorted(expand_group("newave")) == sorted(
        [d for d in NOVOS if d.startswith("newave-")]
    )


def test_resultados_completo_e_media_dividem_o_pacote() -> None:
    completo, media = (
        CATALOG[s] for s in ("newave-resultados-pmo", "newave-resultados-media-pmo")
    )
    assert completo.ckan_slug == media.ckan_slug == "newave-resultados-pmo"
    assert completo.s3_dir == media.s3_dir == "newave_resultados_pmo"
    assert completo.prefix == "NEWAVE_RESULTADOS_PMO"
    assert media.prefix == "NEWAVE_RESULTADOS_MEDIA_PMO"


def test_cada_serie_do_pacote_so_ve_os_seus_arquivos(
    monkeypatch: pytest.MonkeyPatch, caplog: pytest.LogCaptureFixture
) -> None:
    """Os objetos da série irmã não são sobra nem padrão que não casa."""
    from ons_fetcher import catalog

    nomes = [
        f"NEWAVE_RESULTADOS{medio}_PMO_{ano}_{mes:02d}.parquet"
        for medio in ("", "_MEDIA")
        for ano, mes in ((2025, 12), (2026, 1))
    ] + ["DicionarioDados_NEWAVE_ResultadosPMO.json"]
    monkeypatch.setattr(
        catalog, "_keys", lambda s3_dir: [{"name": n, "size": 1} for n in nomes]
    )
    with caplog.at_level(logging.WARNING):
        completo = list_datasets("newave-resultados-pmo")
        media = list_datasets("newave-resultados-media-pmo")
    assert [e["url"].rsplit("/", 1)[-1] for e in completo] == [
        "NEWAVE_RESULTADOS_PMO_2025_12.parquet",
        "NEWAVE_RESULTADOS_PMO_2026_01.parquet",
    ]
    assert [e["url"].rsplit("/", 1)[-1] for e in media] == [
        "NEWAVE_RESULTADOS_MEDIA_PMO_2025_12.parquet",
        "NEWAVE_RESULTADOS_MEDIA_PMO_2026_01.parquet",
    ]
    assert {e["id"] for e in completo} == {
        "newave-resultados-pmo_2025_12",
        "newave-resultados-pmo_2026_01",
    }
    assert caplog.records == []  # nem aviso de sobra nem falha de descoberta


def test_previsao_de_carga_e_estatica_e_escolhe_o_parquet(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    from ons_fetcher import catalog

    nomes = [f"PREVISAOCARGAGLOBALPMO.{ext}" for ext in ("csv", "parquet", "xlsx")] + [
        "DicionarioDados_PrevisaoCargaGlobalPMO.json"
    ]
    monkeypatch.setattr(
        catalog, "_keys", lambda s3_dir: [{"name": n, "size": 1} for n in nomes]
    )
    [entry] = list_datasets("previsao-carga-global-pmo")
    assert entry["ext"] == "parquet"
    assert entry["id"] == "previsao-carga-global-pmo"
    assert entry["group"] == "previsao-carga-global-pmo"


# --- conversão ------------------------------------------------------------------


@pytest.mark.parametrize("dataset_id", NOVOS)
def test_recorte_real_converte_sem_perder_linha(
    dataset_id: str, tmp_path: Path
) -> None:
    result, lake = _converte(tmp_path, dataset_id)
    assert (result.converted, result.skipped, result.errors) == (1, 0, [])
    bruto = pl.read_parquet(FIXTURES / RECORTES[dataset_id][0])
    assert _le(lake, dataset_id).height == bruto.height
    [parquet] = (lake / "ons" / dataset_id).rglob("*.parquet")
    footer = {
        k.decode(): v.decode() for k, v in pq.read_schema(parquet).metadata.items()
    }
    assert "quantilica.cast_nulls" not in footer
    assert footer["quantilica.contract.id"] == dataset_id


@pytest.mark.parametrize("dataset_id", NOVOS)
def test_segunda_rodada_nao_reconverte(dataset_id: str, tmp_path: Path) -> None:
    _, lake = _converte(tmp_path, dataset_id)
    again = converter.convert(tmp_path / "raw", lake, datasets=[dataset_id])
    assert (again.converted, again.skipped) == (0, 1)


@pytest.mark.parametrize(
    "dataset_id",
    ["newave-matriz-pmo", "newave-previsao-unsi-pmo", "newave-resultados-media-pmo"]
    + ["previsao-carga-global-pmo"],
)
def test_csv_e_parquet_do_mesmo_recorte_dao_o_mesmo_lake(
    dataset_id: str, tmp_path: Path
) -> None:
    (tmp_path / "p").mkdir()
    (tmp_path / "c").mkdir()
    _, lake_p = _converte(tmp_path / "p", dataset_id)
    result, lake_c = _converte(tmp_path / "c", dataset_id, csv=True)
    assert result.errors == []
    assert _le(lake_c, dataset_id).equals(_le(lake_p, dataset_id))


def test_matriz_tipos_e_valores(tmp_path: Path) -> None:
    _, lake = _converte(tmp_path, "newave-matriz-pmo")
    df = _le(lake, "newave-matriz-pmo")
    assert df.schema["data_cronograma"] == pl.Date
    assert df.schema["potencia_mw"] == pl.Float64
    assert df.schema["codigo_unidade_geradora"] == pl.String
    assert set(df["codigo_pmo"]) == {"2026-12"}
    assert df["potencia_mw"].min() < 0  # movimento de retirada
    assert df["nome_combustivel"].null_count() >= 1
    assert df["sigla_uf"].null_count() >= 1
    assert set(df["nome_tipo_simulacao"]) <= {"Simuladas", "Não Simuladas"}


def test_matriz_mantem_o_texto_corrigir_ceg_como_a_fonte_publicou(
    tmp_path: Path,
) -> None:
    """Um registro de 2025-12 traz ``Corrigir CEG`` no lugar da sigla: espelhado."""
    base = pl.read_parquet(FIXTURES / "newave-matriz-pmo_2026-12.parquet")
    linha = base.head(1).with_columns(
        pl.lit("2025-12").alias("cod_pmo"),
        pl.lit("Corrigir CEG").alias("sgl_subsistema"),
    )
    pasta = tmp_path / "raw" / "newave-matriz-pmo"
    pasta.mkdir(parents=True)
    linha.write_parquet(pasta / "newave-matriz-pmo_2025-12@20261225.parquet")
    result = converter.convert(
        tmp_path / "raw", tmp_path / "lake", datasets=["newave-matriz-pmo"]
    )
    assert result.errors == []
    assert _le(tmp_path / "lake", "newave-matriz-pmo")[
        "sigla_subsistema"
    ].to_list() == ["Corrigir CEG"]


def test_unsi_datas_nulos_e_patamares(tmp_path: Path) -> None:
    _, lake = _converte(tmp_path, "newave-previsao-unsi-pmo")
    df = _le(lake, "newave-previsao-unsi-pmo")
    assert df.schema["data_mes_referencia"] == pl.Date
    assert df["data_mes_referencia"].min() >= date(2026, 12, 1)
    nulos = df.filter(pl.col("geracao_mwmed").is_null())
    assert nulos.height == 2 and set(nulos["nome_tipo_fonte"]) == {"EOL"}
    assert "99999" in df["codigo_ceg"].to_list()
    assert all(p[0].isdigit() for p in df["nome_patamar"])


def test_resultados_completo_guarda_o_infinito_como_sem_limite(tmp_path: Path) -> None:
    bruto = pl.read_parquet(FIXTURES / "newave-resultados-pmo_2025-12.parquet")
    infinitos = int(bruto["val_variavel"].is_infinite().sum())
    assert infinitos > 0  # o recorte tem as faixas `_inf` e `_sup`

    _, lake = _converte(tmp_path, "newave-resultados-pmo")
    df = _le(lake, "newave-resultados-pmo")

    assert df.schema["valor_variavel"] == pl.Float64
    assert df.schema["sem_limite"] == pl.Boolean
    assert df.schema["data_inicio_periodo"] == pl.Date
    assert int(df["sem_limite"].sum()) == infinitos
    assert not df["valor_variavel"].is_infinite().any()
    # infinito -> nulo e marcado; nulo sem marca é valor ausente da fonte
    ausentes = int(bruto["val_variavel"].is_null().sum())
    assert ausentes == 2
    assert df["valor_variavel"].null_count() == infinitos + ausentes
    assert df.filter(
        pl.col("valor_variavel").is_null() & ~pl.col("sem_limite")
    ).height == (ausentes)
    # o sinal está no patamar: `_inf` era -inf e `_sup`, +inf
    sem = df.filter(pl.col("sem_limite"))
    assert set(sem["nome_patamar"]) <= {
        f"{n}_{s}" for n in range(4) for s in ("inf", "sup")
    }
    assert sem.height == bruto.filter(pl.col("val_variavel").is_infinite()).height
    sinais = (
        bruto.filter(pl.col("val_variavel").is_infinite())
        .group_by("nom_patamar")
        .agg(pl.col("val_variavel").sign().n_unique().alias("n"))
    )
    assert sinais["n"].max() == 1
    for patamar, valor in (
        bruto.filter(pl.col("val_variavel").is_infinite())
        .select("nom_patamar", "val_variavel")
        .iter_rows()
    ):
        assert (valor < 0) == patamar.endswith("_inf")
    # SBP: o código do elemento é o par de subsistemas, como texto
    assert "SBP" in set(df["sigla_tipo_agregacao"])
    assert any(
        "-" in c
        for c in df.filter(pl.col("sigla_tipo_agregacao") == "SBP")["codigo_elemento"]
    )


def test_resultados_media_nao_tem_coluna_de_infinito(tmp_path: Path) -> None:
    _, lake = _converte(tmp_path, "newave-resultados-media-pmo")
    df = _le(lake, "newave-resultados-media-pmo")
    assert "sem_limite" not in df.columns
    assert set(df["nome_cenario"]) == {"mean"}
    assert df.schema["data_inicio_periodo"] == pl.Date  # texto `AAAA-MM-DD` no bruto
    assert df["valor_variavel"].null_count() == 2


def test_resultados_completo_em_fluxo_da_o_mesmo_arquivo(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Acima do limite de linhas o Parquet é lido em fluxo; o resultado é o mesmo."""
    (tmp_path / "memoria").mkdir()
    (tmp_path / "fluxo").mkdir()
    _, lake_m = _converte(tmp_path / "memoria", "newave-resultados-pmo")
    monkeypatch.setattr(lake_mod, "LIMITE_LINHAS_EM_MEMORIA", 10)
    assert isinstance(
        lake_mod._ler_parquet(_bruto(tmp_path / "x", "newave-resultados-pmo")),
        pl.LazyFrame,
    )
    _, lake_f = _converte(tmp_path / "fluxo", "newave-resultados-pmo")
    assert _le(lake_f, "newave-resultados-pmo").equals(
        _le(lake_m, "newave-resultados-pmo")
    )


def test_parquet_pequeno_e_lido_em_memoria(tmp_path: Path) -> None:
    destino = _bruto(tmp_path, "newave-matriz-pmo")
    assert isinstance(lake_mod._ler_parquet(destino), pl.DataFrame)


def test_previsao_de_carga_inteiro_repetidas_e_nulos(tmp_path: Path) -> None:
    _, lake = _converte(tmp_path, "previsao-carga-global-pmo")
    df = _le(lake, "previsao-carga-global-pmo")
    assert df.schema["ano"] == pl.Int32  # `2024.0` no Parquet do ONS
    assert sorted(set(df["ano"])) == [2024, 2026]
    assert set(df["sigla_subsistema"]) == {"N", "NE", "S", "SECO", "SIN"}
    assert set(df["sigla_mes_referencia"]) == {"ABR", "JAN", "DEZ"}
    # a fonte repete cada linha duas vezes; o lake espelha
    assert df.height == df.unique().height * 2
    assert df["carga_verificada_mwmed"].null_count() > 0
    assert df["carga_prevista_mwmed"].null_count() > 0


@pytest.mark.parametrize("dataset_id", NOVOS)
def test_particoes_do_lake(dataset_id: str, tmp_path: Path) -> None:
    _, lake = _converte(tmp_path, dataset_id)
    [parquet] = (lake / "ons" / dataset_id).rglob("*.parquet")
    pasta = parquet.parent.relative_to(lake / "ons" / dataset_id)
    meta: dict[str, Any] = R1_DATASETS_META[dataset_id]
    if meta["granularity"] == "monthly":
        ano, mes = RECORTES[dataset_id][1].split("-")
        assert pasta == Path(f"ano={ano}") / f"mes={int(mes)}"
    else:
        assert pasta == Path(".")
    descriptor = json.loads((lake / "ons" / dataset_id / "_dataset.json").read_text())
    assert descriptor["dataset_id"] == dataset_id


def test_contratos_novos_cobrem_o_cabecalho_da_fonte() -> None:
    cabecalho = {
        d: list(pl.read_parquet(FIXTURES / RECORTES[d][0]).columns) for d in NOVOS
    }
    for dataset_id, colunas in cabecalho.items():
        fontes = [n for f in contrato(dataset_id).fields for n in f.nome_na_fonte]
        assert set(colunas) <= set(fontes), dataset_id
