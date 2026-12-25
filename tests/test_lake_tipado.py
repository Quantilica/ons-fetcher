"""Tests for the typed Parquet of the ONS lake (column contracts)."""

from __future__ import annotations

import json
from datetime import date, datetime
from decimal import Decimal
from importlib import resources
from pathlib import Path

import polars as pl
import pytest

pytest.importorskip("quantilica.analytics.lake")

import pyarrow as pa  # noqa: E402
import pyarrow.parquet as pq  # noqa: E402
from quantilica.analytics.lake import check_dataset  # noqa: E402
from quantilica.analytics.lake_nomes import (  # noqa: E402
    nome_conforma,
    tipo_logico_de_arrow,
    tipos_logicos_esperados,
)
from quantilica.analytics.schema import DataContract  # noqa: E402

from ons_fetcher import lake as lake_module  # noqa: E402
from ons_fetcher.constants import R1_DATASETS_META  # noqa: E402
from ons_fetcher.lake import SOURCE_ID, contrato, converter  # noqa: E402

DATASETS = sorted(R1_DATASETS_META)

# Tipo Arrow que cada tipo do contrato grava.
ARROW = {
    "string": "string",
    "int32": "int32",
    "float64": "double",
    "date": "date32[day]",
    "timestamp": "timestamp[us]",
    "decimal(18,2)": "decimal128(18, 2)",
    "bool": "bool",
}

# Valor de amostra, em texto como o ONS publica, por tipo do contrato.
AMOSTRA = {
    "string": "Abc",
    "int32": "7",
    "float64": "1.5",
    "date": "2024-03-05",
    "timestamp": "2024-03-05 13:00:00",
    "decimal(18,2)": "12.34",
    "bool": "true",
}

# Pasta do bruto de cada dataset.
GRUPO = {
    "carga": ("carga-energia", "curva-carga", "carga-mensal"),
    "cadastros": ("capacidade-geracao", "reservatorio", "usina_conjunto"),
    "geracao": ("geracao-usina-2", "fator-capacidade-2"),
    "hidrologia": tuple(
        d
        for d in DATASETS
        if d.startswith(("ear-", "ena-")) or d == "dados-hidrologicos-res"
    ),
    "intercambio": (
        "balanco-energia-subsistema",
        "intercambio-nacional",
        "intercambio-internacional",
    ),
    "precos": ("cmo-semanal", "cmo-semi-horario", "cvu-usitermica"),
}
# Os conjuntos do PMO e do NEWAVE têm a própria pasta: ``group`` == ``dataset_id``.
GRUPO |= {
    d: (d,)
    for d in DATASETS
    if d.startswith(("newave-", "previsao-", "balanco-dessem-", "programacao-"))
}
PASTA = {d: g for g, ds in GRUPO.items() for d in ds}
ESTATICOS = {
    "capacidade-geracao",
    "reservatorio",
    "usina_conjunto",
    "carga-mensal",
    "previsao-carga-global-pmo",
}
# Colunas que o conversor acrescenta: não vêm do arquivo do ONS.
ACRESCENTADAS = {"periodicidade", "sem_limite"}


def _nome_bruto(dataset_id: str) -> str:
    if dataset_id in ESTATICOS:
        return f"{dataset_id}@20261101"
    meta = R1_DATASETS_META[dataset_id]
    if meta["granularity"] == "daily":
        # o dia do nome é o da amostra de data: o conversor confere os dois
        return f"{dataset_id}_2024-03-05@20240304"
    if meta["granularity"] in ("monthly", "mixed"):
        return f"{dataset_id}_2024-05@20261101"
    return f"{dataset_id}_2024@20261101"


def _particao(dataset_id: str) -> Path:
    if dataset_id in ESTATICOS:
        return Path()
    meta = R1_DATASETS_META[dataset_id]
    if meta["granularity"] == "daily":
        return Path("ano=2024") / "mes=3"
    if meta["granularity"] in ("monthly", "mixed"):
        return Path("ano=2024") / "mes=5"
    return Path("ano=2024")


