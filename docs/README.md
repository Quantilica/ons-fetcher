# Operador Nacional do Sistema Elétrico — ONS (`ons`)

O `ons-fetcher` coleta os dados abertos do Operador Nacional do Sistema Elétrico (ONS), o órgão que coordena e controla a operação das usinas e das linhas de transmissão do Sistema Interligado Nacional (SIN), e os converte para o lake em Parquet particionado por ano (e mês, nos conjuntos horários mais recentes). Os dados cobrem carga, hidrologia (energia armazenada e afluente, vazões), geração, preços (CMO e CVU), intercâmbios e cadastros de usinas e reservatórios.

O fetcher declara **33 datasets**, os conjuntos que baixa hoje (o catálogo do fetcher lista outros conjuntos do ONS, ainda sem download). Os cinco do PMO e do NEWAVE e os cinco diários da programação, mais recentes, já nascem na gramática do identificador de dataset (cada um é a própria pasta no bruto); os 23 anteriores seguem com pastas temáticas até o lote de migração do ONS.

## Carga

| Dataset | O que é | Granularidade | Cobertura | Página |
|---|---|---|---|---|
| `carga-energia` | Carga de Energia Diária | diária | 2000 a 2026 | [carga-energia](datasets/carga-energia.md) |
| `carga-mensal` | Carga de Energia Mensal | mensal | 2000 a 2026 | [carga-mensal](datasets/carga-mensal.md) |
| `curva-carga` | Curva de Carga Horária | horária | 2000 a 2026 | [curva-carga](datasets/curva-carga.md) |

## Hidrologia (EAR, ENA e dados hidráulicos)

| Dataset | O que é | Granularidade | Cobertura | Página |
|---|---|---|---|---|
| `ear-diario-por-bacia` | EAR Diário por Bacia | diária | 2000 a 2026 | [ear-diario-por-bacia](datasets/ear-diario-por-bacia.md) |
| `ear-diario-por-ree` | EAR Diário por REE - Reservatório Equivalente de Energia | diária | 2016 a 2026 | [ear-diario-por-ree](datasets/ear-diario-por-ree.md) |
| `ear-diario-por-reservatorio` | EAR Diário por Reservatório | diária | 2000 a 2026 | [ear-diario-por-reservatorio](datasets/ear-diario-por-reservatorio.md) |
| `ear-diario-por-subsistema` | EAR Diário por Subsistema | diária | 2000 a 2026 | [ear-diario-por-subsistema](datasets/ear-diario-por-subsistema.md) |
| `ena-diario-por-bacia` | ENA Diário por Bacia | diária | 2000 a 2026 | [ena-diario-por-bacia](datasets/ena-diario-por-bacia.md) |
| `ena-diario-por-ree` | ENA Diário por REE - Reservatório Equivalente de Energia | diária | 2016 a 2026 | [ena-diario-por-ree](datasets/ena-diario-por-ree.md) |
| `ena-diario-por-reservatorio` | ENA Diário por Reservatório | diária | 2000 a 2026 | [ena-diario-por-reservatorio](datasets/ena-diario-por-reservatorio.md) |
| `ena-diario-por-subsistema` | ENA Diário por Subsistema | diária | 2000 a 2026 | [ena-diario-por-subsistema](datasets/ena-diario-por-subsistema.md) |
| `dados-hidrologicos-res` | Dados Hidráulicos por Reservatório – Base diária | diária | 1960 a 2026 | [dados-hidrologicos-res](datasets/dados-hidrologicos-res.md) |

## Geração

| Dataset | O que é | Granularidade | Cobertura | Página |
|---|---|---|---|---|
| `geracao-usina-2` | Geração por Usina em Base Horária | horária | 2000 a 2026 | [geracao-usina-2](datasets/geracao-usina-2.md) |
| `fator-capacidade-2` | Fator de Capacidade de Geração Eólica e Solar | horária | 2009 a 2026 | [fator-capacidade-2](datasets/fator-capacidade-2.md) |

## Preços (CMO e CVU)

