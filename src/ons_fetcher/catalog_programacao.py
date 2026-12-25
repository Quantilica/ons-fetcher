"""Catálogo ONS do domínio ``programacao`` — Programação da Operação.

Gerado a partir do ``package_search`` do CKAN do ONS (2026-11-03). Os conjuntos R1
(``tier="r1"``) vêm de :data:`R1_DATASETS_META` e baixam hoje; os demais ficam
listados (``tier="listed"``), com download previsto para releases futuras.

Cinco conjuntos baixam, todos diários (um arquivo por dia no bucket): o balanço do
DESSEM (detalhe e geral), a programação diária, os elementos de fluxo controlado e o
programado contra a previsão das eólicas e solares. Ao contrário do restante do
domínio, cada um é o seu próprio grupo: o ``group``, o ``dataset_id`` e a pasta do
bruto têm o mesmo nome (gramática do identificador de dataset). O grupo
``programacao`` fica só com os dois conjuntos listados. Os dias de cada conjunto vêm
da listagem do bucket a cada rodada; nada aqui nem em :data:`R1_DATASETS_META` fixa o
primeiro ou o último dia.
"""

from __future__ import annotations

from ._catalog_base import OnsDataset, r1_datasets

GROUP = "programacao"

#: ``group`` -> título; ``programacao`` guarda os listados e os demais são os
#: conjuntos diários (um grupo por conjunto, ``group`` == ``dataset_id``).
GROUP_NAMES: dict[str, str] = {
    GROUP: "Programação da Operação",
    "balanco-dessem-detalhe": "DESSEM - Balanço de Energia Detalhado",
    "balanco-dessem-geral": "DESSEM - Balanço de Energia Geral",
    "programacao-diaria": "Dados dos Valores da Programação Diária",
    "programacao-fluxo-controlado": (
        "Dados dos Programados dos Elementos de Fluxo Controlado"
    ),
    "programacao-x-previsao": (
        "Dados dos Valores da Previsão Versus Programado - Eólicas e Solares"
    ),
}

#: Os conjuntos diários, na ordem do catálogo.
DIARIOS: tuple[str, ...] = tuple(g for g in GROUP_NAMES if g != GROUP)

LISTED: tuple[OnsDataset, ...] = (
    OnsDataset(
        slug="descontinuado-dados-do-historico-de-despacho-de-energia-de-01-2021-a-09-2024",
        ckan_slug="descontinuado-dados-do-historico-de-despacho-de-energia-de-01-2021-a-09-2024",
        group=GROUP,
        name="Dados do Histórico de Despacho de Energia de Janeiro/2021 A Setembro/2024",
        s3_dir="hist_despacho_energia",
        prefix="info",
        granularity="annual",
        tier="listed",
        formats=("csv", "parquet"),
        note="Conjunto descontinuado pelo ONS (01/2021 a 09/2024).",
    ),
    OnsDataset(
        slug="oferta_respostademanda",
        ckan_slug="oferta_respostademanda",
        group=GROUP,
        name="Oferta - Resposta à Demanda",
        s3_dir="oferta_respostademanda",
        prefix="OFERTA_RESPOSTADEMANDA",
        granularity="annual",
        tier="listed",
        formats=("csv", "parquet", "xlsx"),
        note="",
    ),
)

DATASETS: dict[str, OnsDataset] = {
    **{slug: ds for group in GROUP_NAMES for slug, ds in r1_datasets(group).items()},
    **{d.slug: d for d in LISTED},
}
