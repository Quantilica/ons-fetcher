"""Conversão para o lake dos cinco conjuntos diários, com quadros sintéticos pequenos.

Os quadros imitam a forma do arquivo do ONS conferida no dado real (valores como
texto com três ou duas casas, códigos com espaços à direita, o dia como texto, como
data e hora ou como ``AAAAMMDD``), mas são inventados: nenhuma linha vem da fonte.
"""

from __future__ import annotations

import datetime as dt
from pathlib import Path
from typing import Any

import polars as pl
import pytest

pytest.importorskip("quantilica.analytics.lake")

import pyarrow.parquet as pq  # noqa: E402

from ons_fetcher.lake import contrato, converter  # noqa: E402

DETALHE = "balanco-dessem-detalhe"
GERAL = "balanco-dessem-geral"
PROGRAMACAO = "programacao-diaria"
FLUXO = "programacao-fluxo-controlado"
PREVISAO = "programacao-x-previsao"


def _detalhe(dia: str, **extra: Any) -> pl.DataFrame:
    return pl.DataFrame(
        {
            "din_programacaodia": [dia, dia],
            "num_patamar": pl.Series([1, 2], dtype=pl.Int32),
            "cod_subsistema": ["N", "SE"],
            "val_demanda": ["9829.980", "40000.000"],
            "val_ger_hidraulica": ["9171.290", "20000.000"],
            "val_ger_pch": ["52.000", "10.500"],
            "val_ger_termica": ["2029.680", "5000.000"],
            "val_ger_pct": ["209.000", "300.000"],
            "val_ger_eolica": ["375.000", "100.000"],
            "val_ger_fotovoltaica": ["0.000", "800.000"],
            "val_ger_mmgd": ["0.000", "1500.000"],
            "val_cons_elevatoria": ["0.000", "12.300"],
        }
        | extra
    )


def _geral(dia: str) -> pl.DataFrame:
    return pl.DataFrame(
        {
            "din_programacaodia": [dia],
            "num_patamar": pl.Series([1], dtype=pl.Int32),
            "cod_subsistema": ["NE"],
            "val_demanda": ["18026.640"],
            "val_geracao_renovavel": ["19187.640"],
            "val_geracao_hidraulica": ["3529.590"],
            "val_geracao_termica": ["194.000"],
            "val_cons_elevatoria": ["0.00"],
        }
    )


def _programacao(dia: dt.datetime) -> pl.DataFrame:
    return pl.DataFrame(
        {
            "din_programacaodia": pl.Series([dia, dia], dtype=pl.Datetime("ns")),
            "num_patamar": pl.Series([1, 1], dtype=pl.Int32),
            "cod_exibicaousina": ["CEUCZ", "TERM1"],
            "nom_usina": ["EOL ICARAIZINHO", "UTE TESTE"],
            "tip_geracao": ["EÓLICA", "TÉRMICA"],
            "nom_modalidadeoperacao": ["TIPO I", None],
            "id_subsistema": ["NE", "N "],
            "nom_subsistema": [
                "SUBSISTEMA NORDESTE".ljust(60),
                "SUBSISTEMA NORTE".ljust(60),
            ],
            "id_estado": ["CE", None],
            "nom_estado": ["CEARA".ljust(30), None],
            "val_geracaoprogramada": ["27.00", "-5.00"],
            "val_disponibilidade": ["0.00", ""],
            "val_ordemmerito": ["", "10.00"],
            "val_inflexibilidade": ["", "0.00"],
            "val_uc": ["", "1.00"],
            "val_razaoeletrica": ["0.00", "2.00"],
            "val_geracaoenergetica": ["", "0.00"],
            "val_gesubgsub": ["", "3.00"],
            "val_exportacao": ["", "4.00"],
            "val_reposicaoexportacao": ["", "0.00"],
            "val_faltacombustivel": ["", "5.00"],
        }
    )


def _fluxo(dia: str) -> pl.DataFrame:
    return pl.DataFrame(
        {
            "din_programacaodia": [dia, dia],
            "num_patamar": pl.Series([1, 1], dtype=pl.Int32),
            "nom_elementofluxocontrolado": ["BtB 1 CPV - T1", "BtB 1 CPV - T2"],
            "dsc_elementofluxocontrolado": ["Back to Back 1 C. Porto Velho"] * 2,
            "tip_terminal": pl.Series([1, 2], dtype=pl.Int32),
            "cod_submercado": ["SE ", "SE "],
            "val_carga": ["-300.00", "300.00"],
        }
    )