| Dataset | O que é | Granularidade | Cobertura | Página |
|---|---|---|---|---|
| `cmo-semanal` | CMO Semanal | semanal | 2005 a 2026 | [cmo-semanal](datasets/cmo-semanal.md) |
| `cmo-semi-horario` | CMO Semi-Horário | semi-horária (30 minutos) | 2020 a 2026 | [cmo-semi-horario](datasets/cmo-semi-horario.md) |
| `cvu-usitermica` | CVU das Usina Térmicas | semanal (por revisão do PMO) | 2005 a 2026 | [cvu-usitermica](datasets/cvu-usitermica.md) |

## Balanço e intercâmbio

| Dataset | O que é | Granularidade | Cobertura | Página |
|---|---|---|---|---|
| `balanco-energia-subsistema` | Balanço de Energia nos Subsistemas | horária | 2000 a 2026 | [balanco-energia-subsistema](datasets/balanco-energia-subsistema.md) |
| `intercambio-nacional` | Intercâmbios Entre Subsistemas | horária | 2000 a 2026 | [intercambio-nacional](datasets/intercambio-nacional.md) |
| `intercambio-internacional` | Intercâmbio do SIN com Outros Países | horária | 2000 a 2026 | [intercambio-internacional](datasets/intercambio-internacional.md) |

## Cadastros

| Dataset | O que é | Granularidade | Cobertura | Página |
|---|---|---|---|---|
| `capacidade-geracao` | Capacidade Instalada de Geração | retrato do dia (sem histórico) | retrato do dia | [capacidade-geracao](datasets/capacidade-geracao.md) |
| `reservatorio` | Reservatórios | retrato do dia (sem histórico) | retrato do dia | [reservatorio](datasets/reservatorio.md) |
| `usina_conjunto` | Dados do Relacionamento Entre Conjuntos e Usinas | histórico de vínculos (retrato do dia) | retrato do dia | [usina_conjunto](datasets/usina_conjunto.md) |

## PMO e NEWAVE

Conjuntos do Programa Mensal da Operação (PMO): cada arquivo é uma edição do PMO (um por mês, de 2025-12 em diante), com o código da edição em `codigo_pmo`, e a partição `ano`/`mes` é a da edição.

| Dataset | O que é | Granularidade | Cobertura | Página |
|---|---|---|---|---|
| `newave-matriz-pmo` | Matriz de Energia Elétrica do PMO (movimentos de capacidade das usinas no NEWAVE) | por data do cronograma, uma edição do PMO por arquivo | 2025-12 a 2026-12 | [newave-matriz-pmo](datasets/newave-matriz-pmo.md) |
| `newave-previsao-unsi-pmo` | Previsão de geração das usinas não simuladas individualmente | mensal, por patamar de carga | 2025-12 a 2026-12 | [newave-previsao-unsi-pmo](datasets/newave-previsao-unsi-pmo.md) |
| `newave-resultados-pmo` | Resultados da simulação final do NEWAVE, versão completa (todos os cenários, faixas de patamar) | mensal | 2025-12 a 2026-12 | [newave-resultados-pmo](datasets/newave-resultados-pmo.md) |
| `newave-resultados-media-pmo` | Resultados da simulação final do NEWAVE, cenário médio | mensal | 2025-12 a 2026-12 | [newave-resultados-media-pmo](datasets/newave-resultados-media-pmo.md) |
| `previsao-carga-global-pmo` | Previsão de carga global para o PMO | mensal (retrato dos três anos mais recentes) | 2024 a 2026 | [previsao-carga-global-pmo](datasets/previsao-carga-global-pmo.md) |

**Só no catálogo, sem download:** `estudos-gt-novomodelo-ct-pmo-pld` (pacote `dados-dos-estudos-do-gt-novomodelo-ct-pmo-pld`) são dois ZIPs (`PMOjan26.zip`, 15,7 GB, e `PMOset26.zip`, 20,8 GB; 36,5 GB no total em 2026-12-25) com os decks e as saídas dos estudos do grupo de trabalho do CT PMO/PLD sobre a redução do horizonte de estudo. O `PMOset26.zip` guarda nove ZIPs aninhados de saídas do NEWAVE (`saidas_set26_*`, sem compressão) e o primeiro, lido só pelo diretório central, traz sete arquivos de saída do modelo (`forward.dat`, `cortes-010.dat`, `pmo.dat`, `newave.tim`...), não tabelas. O diretório central do `PMOjan26.zip` não aparece nos últimos 4 MB do arquivo (o ZIP parece incompleto na fonte). Por serem do tamanho que são e não tabulares, o fetcher só os cataloga (`catalogo pmo`); o `sync` não os baixa, e não há página de dados nem esquema.

