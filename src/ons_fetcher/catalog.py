"""Dataset catalog for ons-fetcher.

Os descritores em :data:`R1_DATASETS_META` dizem *o que* cada dataset é
(grupo, granularidade, prefixo), mas não *qual arquivo* existe hoje: o ONS
renomeia e muda a extensão dos objetos sem aviso. O catálogo lista o bucket S3
público e monta uma entrada por objeto real, evitando 404 em massa.

O catálogo é em duas camadas, com um módulo ``catalog_<dominio>.py`` por grupo:

- ``tier="r1"``: baixa hoje; é o que :func:`list_datasets` devolve (e o que o
  ``sync`` baixa);
- ``tier="listed"``: conhecido e catalogado, com download em release futura;
  visível em :func:`catalog_rows` e no comando ``catalogo``.
"""

from __future__ import annotations

import datetime as dt
import re
from collections.abc import Iterator
from contextlib import contextmanager
from dataclasses import dataclass
from typing import Any

from quantilica.core.logging import get_logger

from . import (
    catalog_cadastros,
    catalog_carga,
    catalog_geracao,
    catalog_hidrologia,
    catalog_indicadores,
    catalog_intercambio,
    catalog_pmo,
    catalog_precos,
    catalog_programacao,
)
from ._catalog_base import DatasetEntry, GroupInfo, OnsDataset
from .client import OnsClient
from .constants import R1_DATASETS_META, S3_BASE_URL

__all__ = [
    "DatasetEntry",
    "GroupInfo",
    "GROUPS",
    "GROUP_ALIASES",
    "MACRO_ALIASES",
    "CATALOG",
    "OnsDataset",
    "catalog_rows",
    "expand_group",
    "DiscoveryFailure",
    "group_failure_records",
    "group_failures",
    "list_datasets",
    "tolerate_listing_failures",
]

_MODULES = [
    catalog_carga,
    catalog_hidrologia,
    catalog_geracao,
    catalog_precos,
    catalog_intercambio,
    catalog_cadastros,
    catalog_programacao,
    catalog_indicadores,
    catalog_pmo,
]

# slug -> descritor, de todos os conjuntos catalogados (R1 e listados).
CATALOG: dict[str, OnsDataset] = {
    slug: ds for mod in _MODULES for slug, ds in mod.DATASETS.items()
}

# Um módulo declara um grupo (``GROUP``/``NAME``) ou vários (``GROUP_NAMES``: o PMO, em
# que cada conjunto é o seu próprio grupo).
GROUP_NAMES: dict[str, str] = {
    group: name
    for mod in _MODULES
    for group, name in (
        mod.GROUP_NAMES if hasattr(mod, "GROUP_NAMES") else {mod.GROUP: mod.NAME}
    ).items()
}

logger = get_logger(__name__)


@dataclass(frozen=True)
class DiscoveryFailure:
    """Uma falha de descoberta: o conjunto, a classe do erro, a causa e a URL."""

    item: str
    error_class: str
    error: str
    url: str = ""

    def __str__(self) -> str:
        return f"{self.item}: {self.error_class}: {self.error}"


# cache por processo: s3_dir -> lista de objetos
_KEYS_CACHE: dict[str, list[dict[str, Any]]] = {}
# cache por processo: grupo -> entradas montadas (só de descoberta sem falha)
_GROUP_CACHE: dict[str, list[dict[str, Any]]] = {}
# grupo -> falhas de descoberta da última listagem (``<conjunto>: <causa>``); vazio
# quando a descoberta do grupo deu certo. Fica fora do ``_GROUP_CACHE`` de propósito.
_FAILURES: dict[str, list[DiscoveryFailure]] = {}
# Verdadeiro dentro de ``tolerate_listing_failures()``: a listagem do bucket que
# falha vira falha de descoberta registrada em vez de levantar ``CatalogListingError``.
_TOLERANT_LISTING = False
# Quantos nomes de objeto os avisos e as falhas citam.
_MAX_EXEMPLOS = 5

_SKIP_NAME_HINTS = ("dicionario", "dictionary", "metadados")
_EXT_RANK = {"parquet": 0, "csv": 1, "zip": 2, "xlsx": 3}