def _previsao(dia: str) -> pl.DataFrame:
    return pl.DataFrame(
        {
            "dat_programacao": [dia, dia],
            "num_patamar": pl.Series([1, 2], dtype=pl.Int32),
            "cod_usinapdp": ["RFMNR".ljust(12), "A1QUAL".ljust(12)],
            "nom_usinapdp": ["CJ MONTE DO RONCA".ljust(30), "QUALITA".ljust(30)],
            "val_previsao": ["54.00", "10.00"],
            "val_programado": ["54.00", "8.50"],
        }
    )


def _grava(
    tmp_path: Path, dataset_id: str, df: pl.DataFrame, dia: str, stamp: str
) -> Path:
    """Grava o bruto na pasta e com o nome que o fetcher usa."""
    pasta = tmp_path / "raw" / dataset_id
    pasta.mkdir(parents=True, exist_ok=True)
    destino = pasta / f"{dataset_id}_{dia}@{stamp}.parquet"
    df.write_parquet(destino)
    return destino


def _converte(tmp_path: Path, dataset_id: str, *, force: bool = False):
    lake = tmp_path / "lake"
    return converter.convert(
        tmp_path / "raw", lake, datasets=[dataset_id], force=force
    ), lake


def _parquets(lake: Path, dataset_id: str) -> list[Path]:
    return sorted((lake / "ons" / dataset_id).rglob("*.parquet"))


def _linhas(lake: Path, dataset_id: str) -> list[dict[str, Any]]:
    return [
        r for p in _parquets(lake, dataset_id) for r in pq.read_table(p).to_pylist()
    ]


def test_os_cinco_diarios_estao_declarados_no_conversor() -> None:
    assert {DETALHE, GERAL, PROGRAMACAO, FLUXO, PREVISAO} <= set(converter.datasets())


def test_detalhe_converte_valores_unidades_e_data(tmp_path: Path) -> None:
    _grava(tmp_path, DETALHE, _detalhe("2026-12-24"), "2026-12-24", "20261223")
    result, lake = _converte(tmp_path, DETALHE)
    assert (result.converted, result.skipped, result.errors) == (1, 0, [])
    [parquet] = _parquets(lake, DETALHE)
    assert parquet == (
        lake / "ons" / DETALHE / "ano=2026" / "mes=12" / f"{DETALHE}_2026-12-24.parquet"
    )
    linha = _linhas(lake, DETALHE)[0]
    assert linha["data_programacao"] == dt.date(2026, 12, 24)
    assert linha["numero_patamar"] == 1
    assert linha["sigla_subsistema"] == "N"
    assert linha["demanda_mw"] == 9829.98
    assert linha["geracao_hidraulica_mw"] == 9171.29
    assert linha["geracao_pch_mw"] == 52.0
    assert linha["geracao_mmgd_mw"] == 0.0
    assert linha["consumo_elevatoria_mw"] == 0.0


def test_cabecalho_do_dicionario_tambem_casa(tmp_path: Path) -> None:
    """O dicionário do ONS chama a coluna ``val_geracao_hidraulica``; o arquivo, não."""
    df = _detalhe("2026-12-24").rename(
        {
            "val_ger_hidraulica": "val_geracao_hidraulica",
            "val_ger_termica": "val_geracao_termica",
        }
    )
    _grava(tmp_path, DETALHE, df, "2026-12-24", "20261223")
    result, lake = _converte(tmp_path, DETALHE)
    assert result.errors == []
    assert _linhas(lake, DETALHE)[0]["geracao_hidraulica_mw"] == 9171.29


def test_geral_converte(tmp_path: Path) -> None:
    _grava(tmp_path, GERAL, _geral("2026-12-24"), "2026-12-24", "20261223")
    result, lake = _converte(tmp_path, GERAL)
    assert result.errors == []
    linha = _linhas(lake, GERAL)[0]
    assert linha["geracao_renovavel_mw"] == 19187.64
    assert linha["consumo_elevatoria_mw"] == 0.0


