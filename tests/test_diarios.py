"""Os cinco conjuntos diários da programação: catálogo, incremental e ``discover``.

Um arquivo por dia no bucket do ONS; os dias vêm da listagem, nunca de um intervalo
escrito no código. O bucket é simulado (listagem e transporte HTTP), sem rede.
"""

from __future__ import annotations

import datetime as dt
import email.utils
import hashlib
import json
import logging
from collections.abc import Iterable
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import httpx2
import pytest
from quantilica.cli import discovery
from quantilica.core.http import HttpClient
from quantilica.core.identifiers import check_dataset_id

from ons_fetcher import catalog
from ons_fetcher.catalog import (
    CATALOG,
    GROUPS,
    catalog_rows,
    expand_group,
    list_datasets,
)
from ons_fetcher.catalog_programacao import DIARIOS
from ons_fetcher.constants import R1_DATASETS_META
from ons_fetcher.discover import discover
from ons_fetcher.plugin import fetcher
from ons_fetcher.storage import DataRepository

BASE = "https://ons-aws-prod-opendata.s3.amazonaws.com/dataset"

# id do dataset -> (diretório do bucket, prefixo dos arquivos)
CONJUNTOS = {
    "balanco-dessem-detalhe": ("balanco_dessem_detalhe", "BALANCO_DESSEM_DETALHE"),
    "balanco-dessem-geral": ("balanco_dessem_geral", "BALANCO_DESSEM_GERAL"),
    "programacao-diaria": ("programacao_diaria", "PROGRAMACAO_DIARIA"),
    "programacao-fluxo-controlado": (
        "programacao_fluxo_controlado",
        "PROGRAMACAO_FLUXO_CONTROLADO",
    ),
    "programacao-x-previsao": ("programacao_x_previsao", "PROGRAMACAO_X_PREVISAO"),
}
DIARIO = "programacao-fluxo-controlado"
S3_DIR, PREFIXO = CONJUNTOS[DIARIO]


def _parquet(valor: int = 1) -> bytes:
    """Bytes com a assinatura de um Parquet (``PAR1`` nas duas pontas); o conteúdo
    muda com ``valor``. O teste de coleta não lê o arquivo: confere só o que baixou."""
    return b"PAR1" + str(valor).encode() * 64 + b"PAR1"


def _http_date(dia: dt.date, hora: int = 4) -> str:
    return email.utils.format_datetime(
        dt.datetime(dia.year, dia.month, dia.day, hora, tzinfo=dt.UTC), usegmt=True
    )


@dataclass
class Objeto:
    modificado: dt.date
    corpo: bytes = field(default_factory=_parquet)


@dataclass
class Bucket:
    """Um diretório do bucket: dia -> objeto, com a contagem do que foi pedido."""

    s3_dir: str
    prefixo: str
    dias: dict[dt.date, Objeto] = field(default_factory=dict)
    gets: list[str] = field(default_factory=list)
    heads: list[str] = field(default_factory=list)

    def publica(self, dia: dt.date, modificado: dt.date | None = None) -> None:
        # o ONS publica o arquivo do dia D no dia anterior
        self.dias[dia] = Objeto(modificado or dia - dt.timedelta(days=1))

    def nome(self, dia: dt.date, ext: str = "parquet") -> str:
        return f"{self.prefixo}_{dia:%Y_%m_%d}.{ext}"

    def listagem(self) -> list[dict[str, Any]]:
        return [
            {"name": self.nome(d), "size": len(o.corpo)}
            for d, o in sorted(self.dias.items())
        ]

    def handler(self, request: httpx2.Request) -> httpx2.Response:
        nome = request.url.path.rsplit("/", 1)[-1]
        por_nome = {self.nome(d): o for d, o in self.dias.items()}
        obj = por_nome.get(nome)
        if obj is None:
            return httpx2.Response(404)
        cabecalhos = {
            "Last-Modified": _http_date(obj.modificado),
            "ETag": f'"{hashlib.md5(obj.corpo).hexdigest()}"',
            "Content-Length": str(len(obj.corpo)),
        }
        if request.method == "HEAD":
            self.heads.append(nome)
            return httpx2.Response(200, headers=cabecalhos)
        self.gets.append(nome)
        return httpx2.Response(200, content=obj.corpo, headers=cabecalhos)


