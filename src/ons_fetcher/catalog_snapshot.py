"""Snapshot do CKAN do ONS (2026-12-25): arquivos de dados e período por conjunto.

Usado por :func:`ons_fetcher.discover.discover` para detectar períodos novos.
Chave: slug CKAN → ``(n_arquivos, primeiro_periodo, ultimo_periodo)``; os
períodos são ``AAAA``, ``AAAA-MM`` ou ``AAAA-MM-DD`` (vazio quando estático).

Regerado com a mesma regra da versão anterior: um arquivo por período (formatos
preferidos, sem dicionários); o primeiro e o último período são os da granularidade
do último.

Os cinco conjuntos diários (``balanco_dessem_*`` e ``programacao_*``) não têm período
no instantâneo (``(0, "", "")``): um instantâneo de dias envelhece em 24 horas e faria o
``discover`` alertar todo dia. Os dias deles vêm da listagem do bucket a cada rodada,
e o ``discover`` não compara períodos de conjunto diário (ver
:data:`ons_fetcher.discover.PERIODIC_GRANULARITIES`).
"""

from __future__ import annotations

SNAPSHOT_DATE = "2026-12-25"

SNAPSHOT: dict[str, tuple[int, str, str]] = {
    "ambiente-colaborativo": (0, "", ""),
    "bacia_contorno": (1, "", ""),
    "balanco-energia-subsistema": (27, "2000", "2026"),
    "balanco_dessem_detalhe": (0, "", ""),
    "balanco_dessem_geral": (0, "", ""),
    "capacidade-geracao": (1, "", ""),
    "capacidade-transformacao": (1, "", ""),
    "carga-energia": (27, "2000", "2026"),
    "carga-energia-programada": (0, "", ""),
    "carga-energia-verificada": (0, "", ""),
    "carga-mensal": (1, "", ""),
    "cargaglobal-roraima": (5, "2022", "2026"),
    "classificacao-evt": (1, "", ""),
    "cmo-semanal": (22, "2005", "2026"),
    "cmo-semi-horario": (7, "2020", "2026"),
    "coff_eolica_usi_intrasemihora": (63, "2021-10", "2026-12"),
    "coff_fotovoltaica_intrasemihora": (33, "2024-04", "2026-12"),
    "curva-carga": (27, "2000", "2026"),
    "cvu-usitermica": (22, "2005", "2026"),
    "dados-dos-estudos-do-gt-novomodelo-ct-pmo-pld": (2, "", ""),
    "dados-hidrologicos-res": (96, "1990", "2026"),
    "dados_hidrologicos_ho": (204, "2010-01", "2026-12"),
    "demanda_maxima_di": (3, "2024", "2026"),
    "deprec_fluv": (12, "2015", "2026"),
    "deprec_hidro": (27, "2000", "2026"),
    "descontinuado-dados-do-historico-de-despacho-de-energia-de-01-2021-a-09-2024": (
        4,
        "2021",
        "2024",
    ),
    "disponibilidade_usina": (144, "2015-01", "2026-12"),
    "ear-diario-por-bacia": (27, "2000", "2026"),
    "ear-diario-por-ree-reservatorio-equivalente-de-energia": (11, "2016", "2026"),
    "ear-diario-por-reservatorio": (27, "2000", "2026"),
    "ear-diario-por-subsistema": (27, "2000", "2026"),
    "ena-diario-por-bacia": (27, "2000", "2026"),
    "ena-diario-por-ree-reservatorio-equivalente-de-energia": (11, "2016", "2026"),
    "ena-diario-por-reservatorio": (27, "2000", "2026"),
    "ena-diario-por-subsistema": (27, "2000", "2026"),
    "energia-vertida-turbinavel": (45, "2024-01", "2026-12"),
    "equipamento-controle-reativo": (1, "", ""),
    "fator-capacidade-2": (73, "2022-01", "2026-12"),
    "geracao-exportacao-internacional": (5, "2022", "2026"),
    "geracao-termica-despacho-2": (71, "2022-01", "2026-12"),
    "geracao-usina-2": (82, "2022-01", "2026-12"),
    "geracao_itaipu": (1, "", ""),
    "grandezas_fluviometricas": (96, "1990", "2026"),
    "importacaoenergia-comercial-2": (8, "2019", "2026"),
    "ind-disponibilidade-geracao-sin": (16, "2011", "2026"),
    "ind_confiarb_atls": (1, "", ""),
    "ind_confiarb_ccal": (1, "", ""),
    "ind_confiarb_ccat": (1, "", ""),
    "ind_confiarb_ciper": (1, "", ""),
    "ind_confiarb_dreq_freq": (1, "", ""),
    "ind_confiarb_energianaosuprida": (1, "", ""),
    "ind_confiarb_robustez": (1, "", ""),
    "ind_confiarb_severidade": (1, "", ""),
    "ind_disponibilidade_fgeracao_uge_anual": (1, "", ""),
    "ind_disponibilidade_fgeracao_uge_mensal": (26, "2001", "2026"),
    "ind_disponibilidade_ft_conversor": (7, "2020", "2026"),
    "ind_disponibilidade_ft_reativo": (16, "2011", "2026"),
    "ind_disponibilidade_ft_trlt": (16, "2011", "2026"),
    "ind_providencia_ecpa_pcpa": (1, "", ""),
    "ind_qualid_dfd_evento": (1, "", ""),
    "ind_qualid_dfd_meano": (1, "", ""),
    "ind_qualid_dfp_regime": (1, "", ""),
    "intercambio-internacional": (27, "2000", "2026"),
    "intercambio-nacional": (27, "2000", "2026"),
    "intercambio_modalidade": (27, "2000", "2026"),
    "interrupcao_carga": (1, "", ""),
    "linha-transmissao": (1, "", ""),
    "modalidade-usina": (1, "", ""),
    "newave-matriz-pmo": (13, "2025-12", "2026-12"),
    "newave-previsao-unsi-pmo": (13, "2025-12", "2026-12"),
    "newave-resultados-pmo": (13, "2025-12", "2026-12"),
    "oferta_respostademanda": (4, "2023", "2026"),
    "ofertapreco-importacao": (8, "2019", "2026"),
    "precipitacao-estacao": (2, "2020", "2021"),
    "previsaocargaglobalpmo": (1, "", ""),
    "programacao_diaria": (0, "", ""),
    "programacao_fluxo_controlado": (0, "", ""),
    "programacao_x_previsao": (0, "", ""),
    "res_cotaareavolume": (1, "", ""),
    "res_volumeespera": (21, "2006", "2027"),
    "reservatorio": (1, "", ""),
    "restricao_coff_eolica_detail": (63, "2021-10", "2026-12"),
    "restricao_coff_eolica_usi": (63, "2021-10", "2026-12"),
    "restricao_coff_fotovoltaica": (33, "2024-04", "2026-12"),
    "restricao_coff_fotovoltaica_detail": (33, "2024-04", "2026-12"),
    "subestacao": (1, "", ""),
    "taxa_teif_teip": (1, "", ""),
    "taxa_teif_teip_oper": (1, "", ""),
    "taxa_teif_teip_parametro": (7, "2020", "2026"),
    "uge_opera_csi": (6, "2021", "2026"),
    "usi_servicoancilar_sandbox": (13, "2026-01", "2026-11"),
    "usina_conjunto": (1, "", ""),
    "usina_pqu": (1, "", ""),
}

# Conjuntos do CKAN que não são dados baixáveis (sem arquivo no bucket).
EXCLUDED: dict[str, str] = {
    "ambiente-colaborativo": "link externo (GitHub), sem arquivo de dados",
}
