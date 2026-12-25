"""Catálogo ONS do PMO e do NEWAVE (Programa Mensal da Operação).

Cinco conjuntos baixam hoje (``tier="r1"``, de :data:`R1_DATASETS_META`) e um fica
listado (``tier="listed"``). Ao contrário dos demais módulos, cada conjunto é o seu
próprio grupo: o ``group``, o ``dataset_id`` e a pasta do bruto têm o mesmo nome
(ver a gramática do identificador de dataset). O apelido ``pmo`` (e o macro-apelido
``planejamento-da-operacao``, a área do CKAN) seleciona todos de uma vez.

O conjunto ``estudos-gt-novomodelo-ct-pmo-pld`` são dois ZIPs com os estudos do GT
Novo Modelo do CT PMO/PLD, 36,5 GB no total (15,7 GB e 20,8 GB), e fica só listado:
o ``sync`` não os baixa. Não é tabela (decks de entrada do modelo e saídas em
formato próprio); mesmo se fosse baixado, o conversor não os leria.
"""

from __future__ import annotations

from ._catalog_base import OnsDataset, r1_datasets

#: ``group`` -> título; um grupo por conjunto (``group`` == ``dataset_id``).
GROUP_NAMES: dict[str, str] = {
    "newave-matriz-pmo": "NEWAVE - Matriz de Energia Elétrica do PMO",
    "newave-previsao-unsi-pmo": (
        "NEWAVE - Previsão de Geração das Usinas Não Simuladas Individualmente do PMO"
    ),
    "newave-resultados-pmo": "NEWAVE - Resultados da Simulação Final do PMO (completo)",
    "newave-resultados-media-pmo": (
        "NEWAVE - Resultados da Simulação Final do PMO (cenário médio)"
    ),
    "previsao-carga-global-pmo": "Previsão de Carga Global para o PMO",
    "estudos-gt-novomodelo-ct-pmo-pld": "Estudos do GT Novo Modelo do CT PMO/PLD",
}

LISTED: tuple[OnsDataset, ...] = (
    OnsDataset(
        slug="estudos-gt-novomodelo-ct-pmo-pld",
        ckan_slug="dados-dos-estudos-do-gt-novomodelo-ct-pmo-pld",
        group="estudos-gt-novomodelo-ct-pmo-pld",
        name="Dados dos Estudos do GT-NovoModelo - CT PMO/PLD",
        s3_dir="dados_gt_novomodelo_ct_pmo_pld",
        prefix="PMO",
        granularity="static",
        tier="listed",
        formats=("zip",),
        note=(
            "Dois ZIPs (PMOjan26.zip, 15,7 GB; PMOset26.zip, 20,8 GB; 36,5 GB no "
            "total, 2026-12-25), com os decks e as saídas dos estudos do GT; não é "
            "tabela. Listado: o sync não baixa."
        ),
    ),
)

DATASETS: dict[str, OnsDataset] = {
    **{slug: ds for group in GROUP_NAMES for slug, ds in r1_datasets(group).items()},
    **{d.slug: d for d in LISTED},
}