def test_programacao_diaria_data_e_hora_vazios_e_espacos(tmp_path: Path) -> None:
    dia = dt.datetime(2026, 12, 24)
    _grava(tmp_path, PROGRAMACAO, _programacao(dia), "2026-12-24", "20261223")
    result, lake = _converte(tmp_path, PROGRAMACAO)
    assert result.errors == []
    eolica, termica = _linhas(lake, PROGRAMACAO)
    # o dia vem como data e hora à meia-noite e sai como data
    assert eolica["data_programacao"] == dt.date(2026, 12, 24)
    # texto vazio vira nulo; o nulo da fonte continua nulo
    assert eolica["ordem_merito_mwmed"] is None
    assert eolica["nome_modalidade_operacao"] == "TIPO I"
    assert termica["nome_modalidade_operacao"] is None
    assert termica["disponibilidade_liquida_mwmed"] is None
    assert termica["sigla_uf"] is None and termica["nome_uf"] is None
    # valor negativo preservado; os espaços à direita da fonte não vão para o lake
    assert termica["geracao_programada_mwmed"] == -5.0
    assert termica["sigla_subsistema"] == "N"
    assert eolica["nome_subsistema"] == "SUBSISTEMA NORDESTE"
    assert termica["restricao_falta_combustivel_mwmed"] == 5.0


def test_programacao_diaria_em_csv(tmp_path: Path) -> None:
    """O CSV (``;``, tudo texto, o dia como ``AAAA-MM-DD``) dá o mesmo resultado."""
    df = _programacao(dt.datetime(2026, 12, 24)).with_columns(
        pl.col("din_programacaodia").dt.strftime("%Y-%m-%d")
    )
    pasta = tmp_path / "raw" / PROGRAMACAO
    pasta.mkdir(parents=True)
    df.write_csv(pasta / f"{PROGRAMACAO}_2026-12-24@20261223.csv", separator=";")
    result, lake = _converte(tmp_path, PROGRAMACAO)
    assert result.errors == []
    termica = _linhas(lake, PROGRAMACAO)[1]
    assert termica["data_programacao"] == dt.date(2026, 12, 24)
    assert termica["geracao_programada_mwmed"] == -5.0
    assert termica["ordem_merito_mwmed"] == 10.0


def test_fluxo_controlado(tmp_path: Path) -> None:
    _grava(tmp_path, FLUXO, _fluxo("2026-12-24"), "2026-12-24", "20261223")
    result, lake = _converte(tmp_path, FLUXO)
    assert result.errors == []
    t1, t2 = _linhas(lake, FLUXO)
    assert (t1["tipo_terminal"], t2["tipo_terminal"]) == (1, 2)
    assert (t1["carga_mw"], t2["carga_mw"]) == (-300.0, 300.0)
    assert t1["sigla_submercado"] == "SE"


def test_previsao_data_aaaammdd(tmp_path: Path) -> None:
    """``dat_programacao`` vem como ``20261224``, sem separadores."""
    _grava(tmp_path, PREVISAO, _previsao("20261224"), "2026-12-24", "20261223")
    result, lake = _converte(tmp_path, PREVISAO)
    assert result.errors == []
    primeira, segunda = _linhas(lake, PREVISAO)
    assert primeira["data_programacao"] == dt.date(2026, 12, 24)
    assert primeira["codigo_usina_pdp"] == "RFMNR"
    assert (primeira["previsao_mw"], segunda["programado_mw"]) == (54.0, 8.5)


def test_virada_de_ano_e_de_mes_vao_para_a_particao_do_dia(tmp_path: Path) -> None:
    dias = ["2026-11-30", "2026-12-01", "2026-12-31", "2027-01-01"]
    for n, dia in enumerate(dias):
        _grava(tmp_path, FLUXO, _fluxo(dia), dia, f"2026120{n + 1}")
    result, lake = _converte(tmp_path, FLUXO)
    assert (result.converted, result.errors) == (4, [])
    relativos = [
        str(p.relative_to(lake / "ons" / FLUXO)) for p in _parquets(lake, FLUXO)
    ]
    assert relativos == [
        f"ano=2026/mes=11/{FLUXO}_2026-11-30.parquet",
        f"ano=2026/mes=12/{FLUXO}_2026-12-01.parquet",
        f"ano=2026/mes=12/{FLUXO}_2026-12-31.parquet",
        f"ano=2027/mes=1/{FLUXO}_2027-01-01.parquet",
    ]
    descritor = (lake / "ons" / FLUXO / "_dataset.json").read_text()
    assert '"ano"' in descritor and '"mes"' in descritor