O `newave-resultados-pmo` tem cerca de 0,5 bilhão de linhas (475 MB de Parquet); o infinito que o ONS publica nas faixas `_inf` e `_sup` vira nulo com a marca `sem_limite` (ver a página). O `newave-resultados-media-pmo` é o recorte do cenário médio do completo.

## Programação diária e balanço do DESSEM

Cinco conjuntos com **um arquivo por dia** (o dia de programação), de 2024-10 ou 2025-05 em diante, e 48 patamares de meia hora por dia (dedução: o dicionário do ONS diz só "Número do Patamar"; ver a página de cada um). O catálogo não tem primeiro nem último dia: a lista de dias vem da listagem do bucket a cada execução, e a partição do lake é `ano`/`mes` com um Parquet por dia. A fonte tem lacunas de um a nove dias por conjunto, que o fetcher não preenche.

| Dataset | O que é | Granularidade | Cobertura | Página |
|---|---|---|---|---|
| `balanco-dessem-detalhe` | Balanço do DESSEM por subsistema, com a geração por fonte (hidráulica, PCH, térmica, PCT, eólica, fotovoltaica, MMGD) | diária, 48 patamares | 2025-05 a 2026-12 | [balanco-dessem-detalhe](datasets/balanco-dessem-detalhe.md) |
| `balanco-dessem-geral` | Balanço do DESSEM por subsistema, agregado (renovável, hidráulica, térmica) | diária, 48 patamares | 2025-05 a 2026-12 | [balanco-dessem-geral](datasets/balanco-dessem-geral.md) |
| `programacao-diaria` | Programação por usina (geração programada, disponibilidade e parcelas das térmicas) | diária, 48 patamares | 2024-10 a 2026-12 | [programacao-diaria](datasets/programacao-diaria.md) |
| `programacao-fluxo-controlado` | Carga programada dos elementos de fluxo controlado (elos, back-to-back, defasadores) | diária, 48 patamares | 2024-10 a 2026-12 | [programacao-fluxo-controlado](datasets/programacao-fluxo-controlado.md) |
| `programacao-x-previsao` | Previsão e programado das usinas eólicas e solares | diária, 48 patamares | 2024-10 a 2026-12 | [programacao-x-previsao](datasets/programacao-x-previsao.md) |

Os apelidos `programacao-por-dia` (os cinco) e `dessem` (os dois balanços) selecionam grupos de uma vez. O `programacao-diaria` e o `programacao-x-previsao` têm de 21 a 156 milhões de linhas (98 MB de Parquet cada): filtre por `ano` e `mes` antes de ler. O `balanco-dessem-detalhe` tem 34 dias com menos de 48 patamares; o `balanco-dessem-geral`, nenhum.

## Como o ONS publica