def _best(objects: list[dict[str, Any]]) -> dict[str, Any]:
    """Escolhe o melhor formato disponível (parquet > csv > zip > xlsx)."""
    return min(
        objects,
        key=lambda o: (_EXT_RANK.get(_ext(o["name"]), 9), -int(o.get("size") or 0)),
    )


def _keys(s3_dir: str) -> list[dict[str, Any]]:
    """Lista (com cache) os objetos reais de um diretório do bucket."""
    if s3_dir not in _KEYS_CACHE:
        _KEYS_CACHE[s3_dir] = OnsClient().list_dataset_keys(s3_dir)
    return _KEYS_CACHE[s3_dir]


def _ext(name: str) -> str:
    return name.rsplit(".", 1)[-1].lower() if "." in name else "parquet"


def _entry(
    slug: str,
    meta: dict[str, Any],
    obj: dict[str, Any],
    *,
    year: int | None = None,
    month: int | None = None,
    day: int | None = None,
) -> DatasetEntry:
    period = ""
    if year is not None and month is not None and day is not None:
        period = f" ({year}-{month:02d}-{day:02d})"
        entry_id = f"{slug}_{year}_{month:02d}_{day:02d}"
    elif year is not None and month is not None:
        period = f" ({year}-{month:02d})"
        entry_id = f"{slug}_{year}_{month:02d}"
    elif year is not None:
        period = f" ({year})"
        entry_id = f"{slug}_{year}"
    else:
        entry_id = slug
    return DatasetEntry(
        id=entry_id,
        base_id=slug,
        name=f"{meta['name']}{period}",
        url=f"{S3_BASE_URL}/{meta['s3_dir']}/{obj['name']}",
        ext=_ext(obj["name"]),
        group=meta["group"],
        year=year,
        month=month,
        day=day,
    )


def _dias_do_bucket(
    slug: str,
    meta: dict[str, Any],
    objects: list[dict[str, Any]],
    casados: set[str],
) -> list[DatasetEntry]:
    """Uma entrada por dia, a partir dos objetos ``<PREFIXO>_AAAA_MM_DD.<ext>``.

    A lista de dias é a do bucket no momento da listagem: não há primeiro nem último dia
    no código. Os dias que a fonte não publicou não aparecem e não são inventados (o
    bucket tem lacunas de um a nove dias por conjunto). Um nome com data impossível
    (``2026_02_30``) não casa e cai em "sobras", com o aviso. O dia pode vir em mais
    de um formato; vale o melhor (parquet, csv, zip, xlsx).
    """
    pattern = re.compile(
        rf"^{re.escape(str(meta['prefix']))}_(\d{{4}})_(\d{{2}})_(\d{{2}})\."
        r"(parquet|csv|zip|xlsx)$",
        re.IGNORECASE,
    )
    por_dia: dict[dt.date, list[dict[str, Any]]] = {}
    for obj in objects:
        match = pattern.match(obj["name"])
        if not match:
            continue
        try:
            dia = dt.date(int(match.group(1)), int(match.group(2)), int(match.group(3)))
        except ValueError:
            continue
        casados.add(obj["name"])
        por_dia.setdefault(dia, []).append(obj)
    return [
        _entry(slug, meta, _best(objs), year=dia.year, month=dia.month, day=dia.day)
        for dia, objs in sorted(por_dia.items())
    ]


def _exemplos(objs: list[dict[str, Any]]) -> str:
    """Até ``_MAX_EXEMPLOS`` nomes de objeto, para avisos e falhas."""
    nomes = sorted(str(o["name"]) for o in objs)
    resto = len(nomes) - _MAX_EXEMPLOS
    texto = ", ".join(nomes[:_MAX_EXEMPLOS])
    return f"{texto}, ... (+{resto})" if resto > 0 else texto