def test_dia_29_de_fevereiro_converte(tmp_path: Path) -> None:
    _grava(tmp_path, FLUXO, _fluxo("2028-02-29"), "2028-02-29", "20280228")
    result, lake = _converte(tmp_path, FLUXO)
    assert result.errors == []
    assert (
        _parquets(lake, FLUXO)[0].parent == lake / "ons" / FLUXO / "ano=2028" / "mes=2"
    )


def test_segunda_conversao_pula_tudo_e_dia_novo_converte_so_ele(
    tmp_path: Path,
) -> None:
    _grava(tmp_path, FLUXO, _fluxo("2026-12-30"), "2026-12-30", "20261229")
    _converte(tmp_path, FLUXO)

    result, _ = _converte(tmp_path, FLUXO)
    assert (result.converted, result.skipped) == (0, 1)

    _grava(tmp_path, FLUXO, _fluxo("2026-12-31"), "2026-12-31", "20261230")
    result, lake = _converte(tmp_path, FLUXO)
    assert (result.converted, result.skipped, result.errors) == (1, 1, [])
    assert len(_parquets(lake, FLUXO)) == 2


def test_dia_republicado_troca_o_arquivo_do_dia_no_lake(tmp_path: Path) -> None:
    """Duas versões do mesmo dia no bruto: o lake guarda só a mais nova."""
    _grava(tmp_path, FLUXO, _fluxo("2026-12-31"), "2026-12-31", "20261230")
    _converte(tmp_path, FLUXO)

    novo = _fluxo("2026-12-31").with_columns(
        pl.Series("val_carga", ["-100.00", "100.00"])
    )
    _grava(tmp_path, FLUXO, novo, "2026-12-31", "20270102")
    result, lake = _converte(tmp_path, FLUXO)

    assert (result.converted, result.errors) == (1, [])
    [parquet] = _parquets(lake, FLUXO)  # um arquivo por dia, não dois
    assert [r["carga_mw"] for r in pq.read_table(parquet).to_pylist()] == [
        -100.0,
        100.0,
    ]


def test_coluna_nova_da_fonte_faz_a_conversao_falhar_com_o_nome(
    tmp_path: Path,
) -> None:
    df = _fluxo("2026-12-24").with_columns(pl.lit("x").alias("col_nova_do_ons"))
    _grava(tmp_path, FLUXO, df, "2026-12-24", "20261223")
    result, lake = _converte(tmp_path, FLUXO)
    assert result.converted == 0
    assert "col_nova_do_ons" in result.errors[0]
    assert _parquets(lake, FLUXO) == []


def test_valor_que_nao_e_numero_derruba_o_arquivo(tmp_path: Path) -> None:
    df = _fluxo("2026-12-24").with_columns(pl.Series("val_carga", ["abc", "def"]))
    _grava(tmp_path, FLUXO, df, "2026-12-24", "20261223")
    result, _ = _converte(tmp_path, FLUXO)
    assert result.converted == 0 and len(result.errors) == 1


@pytest.mark.parametrize("dataset_id", [DETALHE, GERAL, PROGRAMACAO, FLUXO, PREVISAO])
def test_contrato_tem_chave_unica_declarada_e_unidades(dataset_id: str) -> None:
    contract = contrato(dataset_id)
    chaves = [f.name for f in contract.fields if f.chave_cruzamento]
    assert chaves[:2] == ["data_programacao", "numero_patamar"]
    for f in contract.fields:
        if f.tipo == "float64":
            assert f.unidade in {"MW", "MWmed"}, f.name


def test_arquivo_republicado_com_outros_tipos_converte_igual(tmp_path: Path) -> None:
    """O dia em ``dd/mm/aaaa``, as medidas como número e o patamar de 64 bits.

    É a forma do arquivo de 2025-05-31 da programação diária, republicado pelo ONS.
    """
    base = _programacao(dt.datetime(2025, 5, 31))
    medidas = [c for c in base.columns if c.startswith("val_")]
    df = base.with_columns(
        pl.lit("31/05/2025").alias("din_programacaodia"),
        pl.col("num_patamar").cast(pl.Int64),
        *[pl.col(c).replace("", None).cast(pl.Float64) for c in medidas],
    )
    _grava(tmp_path, PROGRAMACAO, df, "2025-05-31", "20250604")
    result, lake = _converte(tmp_path, PROGRAMACAO)
    assert (result.converted, result.errors) == (1, [])
    eolica, termica = _linhas(lake, PROGRAMACAO)
    assert eolica["data_programacao"] == dt.date(2025, 5, 31)
    assert eolica["numero_patamar"] == 1
    assert termica["geracao_programada_mwmed"] == -5.0
    assert termica["ordem_merito_mwmed"] == 10.0
    assert eolica["ordem_merito_mwmed"] is None
    schema = pq.read_schema(_parquets(lake, PROGRAMACAO)[0])
    assert str(schema.field("data_programacao").type) == "date32[day]"
    assert str(schema.field("numero_patamar").type) == "int32"