def _csv(dataset_id: str, *, linhas: int = 2, sep: str = ";") -> str:
    """CSV sintetico com o cabecalho cru de cada coluna da fonte do contrato."""
    campos = [f for f in contrato(dataset_id).fields if f.name not in ACRESCENTADAS]
    cab = sep.join(f.nome_na_fonte[0] for f in campos)
    corpo = [sep.join(AMOSTRA[f.tipo] for f in campos) for _ in range(linhas)]
    return "\n".join([cab, *corpo]) + "\n"


def _converter(tmp_path: Path, dataset_id: str, texto: str, *, ext: str = "csv"):
    raw, lake = tmp_path / "raw", tmp_path / "lake"
    pasta = raw / PASTA[dataset_id]
    pasta.mkdir(parents=True, exist_ok=True)
    (pasta / f"{_nome_bruto(dataset_id)}.{ext}").write_text(texto, encoding="utf-8")
    return converter.convert(raw, lake, datasets=[dataset_id]), lake


def _parquets(lake: Path, dataset_id: str) -> list[Path]:
    return sorted((lake / SOURCE_ID / dataset_id).rglob("*.parquet"))


# --- contracts packaged with the fetcher ----


def test_every_dataset_has_a_contract() -> None:
    assert len(DATASETS) == 33
    assert set(converter.datasets()) == set(DATASETS)


@pytest.mark.parametrize("dataset_id", DATASETS)
def test_contract_is_packaged_and_found_by_importlib_resources(
    dataset_id: str,
) -> None:
    resource = (
        resources.files("ons_fetcher") / "contratos" / f"{dataset_id}.columns.toml"
    )
    assert resource.is_file()

    contract = contrato(dataset_id)

    assert isinstance(contract, DataContract)
    assert contract.dataset_id == dataset_id
    assert contract.version == 3
    assert contract.conformado
    assert contract.colunas_extras == "erro"
    assert contrato(dataset_id) is contract  # cached


def test_every_packaged_contract_belongs_to_a_dataset() -> None:
    folder = resources.files("ons_fetcher") / "contratos"
    names = {
        item.name.removesuffix(".columns.toml")
        for item in folder.iterdir()
        if item.name.endswith(".columns.toml")
    }
    assert names == set(DATASETS)


def test_missing_contract_is_an_error() -> None:
    with pytest.raises(FileNotFoundError, match="nao-existe"):
        contrato("nao-existe")


@pytest.mark.parametrize("dataset_id", DATASETS)
def test_contract_definition_names_and_descriptions(dataset_id: str) -> None:
    contract = contrato(dataset_id)

    contract.check_definition()
    for f in contract.fields:
        assert f.description, f"{dataset_id}.{f.name} sem descricao"
        assert f.source_names, f"{dataset_id}.{f.name} sem nome_na_fonte"
        assert nome_conforma(f.name), f"{dataset_id}.{f.name} fora do padrão"
        # A descrição vai para os docs: frase com ponto final.
        assert f.description.rstrip().endswith("."), f"{dataset_id}.{f.name}"
        if f.tipo in ("float64", "decimal(18,2)"):
            assert f.unidade, f"{dataset_id}.{f.name} sem unidade"
            assert f.separador_decimal == ".", f"{dataset_id}.{f.name}"
        # Mesmo conceito, mesmo nome e mesmo tipo em todos os datasets.
        assert f.tipo in ARROW, f"{dataset_id}.{f.name}: {f.tipo}"


def test_same_name_means_the_same_type_across_datasets() -> None:
    tipos: dict[str, set[str]] = {}
    for d in DATASETS:
        for f in contrato(d).fields:
            tipos.setdefault(f.name, set()).add(f.tipo)
    assert {n: t for n, t in tipos.items() if len(t) > 1} == {}


@pytest.mark.parametrize("dataset_id", DATASETS)
def test_contract_survives_a_toml_round_trip(dataset_id: str) -> None:
    contract = contrato(dataset_id)

    again = DataContract.from_toml(contract.to_toml())

    assert again.sha256() == contract.sha256()
    assert [f.name for f in again.fields] == [f.name for f in contract.fields]


# --- text without spaces at the ends ----

# Colunas de texto que, por decisão, ficam sem a limpeza ``aparar`` (nome do conjunto
# e da coluna). Vazio: todo texto do lake é gravado sem espaços nas pontas.
SEM_APARAR: set[tuple[str, str]] = set()