def _prefixos_irmaos(slug: str, meta: dict[str, Any]) -> tuple[str, ...]:
    """Prefixos (``PREFIXO_``) dos outros conjuntos R1 do mesmo diretório do bucket.

    Um diretório pode ter duas séries de arquivos que são conjuntos distintos (o
    NEWAVE publica o resultado completo e o do cenário médio no mesmo pacote); os
    objetos da série irmã não são "sobra" nem "padrão que não casa" deste conjunto.
    """
    proprio = str(meta["prefix"]).upper()
    return tuple(
        f"{str(outro['prefix']).upper()}_"
        for outro_slug, outro in R1_DATASETS_META.items()
        if outro_slug != slug
        and outro["s3_dir"] == meta["s3_dir"]
        and not proprio.startswith(str(outro["prefix"]).upper())
    )


def _entries_for_dataset(
    slug: str,
    meta: dict[str, Any],
    failures: list[DiscoveryFailure] | None = None,
) -> list[DatasetEntry]:
    """Monta as entradas de um dataset a partir dos objetos reais do S3.

    O ONS renomeia objetos sem aviso e os nomes são casados por padrão: objeto do
    prefixo que não casa vai a WARNING (contagem e até cinco exemplos) e um dataset
    que fica sem nenhum arquivo, com o prefixo cheio de objetos, é falha de
    descoberta (``failures``), não "nada a baixar".
    """
    prefix = str(meta["prefix"])
    granularity = meta["granularity"]
    todos = _keys(meta["s3_dir"])
    irmaos = _prefixos_irmaos(slug, meta)
    objects = [
        o
        for o in todos
        if not any(h in o["name"].lower() for h in _SKIP_NAME_HINTS)
        and not o["name"].upper().startswith(irmaos)
    ]
    casados: set[str] = set()

    entries: list[DatasetEntry] = []
    if granularity == "daily":
        entries = _dias_do_bucket(slug, meta, objects, casados)
        return _conferir(slug, meta, entries, objects, casados, failures)

    if granularity in ("annual", "mixed"):
        # faixa anual; em granularidade mista pode ter prefixo proprio
        annual_prefix = str(meta.get("annual_prefix") or prefix)
        pattern = re.compile(
            rf"^{re.escape(annual_prefix)}_(\d{{4}})\.(parquet|csv|zip|xlsx)$",
            re.IGNORECASE,
        )
        por_ano: dict[int, list[dict[str, Any]]] = {}
        for obj in objects:
            match = pattern.match(obj["name"])
            if match:
                casados.add(obj["name"])
                por_ano.setdefault(int(match.group(1)), []).append(obj)
        entries += [
            _entry(slug, meta, _best(objs), year=year)
            for year, objs in sorted(por_ano.items())
        ]
        if granularity == "annual":
            return _conferir(slug, meta, entries, objects, casados, failures)

    if granularity in ("monthly", "mixed"):
        pattern = re.compile(
            rf"^{re.escape(prefix)}_(\d{{4}})_(\d{{2}})\.(parquet|csv|zip|xlsx)$",
            re.IGNORECASE,
        )
        por_mes: dict[tuple[int, int], list[dict[str, Any]]] = {}
        for obj in objects:
            match = pattern.match(obj["name"])
            if match:
                casados.add(obj["name"])
                key = (int(match.group(1)), int(match.group(2)))
                por_mes.setdefault(key, []).append(obj)
        entries += [
            _entry(slug, meta, _best(objs), year=year, month=month)
            for (year, month), objs in sorted(por_mes.items())
        ]
        return _conferir(slug, meta, entries, objects, casados, failures)

    # static: arquivos cujo nome contém o prefixo; senão, o maior objeto
    com_prefixo = [o for o in objects if prefix.upper() in o["name"].upper()]
    candidatos = com_prefixo or sorted(
        objects, key=lambda o: int(o.get("size") or 0), reverse=True
    )
    if objects and not com_prefixo:
        logger.warning(
            "ONS %s: nenhum objeto de dataset/%s/ contém o prefixo %r; usado o "
            "maior (%s) entre %d: %s",
            slug,
            meta["s3_dir"],
            prefix,
            candidatos[0]["name"],
            len(objects),
            _exemplos(objects),
        )
    entries = [_entry(slug, meta, _best(candidatos))] if candidatos else []
    casados = {o["name"] for o in com_prefixo}
    # Sem nenhum objeto com o prefixo o aviso acima já cobre todos os objetos.
    return _conferir(
        slug, meta, entries, objects, casados, failures, avisar_sobras=bool(com_prefixo)
    )