@pytest.fixture
def bucket(monkeypatch: pytest.MonkeyPatch) -> Bucket:
    """O bucket do conjunto de ``DIARIO``, ligado à listagem e ao cliente do app."""
    b = Bucket(S3_DIR, PREFIXO)
    monkeypatch.setattr(catalog, "_keys", lambda s3_dir: b.listagem())
    http = HttpClient(
        attempts=1, retry_base_delay=0.0, transport=httpx2.MockTransport(b.handler)
    )
    monkeypatch.setattr(fetcher, "client", http)
    return b


def _rodada(tmp_path: Path, bucket: Bucket) -> tuple[int, int, list[tuple[str, str]]]:
    """Uma rodada de coleta: lista o bucket do zero e baixa o que falta."""
    catalog._GROUP_CACHE.clear()  # um processo novo lista de novo
    fetcher.discovery.pending.clear()
    bucket.gets.clear()
    bucket.heads.clear()
    entries = discovery.list_group(fetcher, DIARIO, tolerant=False)
    baixados, total, erros = fetcher.download_datasets(
        entries, tmp_path / "raw", workers=1
    )
    # como o ``sync`` do host: as falhas de descoberta somam-se aos erros
    falhas = discovery.take_errors(fetcher)
    return baixados, total + len(falhas), [*erros, *falhas]


def _bruto(tmp_path: Path) -> list[str]:
    pasta = tmp_path / "raw" / DIARIO
    if not pasta.exists():
        return []
    return sorted(p.name for p in pasta.iterdir() if not p.name.endswith(".json"))


D = dt.date


# --- catálogo e listagem ----------------------------------------------------------


@pytest.mark.parametrize("dataset_id", CONJUNTOS)
def test_cada_diario_e_r1_e_o_proprio_grupo_pasta_e_dataset(dataset_id: str) -> None:
    s3_dir, prefixo = CONJUNTOS[dataset_id]
    assert check_dataset_id(dataset_id, source_id="ons", strict=True) == []
    ds = CATALOG[dataset_id]
    assert (ds.tier, ds.granularity, ds.group) == ("r1", "daily", dataset_id)
    assert (ds.s3_dir, ds.prefix) == (s3_dir, prefixo)
    # o CKAN chama o pacote pelo nome do bucket, com sublinhado
    assert ds.ckan_slug == s3_dir
    assert dataset_id in GROUPS and dataset_id in R1_DATASETS_META
    # nada de data fixa no descritor
    assert R1_DATASETS_META[dataset_id]["start_year"] is None


def test_os_cinco_diarios_saem_da_lista_dos_so_listados() -> None:
    listados = {r["slug"] for r in catalog_rows("programacao", "listed")}
    assert listados == {
        "oferta_respostademanda",
        "descontinuado-dados-do-historico-de-despacho-de-energia-de-01-2021-a-09-2024",
    }
    assert {r["slug"] for r in catalog_rows("programacao-por-dia", "r1")} == set(
        CONJUNTOS
    )
    assert tuple(CONJUNTOS) == DIARIOS


def test_apelidos_dos_diarios() -> None:
    assert sorted(expand_group("programacao-por-dia")) == sorted(CONJUNTOS)
    assert sorted(expand_group("dessem")) == [
        "balanco-dessem-detalhe",
        "balanco-dessem-geral",
    ]
    assert set(CONJUNTOS) <= set(expand_group("programacao-da-operacao"))