def test_every_text_column_declares_the_trim() -> None:
    """Coluna de texto sem ``limpeza = "aparar"`` voltaria a espelhar os espaços da
    fonte e a perder linhas em junções: o contrato de um conjunto novo tem de a
    declarar."""
    sem = [
        f"{d}.{f.name}"
        for d in DATASETS
        for f in contrato(d).fields
        if f.tipo == "string"
        and f.limpeza != "aparar"
        and (d, f.name) not in SEM_APARAR
    ]
    assert sem == [], f"texto sem limpeza = 'aparar': {sem}"


def test_trim_applies_to_both_ends_blank_text_and_leaves_other_types_alone(
    tmp_path: Path,
) -> None:
    raw, lake = tmp_path / "raw" / "carga", tmp_path / "lake"
    raw.mkdir(parents=True)
    pl.DataFrame(
        {
            "id_subsistema": ["N  ", " SE", "  NE \t", "   ", ""],
            "nom_subsistema": ["NORTE" + " " * 10, "\tSUDESTE ", None, "S U L", "  "],
            "din_instante": [date(2024, 1, 1)] * 5,
            "val_cargaenergiamwmed": ["1.5", " 2.5 ", "3", "4", "5"],
        }
    ).write_parquet(raw / "carga-mensal_2024@20261101.parquet")

    result = converter.convert(tmp_path / "raw", lake, datasets=["carga-mensal"])

    assert result.errors == []
    [parquet] = _parquets(lake, "carga-mensal")
    rows = pq.read_table(parquet).to_pylist()
    # espaços e tabulações nas duas pontas saem; o espaço de dentro fica
    assert [r["sigla_subsistema"] for r in rows] == ["N", "SE", "NE", None, None]
    assert [r["nome_subsistema"] for r in rows] == [
        "NORTE",
        "SUDESTE",
        None,
        "S U L",
        None,
    ]
    # coluna que não é texto: o valor sai igual ao do contrato, com ou sem espaços
    assert [r["carga_energia_mwmed"] for r in rows] == [1.5, 2.5, 3.0, 4.0, 5.0]
    assert [r["data_fim_mes"] for r in rows] == [date(2024, 1, 1)] * 5


def test_values_that_differ_only_by_spaces_merge_into_one(tmp_path: Path) -> None:
    raw, lake = tmp_path / "raw" / "carga", tmp_path / "lake"
    raw.mkdir(parents=True)
    pl.DataFrame(
        {
            "id_subsistema": ["N", "N ", " N", "NE"],
            "nom_subsistema": ["NORTE", "NORTE ", "NORTE", "NORDESTE"],
            "din_instante": [date(2024, 1, 1)] * 4,
            "val_cargaenergiamwmed": ["1", "2", "3", "4"],
        }
    ).write_parquet(raw / "carga-mensal_2024@20261101.parquet")

    converter.convert(tmp_path / "raw", lake, datasets=["carga-mensal"])

    [parquet] = _parquets(lake, "carga-mensal")
    siglas = pq.read_table(parquet).column("sigla_subsistema").to_pylist()
    assert siglas == ["N", "N", "N", "NE"]
    assert len(set(siglas)) == 2