def _conferir(
    slug: str,
    meta: dict[str, Any],
    entries: list[DatasetEntry],
    objects: list[dict[str, Any]],
    casados: set[str],
    failures: list[DiscoveryFailure] | None,
    *,
    avisar_sobras: bool = True,
) -> list[DatasetEntry]:
    """Avisa os objetos que não casaram e acusa o dataset que ficou sem arquivo.

    ``objects`` são os objetos de dados do prefixo (sem dicionário e metadados,
    ignorados por desenho): só eles contam para dizer que o prefixo "tem objetos".
    Uma pasta só com dicionário não é falha.
    """
    s3_dir = meta["s3_dir"]
    sobras = [o for o in objects if o["name"] not in casados]
    if sobras and avisar_sobras:
        logger.warning(
            "ONS %s: %d objeto(s) de dataset/%s/ não casam o padrão do catálogo "
            "(prefixo %r) e não são coletados: %s",
            slug,
            len(sobras),
            s3_dir,
            meta["prefix"],
            _exemplos(sobras),
        )
    if entries:
        return entries
    if objects:
        falha = DiscoveryFailure(
            slug,
            "PadraoNaoCasa",
            f"dataset/{s3_dir}/ tem {len(objects)} objeto(s) de dados e nenhum casa "
            f"o padrão do catálogo (prefixo {meta['prefix']!r}, granularidade "
            f"{meta['granularity']}); o ONS renomeou os arquivos? "
            f"exemplos: {_exemplos(objects)}",
            f"{S3_BASE_URL}/{s3_dir}/",
        )
        logger.error("ONS: %s", falha)
        if failures is not None:
            failures.append(falha)
    else:
        logger.warning(
            "ONS %s: dataset/%s/ não tem nenhum objeto de dados", slug, s3_dir
        )
    return entries


@contextmanager
def tolerate_listing_failures() -> Iterator[None]:
    """Dentro do bloco, falha ao listar o bucket vira falha de descoberta registrada.

    Fora dele, a listagem que falha levanta :class:`CatalogListingError` ao fim do
    grupo (``sync`` e ``list`` terminam com erro). O ``check`` usa o bloco para
    gravar o plano dos demais conjuntos.
    """
    global _TOLERANT_LISTING
    anterior, _TOLERANT_LISTING = _TOLERANT_LISTING, True
    try:
        yield
    finally:
        _TOLERANT_LISTING = anterior


class CatalogListingError(RuntimeError):
    """A listagem de um ou mais diretórios do bucket falhou."""


def _group_entries(group: str) -> list[dict[str, Any]]:
    """Entradas do grupo (descobertas uma vez por processo).

    Falha na listagem de um diretório é registrada (``warning``) e, ao final do
    grupo, levanta :class:`CatalogListingError`; o resultado parcial não é
    guardado em cache, para que um diretório fora do ar não suma do catálogo
    em silêncio.
    """
    if group in _GROUP_CACHE:
        return _GROUP_CACHE[group]
    entries: list[dict[str, Any]] = []
    falhas: list[str] = []
    descoberta: list[DiscoveryFailure] = []
    for slug, meta in R1_DATASETS_META.items():
        if meta["group"] != group:
            continue
        try:
            entries.extend(
                e.to_dict() for e in _entries_for_dataset(slug, meta, descoberta)
            )
        except Exception as exc:  # noqa: BLE001 - registra e segue p/ listar todas as falhas
            logger.warning("Falha ao listar o diretório de %s: %s", slug, exc)
            falhas.append(slug)
            descoberta.append(
                DiscoveryFailure(
                    slug,
                    type(exc).__name__,
                    str(exc),
                    f"{S3_BASE_URL}/{meta['s3_dir']}/",
                )
            )
    if falhas and not _TOLERANT_LISTING:
        raise CatalogListingError(
            f"Listagem falhou no grupo {group!r}: {', '.join(falhas)}"
        )
    if descoberta:
        # Falha de descoberta (padrão que não casa mais): o ``sync`` a conta como
        # erro e a próxima listagem tenta de novo, em vez de repetir o catálogo furado.
        _FAILURES[group] = descoberta
    else:
        _FAILURES.pop(group, None)
        _GROUP_CACHE[group] = entries
    return entries