def test_listagem_traz_um_arquivo_por_dia_no_melhor_formato(bucket: Bucket) -> None:
    bucket.publica(D(2026, 12, 30))
    bucket.publica(D(2026, 12, 31))
    bucket.publica(D(2027, 1, 1))
    entries = list_datasets(DIARIO)
    assert [(e["year"], e["month"], e["day"]) for e in entries] == [
        (2026, 12, 30),
        (2026, 12, 31),
        (2027, 1, 1),
    ]
    assert [e["id"] for e in entries] == [
        f"{DIARIO}_2026_12_30",
        f"{DIARIO}_2026_12_31",
        f"{DIARIO}_2027_01_01",
    ]
    assert {(e["group"], e["base_id"], e["ext"]) for e in entries} == {
        (DIARIO, DIARIO, "parquet")
    }
    assert entries[2]["url"] == f"{BASE}/{S3_DIR}/{PREFIXO}_2027_01_01.parquet"


def test_o_dia_com_mais_de_um_formato_vale_pelo_parquet(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    nomes = [f"{PREFIXO}_2026_12_25.{ext}" for ext in ("xlsx", "csv", "parquet")]
    nomes += [f"{PREFIXO}_2026_12_26.csv", f"{PREFIXO}_2026_12_26.xlsx"]
    monkeypatch.setattr(catalog, "_keys", lambda s3_dir: [{"name": n} for n in nomes])
    entries = list_datasets(DIARIO)
    assert [(e["day"], e["ext"]) for e in entries] == [(25, "parquet"), (26, "csv")]


def test_virada_de_ano_mes_e_dia_bissexto_na_listagem(bucket: Bucket) -> None:
    dias = [
        D(2027, 12, 31),
        D(2028, 1, 1),
        D(2028, 2, 28),
        D(2028, 2, 29),
        D(2028, 3, 1),
    ]
    for dia in dias:
        bucket.publica(dia)
    entries = list_datasets(DIARIO)
    assert [dt.date(e["year"], e["month"], e["day"]) for e in entries] == dias
    # o catálogo não corta o que a fonte publica depois de qualquer data conhecida
    assert max(e["year"] for e in entries) == 2028


def test_data_impossivel_no_nome_nao_vira_dia_e_avisa(
    monkeypatch: pytest.MonkeyPatch, caplog: pytest.LogCaptureFixture
) -> None:
    nomes = [f"{PREFIXO}_2026_12_25.parquet", f"{PREFIXO}_2026_02_30.parquet"]
    monkeypatch.setattr(catalog, "_keys", lambda s3_dir: [{"name": n} for n in nomes])
    with caplog.at_level(logging.WARNING):
        entries = list_datasets(DIARIO)
    assert [e["day"] for e in entries] == [25]
    assert f"{PREFIXO}_2026_02_30.parquet" in caplog.text


def test_bucket_sem_nenhum_nome_que_case_e_falha_de_descoberta(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """O ONS renomear os arquivos não pode virar "nada a baixar"."""
    monkeypatch.setattr(
        catalog, "_keys", lambda s3_dir: [{"name": "NOME_NOVO_20261225.parquet"}]
    )
    assert list_datasets(DIARIO) == []
    (falha,) = catalog.group_failure_records(DIARIO)
    assert falha.error_class == "PadraoNaoCasa"
    assert "NOME_NOVO_20261225.parquet" in falha.error


def test_dicionario_no_bucket_nao_e_dia_nem_sobra(
    monkeypatch: pytest.MonkeyPatch, caplog: pytest.LogCaptureFixture
) -> None:
    nomes = [
        f"{PREFIXO}_2026_12_25.parquet",
        "DicionarioDados_Programacao_Fluxo_Controlado.json",
        "DicionarioDados_Programacao_Fluxo_Controlado.pdf",
    ]
    monkeypatch.setattr(catalog, "_keys", lambda s3_dir: [{"name": n} for n in nomes])
    with caplog.at_level(logging.WARNING):
        entries = list_datasets(DIARIO)
    assert len(entries) == 1
    assert "não casam" not in caplog.text


# --- caminho do bruto -------------------------------------------------------------


def test_caminho_do_bruto_leva_o_dia_e_o_carimbo_da_publicacao(
    tmp_path: Path,
) -> None:
    repo = DataRepository(tmp_path)
    entry = {
        "group": DIARIO,
        "base_id": DIARIO,
        "ext": "parquet",
        "year": 2027,
        "month": 1,
        "day": 1,
    }
    path = repo.path_for_entry(entry, last_modified=D(2026, 12, 31))
    assert path == tmp_path / DIARIO / f"{DIARIO}_2027-01-01@20261231.parquet"
    # sem dia, o mês continua como era (outros conjuntos)
    mensal = {**entry, "day": None}
    assert repo.path_for_entry(mensal, last_modified=D(2027, 1, 5)).name == (
        f"{DIARIO}_2027-01@20270105.parquet"
    )


# --- coleta incremental -----------------------------------------------------------


def test_primeira_rodada_baixa_o_historico_todo(tmp_path: Path, bucket: Bucket) -> None:
    dias = [D(2026, 12, 29) + dt.timedelta(days=n) for n in range(5)]  # vira o ano
    for dia in dias:
        bucket.publica(dia)
    baixados, total, erros = _rodada(tmp_path, bucket)
    assert (baixados, total, erros) == (5, 5, [])
    assert len(bucket.gets) == 5
    assert _bruto(tmp_path) == [
        f"{DIARIO}_2026-12-29@20261228.parquet",
        f"{DIARIO}_2026-12-30@20261229.parquet",
        f"{DIARIO}_2026-12-31@20261230.parquet",
        f"{DIARIO}_2027-01-01@20261231.parquet",
        f"{DIARIO}_2027-01-02@20270101.parquet",
    ]


def test_segunda_rodada_sem_novidade_nao_baixa_nada(
    tmp_path: Path, bucket: Bucket
) -> None:
    for n in range(4):
        bucket.publica(D(2026, 11, 28) + dt.timedelta(days=n))  # vira o mês
    _rodada(tmp_path, bucket)
    antes = {p: p.stat().st_mtime_ns for p in (tmp_path / "raw" / DIARIO).iterdir()}

    baixados, total, erros = _rodada(tmp_path, bucket)

    assert erros == []
    assert bucket.gets == []  # nenhum GET: só a sonda de frescor
    depois = {p: p.stat().st_mtime_ns for p in (tmp_path / "raw" / DIARIO).iterdir()}
    assert depois == antes  # nenhum arquivo regravado nem versão nova
    assert (baixados, total) == (4, 4)  # contados como em dia pelo host


def test_dia_novo_baixa_so_o_dia_novo(tmp_path: Path, bucket: Bucket) -> None:
    for n in range(3):
        bucket.publica(D(2026, 12, 29) + dt.timedelta(days=n))
    _rodada(tmp_path, bucket)

    bucket.publica(D(2027, 1, 1))  # a fonte publica o dia seguinte
    baixados, _, erros = _rodada(tmp_path, bucket)

    assert erros == []
    assert bucket.gets == [f"{PREFIXO}_2027_01_01.parquet"]
    assert f"{DIARIO}_2027-01-01@20261231.parquet" in _bruto(tmp_path)
    assert len([n for n in _bruto(tmp_path) if n.endswith(".parquet")]) == 4
    assert baixados == 4


def test_dia_republicado_vira_versao_nova_e_a_antiga_fica(
    tmp_path: Path, bucket: Bucket
) -> None:
    bucket.publica(D(2026, 12, 30))
    bucket.publica(D(2026, 12, 31))
    _rodada(tmp_path, bucket)

    # a fonte regrava o arquivo de 12-31 (um dia depois, corpo diferente)
    bucket.dias[D(2026, 12, 31)] = Objeto(D(2027, 1, 2), corpo=_parquet(2))
    _rodada(tmp_path, bucket)

    assert bucket.gets == [f"{PREFIXO}_2026_12_31.parquet"]
    nomes = [n for n in _bruto(tmp_path) if n.endswith(".parquet")]
    assert nomes == [
        f"{DIARIO}_2026-12-30@20261229.parquet",
        f"{DIARIO}_2026-12-31@20261230.parquet",  # a versão antiga continua
        f"{DIARIO}_2026-12-31@20270102.parquet",  # e a nova ao lado, nada sobrescrito
    ]
    # e uma terceira rodada, sem novidade, não baixa nada de novo
    _rodada(tmp_path, bucket)
    assert bucket.gets == []


def test_dia_que_some_do_bucket_nao_apaga_o_bruto(
    tmp_path: Path, bucket: Bucket
) -> None:
    bucket.publica(D(2026, 12, 30))
    bucket.publica(D(2026, 12, 31))
    _rodada(tmp_path, bucket)
    del bucket.dias[D(2026, 12, 30)]
    _, _, erros = _rodada(tmp_path, bucket)
    assert erros == []
    assert f"{DIARIO}_2026-12-30@20261229.parquet" in _bruto(tmp_path)


def test_plano_do_check_so_manda_baixar_o_dia_novo(
    tmp_path: Path, bucket: Bucket
) -> None:
    bucket.publica(D(2026, 12, 30))
    _rodada(tmp_path, bucket)
    bucket.publica(D(2026, 12, 31))

    catalog._GROUP_CACHE.clear()
    entries = discovery.list_group(fetcher, DIARIO, tolerant=False)
    plano = {e["id"]: fetcher.check_entry(e, tmp_path / "raw") for e in entries}

    em_dia = plano[f"{DIARIO}_2026_12_30"]
    novo = plano[f"{DIARIO}_2026_12_31"]
    assert (em_dia.action, em_dia.reason) == ("skip-up-to-date", "local-fresh")
    assert (novo.action, novo.reason) == ("download", "not-present")
    assert novo.partition == "2026-12-31"


# --- discover ---------------------------------------------------------------------


def _pacote(ckan_slug: str, s3_dir: str, nomes: Iterable[str]) -> dict[str, Any]:
    return {
        "name": ckan_slug,
        "resources": [{"url": f"{BASE}/{s3_dir}/{n}"} for n in nomes],
    }


def test_dia_novo_no_ckan_nao_e_novidade_para_o_discover() -> None:
    """Um instantâneo de dias envelhece em 24 horas: os diários ficam de fora."""
    dias = [D(2026, 12, 25) + dt.timedelta(days=n) for n in range(10)]
    pacotes = [
        _pacote(CATALOG[d].ckan_slug, CATALOG[d].s3_dir, nomes)
        for d, nomes in (
            (i, [f"{CONJUNTOS[i][1]}_{dia:%Y_%m_%d}.parquet" for dia in dias])
            for i in CONJUNTOS
        )
    ]
    relatorio = discover(pacotes)
    assert relatorio.new_periods == {}
    assert relatorio.new_packages == [] and relatorio.moved_dirs == []
    assert relatorio.known == len(CONJUNTOS)


def test_diario_que_muda_de_diretorio_continua_sendo_achado() -> None:
    nomes = [f"{PREFIXO}_2026-12-25.parquet".replace("-", "_")]
    pacote = _pacote(CATALOG[DIARIO].ckan_slug, "outro_diretorio", nomes)
    relatorio = discover([pacote])
    assert relatorio.moved_dirs == [
        {"ckan_slug": S3_DIR, "catalogo": S3_DIR, "atual": "outro_diretorio"}
    ]


def test_periodico_continua_alertando_periodo_novo() -> None:
    """Controle: a exceção é só dos diários; um conjunto anual segue comparado."""
    pacote = _pacote(
        "carga-energia", "carga_energia_di", ["CARGA_ENERGIA_2099.parquet"]
    )
    assert discover([pacote]).new_periods == {"carga-energia": ["2099"]}


def test_nenhum_diario_tem_periodo_no_instantaneo() -> None:
    from ons_fetcher.catalog_snapshot import SNAPSHOT

    for dataset_id in CONJUNTOS:
        assert SNAPSHOT[CATALOG[dataset_id].ckan_slug] == (0, "", "")
    assert json.dumps(sorted(SNAPSHOT))  # chaves intactas (93 pacotes)
    assert len(SNAPSHOT) == 93