def test_lake_written_without_the_trim_is_reconverted_once(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    raw, lake = tmp_path / "raw" / "carga", tmp_path / "lake"
    raw.mkdir(parents=True)
    pl.DataFrame(
        {
            "id_subsistema": ["N "],
            "nom_subsistema": ["NORTE      "],
            "din_instante": [date(2024, 1, 1)],
            "val_cargaenergiamwmed": ["1.5"],
        }
    ).write_parquet(raw / "carga-mensal_2024@20261101.parquet")
    atual = contrato("carga-mensal")
    antigo = DataContract.from_toml(
        atual.to_toml()
        .replace("contract_version = 3", "contract_version = 2")
        .replace('limpeza = "aparar"\n', "")
    )
    assert antigo.sha256() != atual.sha256()
    with monkeypatch.context() as m:
        m.setattr(lake_module, "contrato", lambda _dataset_id: antigo)
        antes = converter.convert(tmp_path / "raw", lake, datasets=["carga-mensal"])
    [parquet] = _parquets(lake, "carga-mensal")
    assert pq.read_table(parquet).column("sigla_subsistema").to_pylist() == ["N "]

    depois = converter.convert(tmp_path / "raw", lake, datasets=["carga-mensal"])
    de_novo = converter.convert(tmp_path / "raw", lake, datasets=["carga-mensal"])

    assert (antes.converted, antes.errors) == (1, [])
    assert (depois.converted, depois.skipped, depois.errors) == (1, 0, [])
    [parquet] = _parquets(lake, "carga-mensal")
    row = pq.read_table(parquet).to_pylist()[0]
    assert (row["sigla_subsistema"], row["nome_subsistema"]) == ("N", "NORTE")
    # a segunda conversão com o contrato novo não refaz nada
    assert (de_novo.converted, de_novo.skipped, de_novo.errors) == (0, 1, [])


# --- one conversion per dataset ----


@pytest.mark.parametrize("dataset_id", DATASETS)
def test_dataset_is_converted_with_names_and_types_of_the_contract(
    dataset_id: str, tmp_path: Path
) -> None:
    contract = contrato(dataset_id)
    texto = _csv(dataset_id)

    result, lake = _converter(tmp_path, dataset_id, texto)

    assert (result.converted, result.skipped, result.errors) == (1, 0, [])
    [parquet] = _parquets(lake, dataset_id)
    assert parquet.parent == lake / SOURCE_ID / dataset_id / _particao(dataset_id)
    schema = pq.read_schema(parquet)
    assert {f.name: str(f.type) for f in schema} == {
        f.name: ARROW[f.tipo] for f in contract.fields
    }
    # Ordem das colunas = ordem do contrato.
    assert schema.names == [f.name for f in contract.fields]
    for f in schema:
        assert not pa.types.is_large_string(f.type), f.name
        assert not pa.types.is_null(f.type), f.name
        assert not pa.types.is_dictionary(f.type), f.name
        expected = tipos_logicos_esperados(f.name)
        if expected is not None:
            assert tipo_logico_de_arrow(str(f.type)) in expected, f.name
    assert check_dataset(lake / SOURCE_ID / dataset_id) == []
    table = pq.read_table(parquet)
    assert table.num_rows == 2
    # Nada ficou nulo no que a amostra preencheu.
    for f in contract.fields:
        if f.name not in ACRESCENTADAS:
            assert table.column(f.name).null_count == 0, f.name


@pytest.mark.parametrize("dataset_id", DATASETS)
def test_footer_records_schema_contract_and_converter(
    dataset_id: str, tmp_path: Path
) -> None:
    _, lake = _converter(tmp_path, dataset_id, _csv(dataset_id))

    [parquet] = _parquets(lake, dataset_id)
    meta = {
        k.decode(): v.decode()
        for k, v in (pq.read_schema(parquet).metadata or {}).items()
    }
    assert meta["quantilica.schema_version"] == "2"
    assert meta["quantilica.contract.version"] == "3"
    assert meta["quantilica.contract.id"] == dataset_id
    assert meta["quantilica.source_id"] == SOURCE_ID
    assert meta["quantilica.contract.sha256"] == contrato(dataset_id).sha256()
    assert "ons-fetcher" in meta["quantilica.converter"]
    assert "quantilica.cast_nulls" not in meta or not json.loads(
        meta["quantilica.cast_nulls"]
    )
    descriptor = json.loads(
        (lake / SOURCE_ID / dataset_id / "_dataset.json").read_text()
    )
    assert descriptor["schema_version"] == 2
    assert descriptor["contract_version"] == 3


@pytest.mark.parametrize("dataset_id", DATASETS)
def test_raw_header_in_upper_case_still_matches(
    dataset_id: str, tmp_path: Path
) -> None:
    texto = _csv(dataset_id)
    cab, _, resto = texto.partition("\n")

    result, lake = _converter(tmp_path, dataset_id, cab.upper() + "\n" + resto)

    assert result.errors == []
    [parquet] = _parquets(lake, dataset_id)
    assert pq.read_schema(parquet).names == [
        f.name for f in contrato(dataset_id).fields
    ]


# --- values, by kind of raw file ----


def test_partitions_and_periodicidade_of_the_mixed_datasets(tmp_path: Path) -> None:
    raw, lake = tmp_path / "raw" / "geracao", tmp_path / "lake"
    raw.mkdir(parents=True)
    corpo = "din_instante;val_geracao\n2024-05-01 00:00:00;1.5\n"
    (raw / "geracao-usina-2_2023@20261101.csv").write_text(corpo, encoding="utf-8")
    (raw / "geracao-usina-2_2024-05@20261101.csv").write_text(corpo, encoding="utf-8")

    result = converter.convert(tmp_path / "raw", lake, datasets=["geracao-usina-2"])

    assert (result.converted, result.errors) == (2, [])
    anual = pq.read_table(
        lake / "ons" / "geracao-usina-2" / "ano=2023" / "mes=0"
    ).to_pylist()
    mensal = pq.read_table(
        lake / "ons" / "geracao-usina-2" / "ano=2024" / "mes=5"
    ).to_pylist()
    assert anual[0]["periodicidade"] == "anual"
    assert mensal[0]["periodicidade"] == "mensal"
    assert mensal[0]["geracao_mwmed"] == 1.5
    assert mensal[0]["data_hora_referencia"] == datetime(2024, 5, 1, 0, 0)


def test_old_parquet_with_text_numbers_zero_as_0e_minus_8_and_empty(
    tmp_path: Path,
) -> None:
    raw, lake = tmp_path / "raw" / "intercambio", tmp_path / "lake"
    raw.mkdir(parents=True)
    pl.DataFrame(
        {
            "id_subsistema": ["SE", "N "],
            "nom_subsistema": ["SUDESTE", "NORTE"],
            "din_instante": [datetime(2000, 1, 1, 0), datetime(2000, 1, 1, 1)],
            "val_gerhidraulica": ["5337.70000000", "0E-8"],
            "val_gertermica": ["", "12.50000000"],
            "val_gereolica": [None, "0E-8"],
            "val_gersolar": ["0E-8", "-0.15600000"],
            "val_carga": ["100", "2.5E+3"],
            "val_intercambio": ["-2.50000000", "3"],
        }
    ).write_parquet(raw / "balanco-energia-subsistema_2000@20261101.parquet")

    result = converter.convert(tmp_path / "raw", lake)

    assert result.errors == []
    [parquet] = _parquets(lake, "balanco-energia-subsistema")
    rows = pq.read_table(parquet).to_pylist()
    assert [r["geracao_hidraulica_mwmed"] for r in rows] == [5337.7, 0.0]
    assert [r["geracao_termica_mwmed"] for r in rows] == [None, 12.5]  # vazio: nulo
    assert [r["geracao_eolica_mwmed"] for r in rows] == [None, 0.0]
    assert [r["geracao_solar_mwmed"] for r in rows] == [0.0, -0.156]
    assert [r["carga_mwmed"] for r in rows] == [100.0, 2500.0]
    # O espaço no fim da sigla é da fonte; o lake grava sem ele.
    assert [r["sigla_subsistema"] for r in rows] == ["SE", "N"]
    # ns na fonte, us no lake, sem fuso.
    assert rows[1]["data_hora_referencia"] == datetime(2000, 1, 1, 1)
    assert str(pq.read_schema(parquet).field("data_hora_referencia").type) == (
        "timestamp[us]"
    )


def test_new_parquet_with_double_and_timestamp_ns(tmp_path: Path) -> None:
    raw, lake = tmp_path / "raw" / "precos", tmp_path / "lake"
    raw.mkdir(parents=True)
    pl.DataFrame(
        {
            "id_subsistema": ["SE"],
            "nom_subsistema": ["SUDESTE"],
            "din_instante": [datetime(2024, 1, 5)],
            "val_cmomediasemanal": [61.07],
            "val_cmoleve": [60.0],
            "val_cmomedia": [0.0],
            "val_cmopesada": [-1.5],
        }
    ).write_parquet(raw / "cmo-semanal_2024@20261101.parquet")

    result = converter.convert(tmp_path / "raw", lake)

    assert result.errors == []
    [parquet] = _parquets(lake, "cmo-semanal")
    [row] = pq.read_table(parquet).to_pylist()
    assert row["data_referencia_semana_operativa"] == date(2024, 1, 5)
    assert row["valor_custo_marginal_operacao_medio_semanal"] == Decimal("61.07")
    assert row["valor_custo_marginal_operacao_patamar_pesado"] == Decimal("-1.50")


def test_cmo_with_more_than_two_decimals_is_a_cast_failure(tmp_path: Path) -> None:
    texto = (
        "id_subsistema;nom_subsistema;din_instante;val_cmo\n"
        "SE;SUDESTE;2024-01-05 00:00:00;61.075\n"
    )

    result, _ = _converter(tmp_path, "cmo-semi-horario", texto)

    assert result.converted == 0
    assert "valor_custo_marginal_operacao" in result.errors[0]


def test_csv_iso_8859_1_and_codes_stay_text(tmp_path: Path) -> None:
    raw, lake = tmp_path / "raw" / "cadastros", tmp_path / "lake"
    raw.mkdir(parents=True)
    (raw / "reservatorio@20261101.csv").write_bytes(
        "nom_reservatorio;cod_resplanejamento;cod_posto;val_cotamaxima;"
        "val_tipoperda;val_perda;dat_entrada;res_id\n"
        "Itá;0021;001;104.000;m;0.74;1952-04-01;TOUHSA \n".encode("iso-8859-1")
    )

    result = converter.convert(tmp_path / "raw", lake)

    assert result.errors == []
    [parquet] = _parquets(lake, "reservatorio")
    [row] = pq.read_table(parquet).to_pylist()
    assert row["nome_reservatorio"] == "Itá"
    assert row["codigo_reservatorio_planejamento"] == "0021"  # zeros a esquerda
    assert row["codigo_posto_vazao"] == "001"
    assert row["cota_maxima_m"] == 104.0
    assert row["unidade_perda_carga"] == "m"
    assert row["data_entrada_operacao"] == date(1952, 4, 1)
    assert row["codigo_reservatorio"] == "TOUHSA"  # sem a largura fixa da fonte


def test_integer_codes_in_parquet_become_text(tmp_path: Path) -> None:
    raw, lake = tmp_path / "raw" / "hidrologia", tmp_path / "lake"
    raw.mkdir(parents=True)
    pl.DataFrame(
        {
            "id_reservatorio": ["TOUHSA"],
            "num_ordemcs": pl.Series([5], dtype=pl.Int32),
            "cod_usina": pl.Series([42], dtype=pl.Int32),
            "din_instante": [datetime(1934, 1, 1)],
            "val_vazaoafluente": [12.5],
        }
    ).write_parquet(raw / "dados-hidrologicos-res_1934@20261101.parquet")

    result = converter.convert(tmp_path / "raw", lake)

    assert result.errors == []
    [parquet] = _parquets(lake, "dados-hidrologicos-res")
    [row] = pq.read_table(parquet).to_pylist()
    assert row["codigo_usina_otimizacao"] == "42"
    assert row["numero_ordem_cascata"] == 5
    assert row["data_medicao"] == date(1934, 1, 1)
    assert row["vazao_afluente_m3s"] == 12.5


def test_date_columns_published_as_text_in_parquet(tmp_path: Path) -> None:
    raw, lake = tmp_path / "raw" / "hidrologia", tmp_path / "lake"
    raw.mkdir(parents=True)
    pl.DataFrame(
        {
            "id_subsistema": ["SE"],
            "nom_subsistema": ["SUDESTE"],
            "ear_data": ["2024-03-05"],
            "ear_max_subsistema": ["204615.32800000"],
            "ear_verif_subsistema_mwmes": ["179345.00000000"],
            "ear_verif_subsistema_percentual": ["87.65"],
        }
    ).write_parquet(raw / "ear-diario-por-subsistema_2024@20261101.parquet")

    result = converter.convert(tmp_path / "raw", lake)

    assert result.errors == []
    [parquet] = _parquets(lake, "ear-diario-por-subsistema")
    [row] = pq.read_table(parquet).to_pylist()
    assert row["data_medicao"] == date(2024, 3, 5)
    assert row["energia_armazenada_maxima_mwmes"] == 204615.328


def test_midnight_timestamp_keeps_a_real_time_of_day(tmp_path: Path) -> None:
    texto = (
        "id_subsistema;nom_subsistema;din_instante;val_cargaenergiamwmed\n"
        "S;Sul;2013-02-02 00:00:01;\n"
        "S;Sul;2013-02-03;10.5\n"
    )

    result, lake = _converter(tmp_path, "carga-energia", texto)

    assert result.errors == []
    [parquet] = _parquets(lake, "carga-energia")
    rows = pq.read_table(parquet).to_pylist()
    assert rows[0]["data_hora_referencia"] == datetime(2013, 2, 2, 0, 0, 1)
    assert rows[0]["carga_energia_mwmed"] is None
    assert rows[1]["data_hora_referencia"] == datetime(2013, 2, 3)


def test_sentinel_empty_text_is_null_where_the_contract_says_so(
    tmp_path: Path,
) -> None:
    texto = (
        "din_instante;id_subsistema;nom_subsistema;id_estado;nom_estado;"
        "cod_modalidadeoperacao;nom_tipousina;nom_tipocombustivel;nom_usina;id_ons;"
        "ceg;val_geracao\n"
        "2000-01-01 00:00:00;SE;SUDESTE;SP;SAO PAULO;;HIDROELÉTRICA;Hidráulica;X;;"
        "-;1.5\n"
    )

    result, lake = _converter(tmp_path, "geracao-usina-2", texto)

    assert result.errors == []
    [parquet] = _parquets(lake, "geracao-usina-2")
    [row] = pq.read_table(parquet).to_pylist()
    assert row["nome_modalidade_operacao"] is None  # sentinela declarada
    assert row["codigo_ons_usina"] is None  # vazio no CSV
    assert row["codigo_ceg"] == "-"  # marcador da fonte, literal
    assert row["nome_uf"] == "SAO PAULO"


def test_column_missing_in_some_files_is_null(tmp_path: Path) -> None:
    texto = (
        "din_instante;nom_paisdestino;val_intercambiomwmed\n"
        "2000-01-01 00:00:00;ARGENTINA;2.5\n"
    )

    result, lake = _converter(tmp_path, "intercambio-internacional", texto)

    assert result.errors == []
    [parquet] = _parquets(lake, "intercambio-internacional")
    [row] = pq.read_table(parquet).to_pylist()
    assert "intercambio_programado_mwmed" not in row
    assert row["nome_pais_destino"] == "ARGENTINA"


# --- failures ----


def test_extra_column_fails_with_its_name(tmp_path: Path) -> None:
    texto = _csv("carga-energia").replace("val_cargaenergiamwmed", "val_nova_coluna")
    result, lake = _converter(tmp_path, "carga-energia", texto)

    assert result.converted == 0
    assert "val_nova_coluna" in result.errors[0]
    assert _parquets(lake, "carga-energia") == []


def test_comma_decimal_is_a_failure_not_a_guess(tmp_path: Path) -> None:
    texto = (
        "id_subsistema;nom_subsistema;din_instante;val_cargaenergiamwmed\n"
        "S;Sul;2024-01-01 00:00:00;1234,5\n"
    )
    result, _ = _converter(tmp_path, "carga-energia", texto)

    assert result.converted == 0
    assert "carga_energia_mwmed" in result.errors[0]


def test_text_in_a_numeric_column_names_the_column_and_the_value(
    tmp_path: Path,
) -> None:
    texto = (
        "id_subsistema;nom_subsistema;din_instante;val_cargaenergiamwmed\n"
        "S;Sul;2024-01-01 00:00:00;abc\n"
    )
    result, _ = _converter(tmp_path, "carga-energia", texto)

    assert result.converted == 0
    assert "carga_energia_mwmed" in result.errors[0]
    assert "abc" in result.errors[0]


def test_second_run_skips_what_is_current_for_the_contract(tmp_path: Path) -> None:
    texto = _csv("carga-energia")
    result, lake = _converter(tmp_path, "carga-energia", texto)
    assert result.converted == 1

    again = converter.convert(tmp_path / "raw", lake, datasets=["carga-energia"])

    assert (again.converted, again.skipped) == (0, 1)