def group_failures(group: str) -> list[str]:
    """Falhas de descoberta da última listagem do ``group`` (grupo ou apelido).

    Cada item é ``<conjunto>: <classe>: <causa>``. Vazio quando a descoberta deu
    certo ou o grupo nunca foi listado.
    """
    return [str(f) for f in group_failure_records(group)]


def group_failure_records(group: str) -> list[DiscoveryFailure]:
    """Como :func:`group_failures`, com o conjunto, a classe e a causa em campos."""
    records: list[DiscoveryFailure] = []
    for canon in expand_group(group):
        records.extend(_FAILURES.get(canon, []))
    return records


GROUPS: dict[str, dict[str, Any]] = {
    grp: {"name": name, "entries": []} for grp, name in GROUP_NAMES.items()
}

# Macro-aliases: um apelido que engloba vários grupos canônicos (as áreas do CKAN).
MACRO_ALIASES: dict[str, list[str]] = {
    "avaliacao-da-operacao": [
        "carga",
        "hidrologia",
        "geracao",
        "intercambio",
        "indicadores",
    ],
    "programacao-da-operacao": [
        "programacao",
        *catalog_programacao.DIARIOS,
        "precos",
    ],
    "integracao-de-instalacoes": ["cadastros"],
    "energia": ["carga", "geracao", "precos", "intercambio"],
    # Área "Planejamento da Operação" do CKAN: o PMO e o NEWAVE.
    "planejamento-da-operacao": list(catalog_pmo.GROUP_NAMES),
}

GROUP_ALIASES: dict[str, list[str]] = {
    **MACRO_ALIASES,
    "padrao": ["carga"],
    "sin": ["carga"],
    "hidro": ["hidrologia"],
    "ear": ["hidrologia"],
    "ena": ["hidrologia"],
    "cmo": ["precos"],
    "preco": ["precos"],
    "usinas": ["geracao"],
    "troca": ["intercambio"],
    "cadastro": ["cadastros"],
    "pmo": list(catalog_pmo.GROUP_NAMES),
    # Os cinco conjuntos diários da programação (um arquivo por dia) e os dois do
    # balanço do DESSEM.
    "programacao-por-dia": list(catalog_programacao.DIARIOS),
    "dessem": ["balanco-dessem-detalhe", "balanco-dessem-geral"],
    "newave": [
        "newave-matriz-pmo",
        "newave-previsao-unsi-pmo",
        "newave-resultados-pmo",
        "newave-resultados-media-pmo",
    ],
}


def expand_group(key: str) -> list[str]:
    """Expande um grupo, alias ou macro-alias em ids canônicos de grupo.

    Raises:
        ValueError: Se ``key`` não for grupo nem alias.
    """
    if key in GROUPS:
        return [key]
    targets = GROUP_ALIASES.get(key)
    if targets is None:
        raise ValueError(f"Grupo desconhecido: {key!r}")
    return [t for t in targets if t in GROUPS]


def list_datasets(group: str | None = None) -> list[dict[str, Any]]:
    """Lista os objetos reais do bucket dos conjuntos R1, por grupo.

    Só o tier ``r1`` baixa hoje; os conjuntos ``listed`` aparecem em
    :func:`catalog_rows`.
    """
    groups = list(GROUPS) if group is None else expand_group(group)
    entries: list[dict[str, Any]] = []
    for group_id in groups:
        for entry in _group_entries(group_id):
            if entry not in entries:
                entries.append(entry)
    return entries


def catalog_rows(
    group: str | None = None, tier: str | None = None
) -> list[dict[str, Any]]:
    """Linhas do catálogo estático (um conjunto por linha), sem rede.

    Args:
        group: Grupo, alias ou macro-alias; ``None`` lista todos.
        tier: ``"r1"`` ou ``"listed"``; ``None`` lista ambos.
    """
    groups = set(GROUPS if group is None else expand_group(group))
    return [
        ds.to_dict()
        for ds in CATALOG.values()
        if ds.group in groups and (tier is None or ds.tier == tier)
    ]