def test_previsao_com_dia_e_patamar_inteiros_converte_igual(tmp_path: Path) -> None:
    df = _previsao("20250531").with_columns(
        pl.col("dat_programacao").cast(pl.Int64),
        pl.col("num_patamar").cast(pl.Int64),
        pl.col("val_previsao").cast(pl.Float64),
        pl.col("val_programado").cast(pl.Float64),
    )
    _grava(tmp_path, PREVISAO, df, "2025-05-31", "20250604")
    result, lake = _converte(tmp_path, PREVISAO)
    assert (result.converted, result.errors) == (1, [])
    primeira, _ = _linhas(lake, PREVISAO)
    assert primeira["data_programacao"] == dt.date(2025, 5, 31)
    assert primeira["previsao_mw"] == 54.0


def _quadro_do_dia(dataset_id: str, dia: str) -> pl.DataFrame:
    """Quadro sintético de um dos cinco conjuntos, com o dia dado (``AAAA-MM-DD``)."""
    if dataset_id == DETALHE:
        return _detalhe(dia)
    if dataset_id == GERAL:
        return _geral(dia)
    if dataset_id == PROGRAMACAO:
        return _programacao(dt.datetime.fromisoformat(dia))
    if dataset_id == FLUXO:
        return _fluxo(dia)
    return _previsao(dia.replace("-", ""))


@pytest.mark.parametrize("dataset_id", [DETALHE, GERAL, PROGRAMACAO, FLUXO, PREVISAO])
def test_dia_das_linhas_diferente_do_nome_falha_sem_gravar(
    tmp_path: Path, dataset_id: str
) -> None:
    """Arquivo ``..._2026-04-03`` com linhas de 2026-04-05 não vai para a partição 3."""
    _grava(
        tmp_path,
        dataset_id,
        _quadro_do_dia(dataset_id, "2026-04-05"),
        "2026-04-03",
        "20260404",
    )
    result, lake = _converte(tmp_path, dataset_id)
    assert (result.converted, result.skipped) == (0, 0)
    [erro] = result.errors
    assert f"{dataset_id}_2026-04-03@20260404.parquet" in erro
    assert "2026-04-03" in erro and "2026-04-05" in erro
    assert "nada foi gravado" in erro
    assert _parquets(lake, dataset_id) == []


def test_dia_errado_nao_duplica_a_chave_do_dia_certo(tmp_path: Path) -> None:
    """O arquivo do dia 3 com o dia 5 falha; o do dia 5 converte; a chave é única."""
    _grava(tmp_path, FLUXO, _fluxo("2026-04-05"), "2026-04-03", "20260404")
    _grava(tmp_path, FLUXO, _fluxo("2026-04-05"), "2026-04-05", "20260405")
    result, lake = _converte(tmp_path, FLUXO)
    assert (result.converted, len(result.errors)) == (1, 1)
    [parquet] = _parquets(lake, FLUXO)
    assert parquet.name == f"{FLUXO}_2026-04-05.parquet"
    assert parquet.parent.name == "mes=4"


def test_arquivo_com_dois_dias_falha_mesmo_trazendo_o_dia_do_nome(
    tmp_path: Path,
) -> None:
    df = pl.concat([_fluxo("2026-04-03"), _fluxo("2026-04-04")])
    _grava(tmp_path, FLUXO, df, "2026-04-03", "20260404")
    result, lake = _converte(tmp_path, FLUXO)
    assert result.converted == 0
    [erro] = result.errors
    assert "2026-04-03, 2026-04-04" in erro
    assert _parquets(lake, FLUXO) == []