- O ONS mantém um portal CKAN de dados abertos (https://dados.ons.org.br) e hospeda os arquivos em um bucket S3 público (programa de dados abertos da AWS). Cada conjunto tem arquivos por ano (ou por mês), nos formatos Parquet, CSV e XLSX, e um dicionário de dados em PDF e JSON.
- Os conjuntos são atualizados todos os dias (em geral às 12h e 19h; os dados hidrológicos três vezes ao dia). O ONS avisa que os dados passam por consistência recorrente e podem ser corrigidos depois de publicados.
- Os arquivos do ano corrente são reenviados a cada atualização; os cadastros (capacidade, reservatórios, usinas e conjuntos) são retratos do dia, sem histórico.
- O fetcher lista o bucket, escolhe o melhor formato de cada período (Parquet, depois CSV, ZIP, XLSX) e baixa só os arquivos novos ou alterados.
- A licença do portal é Creative Commons Atribuição (CC BY).
- Os cinco conjuntos da programação diária têm um arquivo por dia (o do dia D costuma sair no dia anterior). A cada execução o fetcher lista o bucket, baixa só os dias que faltam e os que o ONS regravou (o `Last-Modified` do objeto vira o carimbo do nome no bruto) e deixa a versão antiga ao lado. Limitação conhecida: o carimbo tem a resolução de um dia (data em UTC); uma regravação no mesmo dia (UTC) do `Last-Modified` já baixado não cria versão nova (com o mesmo tamanho, a nova não é baixada; com tamanho diferente, o arquivo de mesmo nome é regravado no lugar). A segunda execução sem novidade não baixa nada.
- Os conjuntos do PMO e do NEWAVE têm um arquivo por edição do PMO (mensal), publicados uma vez por mês; o `previsao-carga-global-pmo` é um arquivo único, reescrito a cada atualização.
- Os conjuntos mais antigos trazem valores numéricos gravados como texto na origem (oito casas decimais, zero como `0E-8`) em parte dos anos, e os CSV usam ponto decimal. O lake grava o Parquet **tipado**, igual em todos os anos e com nomes descritivos em português: medidas como `double` (preços do CMO e do CVU como `decimal(18,2)`), datas como `date`, instantes como `timestamp` sem fuso (o ONS opera no horário de Brasília) e códigos como texto. O dicionário de cada coluna (nome no arquivo do ONS, tipo, descrição e unidade) está na tabela Variáveis de cada página e deriva do contrato de colunas do fetcher.

## Como os conjuntos se relacionam

- Os subsistemas (`N`, `NE`, `S`, `SE`) e o total `SIN` ligam carga, balanço, EAR, ENA, CMO e intercâmbios por `sigla_subsistema` (o código vem com espaços à direita em parte dos arquivos do bruto; o lake o grava sem espaços nas pontas, então `'N '` e `'N'` são o mesmo valor).
- Os reservatórios ligam o cadastro (`reservatorio`), os dados hidrológicos, a EAR e a ENA por reservatório pelo nome e pelo código de planejamento (`codigo_reservatorio_planejamento`, texto), que se repete em alguns casos; confira a página de cada conjunto.
- Os conjuntos do PMO e do NEWAVE ligam-se entre si por `codigo_pmo` (a edição). O `newave-matriz-pmo` e o `newave-previsao-unsi-pmo` descrevem as usinas que o NEWAVE recebe (`codigo_ceg`, `nome_usina`, `sigla_subsistema` com `SE/CO`); o `previsao-carga-global-pmo` usa `SECO` e as séries de carga e preços, `SE`.
- Os cinco diários da programação ligam-se pelo dia e pelo patamar (`data_programacao`, `numero_patamar`). O `balanco-dessem-detalhe` e o `balanco-dessem-geral` pelo subsistema (`sigla_subsistema`); a `sigla_subsistema` do `programacao-diaria` e a `sigla_submercado` do `programacao-fluxo-controlado` vêm com espaço à direita no bruto e, no lake, sem espaços nas pontas, de modo que cruzam por igualdade. O balanço é por subsistema e a programação é por usina, e as duas não fecham em soma: confira a página de cada um.
- Usinas aparecem em `geracao-usina-2`, `fator-capacidade-2` e `capacidade-geracao`, ligáveis pelo `codigo_ceg` (código da ANEEL) e pelo identificador do ONS (`codigo_ons_usina`; `codigo_ons_usina_conjunto` no fator de capacidade).

## Quebras que valem para mais de um dataset

| Desde | Mudança | Afeta |
|---|---|---|
| 2021-03 | A carga passa a incluir a previsão de geração das usinas não despachadas | `carga-energia`, `carga-mensal`, `curva-carga` |
| 2022-01 | Geração e fator de capacidade passam de arquivos anuais a mensais | `geracao-usina-2`, `fator-capacidade-2` |
| 2023-04-29 | A carga passa a incluir a micro e minigeração distribuída (MMGD) estimada | `carga-energia`, `carga-mensal`, `curva-carga` |
| 2023 | Os arquivos de intercâmbio passam de CSV a Parquet | `intercambio-nacional`, `intercambio-internacional` |