def test_dia_errado_em_csv_tambem_falha(tmp_path: Path) -> None:
    pasta = tmp_path / "raw" / FLUXO
    pasta.mkdir(parents=True)
    _fluxo("2026-04-05").write_csv(
        pasta / f"{FLUXO}_2026-04-03@20260404.csv", separator=";"
    )
    result, lake = _converte(tmp_path, FLUXO)
    assert result.converted == 0 and len(result.errors) == 1
    assert _parquets(lake, FLUXO) == []


def test_dia_ilegivel_na_coluna_do_dia_falha(tmp_path: Path) -> None:
    df = _fluxo("2026-04-03").with_columns(
        pl.Series("din_programacaodia", ["2026-04-03", "ontem"])
    )
    _grava(tmp_path, FLUXO, df, "2026-04-03", "20260404")
    result, lake = _converte(tmp_path, FLUXO)
    assert result.converted == 0 and len(result.errors) == 1
    assert "formato desconhecido" in result.errors[0]
    assert _parquets(lake, FLUXO) == []


def test_dia_errado_com_o_mesmo_arquivo_ja_convertido_nao_afeta_o_vigente(
    tmp_path: Path,
) -> None:
    """Falha de um arquivo não apaga o Parquet de outro dia já no lake."""
    _grava(tmp_path, FLUXO, _fluxo("2026-04-02"), "2026-04-02", "20260403")
    _converte(tmp_path, FLUXO)
    _grava(tmp_path, FLUXO, _fluxo("2026-04-05"), "2026-04-03", "20260404")
    result, lake = _converte(tmp_path, FLUXO)
    assert (result.converted, result.skipped, len(result.errors)) == (0, 1, 1)
    assert [p.name for p in _parquets(lake, FLUXO)] == [f"{FLUXO}_2026-04-02.parquet"]


def test_sigla_do_subsistema_e_chave_de_cruzamento_nos_tres_conjuntos() -> None:
    """A sigla é gravada sem espaços nas pontas (``'N '`` da fonte vira ``'N'``) e
    cruza por igualdade com a dos balanços: o contrato a declara chave nos três."""
    for dataset_id in (DETALHE, GERAL, PROGRAMACAO):
        campo = {f.name: f for f in contrato(dataset_id).fields}["sigla_subsistema"]
        assert campo.chave_cruzamento, dataset_id
        assert campo.limpeza == "aparar", dataset_id
    fluxo = {f.name: f for f in contrato(FLUXO).fields}["sigla_submercado"]
    assert fluxo.limpeza == "aparar"


def test_siglas_cruzam_por_igualdade_entre_programacao_balanco_e_fluxo(
    tmp_path: Path,
) -> None:
    """Programação diária e fluxo controlado trazem a sigla com espaços à direita
    (``'N '``, ``'S  '``, ``'SE '``); os balanços, sem. No lake as três saem iguais,
    e uma junção por igualdade não perde linha."""
    dia = "2026-12-24"
    prog = _programacao(dt.datetime(2026, 12, 24)).with_columns(
        pl.Series("id_subsistema", ["S  ", "N "])
    )
    _grava(tmp_path, PROGRAMACAO, prog, dia, "20261223")
    _grava(
        tmp_path,
        GERAL,
        _geral(dia).with_columns(pl.Series("cod_subsistema", ["N"])),
        dia,
        "20261223",
    )
    _grava(
        tmp_path,
        DETALHE,
        _detalhe(dia).with_columns(pl.Series("cod_subsistema", ["S", "N"])),
        dia,
        "20261223",
    )
    fluxo = _fluxo(dia).with_columns(pl.Series("cod_submercado", ["N  ", "S "]))
    _grava(tmp_path, FLUXO, fluxo, dia, "20261223")
    siglas: dict[str, set[str]] = {}
    for dataset_id, coluna in (
        (PROGRAMACAO, "sigla_subsistema"),
        (GERAL, "sigla_subsistema"),
        (DETALHE, "sigla_subsistema"),
        (FLUXO, "sigla_submercado"),
    ):
        result, lake = _converte(tmp_path, dataset_id)
        assert result.errors == [], dataset_id
        siglas[dataset_id] = {r[coluna] for r in _linhas(lake, dataset_id)}
    assert siglas[PROGRAMACAO] == {"S", "N"}
    assert siglas[DETALHE] == {"S", "N"}
    assert siglas[GERAL] == {"N"}
    assert siglas[FLUXO] == {"N", "S"}
    assert siglas[PROGRAMACAO] & siglas[DETALHE] & siglas[FLUXO] == {"N", "S"}
