# Changelog

Todas as alterações notáveis neste projeto serão documentadas neste arquivo.

O formato é baseado em [Keep a Changelog](https://keepachangelog.com/pt-BR/1.1.0/),
e este projeto adere ao [Versionamento Semântico](https://semver.org/lang/pt-BR/).

## [0.9.0] - 2027-01-01

### Alterado

- **`sync --dry-run` e `pipeline --dry-run` passam a sair com erro quando um conjunto do catálogo não é mais encontrado na listagem da fonte.** O resumo (e o `--summary-json`) conta e lista as falhas, com `status` `failed`. Antes, esse caso terminava com código 0; com a listagem fora do ar, o comando já saía com erro. O `sync`, o `check` e o `list` mantêm os códigos de saída, os itens baixados e os pedidos à fonte.
- Cada falha de descoberta passa a gerar também uma linha de erro no log, escrita pela `quantilica-cli`.
- A coleta de falhas de descoberta passa a usar o gancho do host; o plugin exige `quantilica-cli>=0.39.0` (com uma versão anterior à 0.38.1, que não tem o gancho, o host avisa da falha ao carregar o plugin e o comando deste coletor não aparece).

## [0.8.1] - 2027-01-01

### Removido

- Auxiliares de catálogo sem chamador no módulo interno `_catalog_base` (`static_dataset`, `annual_datasets` e `monthly_datasets`). O catálogo não muda.

### Corrigido

- No Windows, a CLI autônoma volta a expandir `~`, variáveis de ambiente e curingas nos argumentos. O piso sobe para `quantilica-core>=0.45.0`.

## [0.8.0] - 2026-12-25

### Alterado

- **BREAKING (conteúdo do lake): o texto é gravado sem espaços nas pontas em todos os 33 conjuntos.** Cada coluna de texto dos contratos declara `limpeza = "aparar"`, que tira espaços, tabulações, quebras de linha e o espaço sem quebra das duas pontas; o espaço de dentro do texto fica. O bruto não muda e preserva o original. Quem filtrava, agrupava ou juntava por um valor com espaço (`'N '`, `'SE '`, `'N  '`, `NORDESTE       `, `'RFMNR       '`) deixa de casar: o valor agora é `'N'`, `'SE'`, `'NORDESTE'`, `'RFMNR'`. O texto que fica vazio depois de aparar (só espaços) vira nulo, como o texto vazio já virava. O `contract_version` dos 33 contratos passa de 2 para 3 e o `sha256` do contrato muda, de modo que o próximo `convert` reconverte todos os arquivos já gravados, sem `--force`; uma segunda conversão não refaz nada. Conferido com o bruto de todos os 33 conjuntos, convertido com e sem a limpeza: mesmo número de linhas e mesmo esquema, colunas que não são texto idênticas, cada valor novo igual ao antigo aparado e nenhuma chave nova repetida (as repetições que três conjuntos antigos já tinham seguem as mesmas). Houve fusões em três colunas (dez valores aparados, cada um vindo de dois que só diferiam por espaço): `sigla_subsistema` de `balanco-energia-subsistema` (`'N  '` e `'N'`, `'NE '` e `'NE'`, `'S  '` e `'S'`, `'SE '` e `'SE'`) e `nome_subsistema_origem` e `nome_subsistema_destino` de `intercambio-nacional` (`' NORDESTE'` e `'NORDESTE'`, e assim por diante); fora esses, nenhum conjunto tem valores que só diferiam por espaço. Piso do `quantilica-analytics` inalterado (`>=0.25.0`; a limpeza `aparar` existe desde a 0.22.0).
- `programacao-diaria`: `sigla_subsistema` volta a ser chave de cruzamento (retirada na 0.7.0 por causa dos espaços): `'N '` e `'S '` da fonte saem `'N'` e `'S'` no lake, e as quatro siglas casam por igualdade com `balanco-dessem-detalhe` e `balanco-dessem-geral`. `programacao-fluxo-controlado.sigla_submercado` passa a `'SE'`, `'S'`, `'N'` e `'RR'` (`RR` só existe neste conjunto) e segue sem ser chave.
- As páginas de `docs/datasets/`, o README e as descrições dos contratos dizem que o lake grava o texto sem espaços nas pontas e que o bruto preserva o original; saem os avisos de aplicar `trim` dos dois lados.

### Adicionado

- Teste que reprova coluna de texto sem `limpeza = "aparar"` em qualquer contrato (a lista de exceções, hoje vazia, está no teste), e testes da limpeza (espaços e tabulação nas duas pontas, texto só de espaços, coluna que não é texto, fusão de valores que só diferiam por espaço, reconversão única de um lake gravado sem a limpeza).

## [0.7.0] - 2026-12-25

### Adicionado

- **Coleta incremental dos cinco conjuntos diários da programação**, antes só declarados no catálogo: `balanco-dessem-detalhe`, `balanco-dessem-geral`, `programacao-diaria`, `programacao-fluxo-controlado` e `programacao-x-previsao` (33 conjuntos R1 no total). Um arquivo por dia no bucket do ONS, de 2024-10-01 ou 2025-05-23 em diante (3.590 arquivos Parquet, cerca de 270 MB). Cada um é o próprio `group`, a própria pasta do bruto e o próprio dataset do lake, com ids na gramática do identificador (no lugar dos slugs com sublinhado do catálogo anterior; o CKAN segue com `balanco_dessem_geral` etc. em `ckan_slug`). O grupo `programacao` fica só com os dois conjuntos listados e os apelidos `programacao-por-dia` (os cinco) e `dessem` (os dois balanços) selecionam grupos de uma vez; `programacao-da-operacao` passa a incluí-los.
- Catálogo sem data fixa: a granularidade `daily` lista o bucket a cada execução e monta uma entrada por dia (`PREFIXO_AAAA_MM_DD`, o melhor formato de cada dia), sem primeiro nem último dia no código. Data impossível no nome do objeto (`2026_02_30`) não vira dia e sai no aviso de objetos que não casam; nome que deixa o conjunto sem nenhum dia é falha de descoberta, como nos outros conjuntos. `DatasetEntry` ganha `day`, e o bruto sai como `<id>_AAAA-MM-DD@AAAAMMDD.parquet` (carimbo = data do `Last-Modified`, a mesma checagem de frescor dos outros conjuntos): a segunda execução sem novidade não baixa nada, um dia novo baixa só ele e um dia que o ONS regrava com outra data de `Last-Modified` vira versão nova ao lado da antiga. Limitação conhecida: o carimbo tem a resolução de um dia (data em UTC), e uma regravação no mesmo dia (UTC) do `Last-Modified` já baixado não cria versão nova (com o mesmo tamanho, a nova não é baixada; com tamanho diferente, o arquivo de mesmo nome é regravado no lugar).
- Contrato de colunas tipado e conversão para o lake dos cinco (12, 8, 21, 7 e 6 colunas), partição `ano`/`mes` e um Parquet por dia, com página em `docs/datasets/` e esquema de referência. Prova com o histórico inteiro: 3.590 arquivos, 156,2 milhões de linhas em `programacao-diaria` e 21,5 milhões em `programacao-x-previsao`, nenhum valor que falhe na conversão, chave (dia, patamar e entidade) sem repetição em todos. O contrato lê os dois cabeçalhos do detalhe do balanço (o dicionário do ONS escreve `val_geracao_hidraulica` e o arquivo, `val_ger_hidraulica`) e o arquivo de 2025-05-31, republicado pelo ONS com o dia em `dd/mm/aaaa`, as medidas como número e o patamar como inteiro de 64 bits. O que é dedução (patamar de meia hora a partir da meia-noite, unidade média da meia hora, o sentido do sinal da carga dos elementos de fluxo controlado, a sigla PCT) está dito no contrato e na página.
- **Cinco conjuntos do PMO e do NEWAVE** (os pacotes novos que o `discover` achou em 2026-12-25), todos R1 (baixam e vão ao lake) e com ids já na gramática do identificador de dataset (cada conjunto é o próprio `group`, a própria pasta do bruto e o próprio dataset do lake): `newave-matriz-pmo` (11 colunas; 103.330 linhas em 13 edições do PMO), `newave-previsao-unsi-pmo` (9 colunas; 8,7 milhões de linhas), `newave-resultados-pmo` (resultado completo, 11 colunas; 505,9 milhões de linhas), `newave-resultados-media-pmo` (cenário médio, 10 colunas; 7,7 milhões de linhas) e `previsao-carga-global-pmo` (7 colunas, arquivo único). O pacote `newave-resultados-pmo` do CKAN publica duas séries de arquivos e vira dois conjuntos (os objetos da série irmã não são mais "sobra" na listagem do bucket). Um arquivo por edição do PMO (`AAAA_MM`), partição `ano`/`mes`. Contrato de colunas tipado, página em `docs/datasets/` com variáveis e esquema, e testes com recortes do dado real. Os apelidos `pmo` (os seis conjuntos) e `newave` (os quatro do NEWAVE) selecionam grupos de uma vez.
- Conjunto só listado `estudos-gt-novomodelo-ct-pmo-pld` (pacote `dados-dos-estudos-do-gt-novomodelo-ct-pmo-pld`): dois ZIPs com os decks e as saídas dos estudos do GT Novo Modelo do CT PMO/PLD, 36,5 GB no total e não tabulares. Catalogado, sem download e sem página de dados (`expected_empty_groups` ganha o grupo); o ZIP `PMOjan26.zip` não tem diretório central visível na fonte.
- `newave-resultados-pmo`: o infinito que o ONS publica nas faixas `_inf` e `_sup` dos patamares (35% das linhas, "sem limite") vira nulo em `valor_variavel` e a coluna `sem_limite` (lógica, acrescentada pelo conversor) o marca; o contrato tipado não guarda infinito.
- `lake`: Parquet com mais de 5 milhões de linhas é lido em fluxo (`scan_parquet` e `sink_parquet`), sem carregar o arquivo na memória (um arquivo do resultado completo do NEWAVE tem 35 a 43 milhões de linhas; medido na conversão dos 13 arquivos: 6 minutos e 1,5 GB de memória). Os conjuntos já existentes, de até alguns milhões de linhas, continuam lidos de uma vez, com a mesma saída.
- `discover`: achado de **conjunto diário parado**. Se o dia mais recente que o CKAN lista para um conjunto diário é mais antigo que hoje menos `DIAS_SEM_PUBLICAR_ALERTA` (7) dias, o relatório traz o conjunto em `stalled_daily` (campo novo do JSON), o comando imprime `DIÁRIO PARADO` e `--fail-on-change` sai com 1; o relógio é o parâmetro `today` de `discover()`. Um dia novo no CKAN continua não sendo alerta. Conjunto diário sem nenhum dia listado (nenhum nome com `AAAA_MM_DD`) é falha de leitura: `RuntimeError`, e o comando sai com 2 e a causa, nunca como "sem novidades".

### Corrigido

- Conversão dos conjuntos diários: um arquivo cujo dia no nome (`..._2026_04_03`) difere dos dias das linhas (`data_programacao`) passa a falhar, sem gravar, com a mensagem trazendo o arquivo, o dia do nome e os dias encontrados. Antes ele convertia, ia para a partição do dia do nome e repetia a chave do arquivo do dia certo. Dia ilegível na coluna e arquivo com mais de um dia também falham.
- `programacao-diaria`: `sigla_subsistema` deixa de ser declarada chave de cruzamento no contrato. A fonte publica `'N '` e `'S '` (com espaço à direita) e os balanços do DESSEM `'N'` e `'S'`, e o pacote espelha a fonte sem aparar; uma junção por igualdade perde essas linhas sem erro. As páginas de `programacao-diaria` e `programacao-fluxo-controlado` (`sigla_submercado`, `'SE '`, `'N  '`) trazem os valores observados e dizem para aplicar `trim` dos dois lados.
- `discover`: dois conjuntos do catálogo que partilham o mesmo pacote do CKAN (`newave-resultados-pmo` e `newave-resultados-media-pmo`) apareciam duas vezes em `removed_packages`; passam a aparecer uma só.
- Páginas de dados dos conjuntos anteriores: o texto dizia que o carimbo do nome no bruto é a data da coleta. É a data (UTC) do `Last-Modified` do objeto na fonte, como a coleta sempre fez.
- `discover`: resposta vazia do CKAN deixa de ser lida como "todos os conjuntos do catálogo foram removidos" e vira erro (`RuntimeError`), e qualquer falha de leitura do CKAN sai com código 2 e a causa na saída, em vez de um traceback com código 1. Para quem agenda o `discover`, 2 é "não consegui ler", nunca "sem novidades".
- `catalog_snapshot`: o instantâneo de períodos do CKAN (usado pelo `discover`) passa de 2026-11-03 (com ele, 18 conjuntos periódicos saíam como "períodos novos" a cada execução) para 2026-12-23 e, depois, para 2026-12-25, e ganha os cinco pacotes novos (93 chaves). Um teste confere, com o nome do último arquivo de cada conjunto periódico, que nenhum sai como novo. Os cinco conjuntos diários (`balanco_dessem_*` e `programacao_*`) não têm período no instantâneo e saem da comparação (ver Alterado). A fixture dos últimos arquivos por conjunto passa a ser a de 2026-12-25 e inclui os três conjuntos mensais do NEWAVE.

### Alterado

- **BREAKING (identificadores do catálogo): os cinco conjuntos diários da programação trocam o sublinhado pelo hífen no identificador.** `balanco_dessem_detalhe` → `balanco-dessem-detalhe`, `balanco_dessem_geral` → `balanco-dessem-geral`, `programacao_diaria` → `programacao-diaria`, `programacao_fluxo_controlado` → `programacao-fluxo-controlado` e `programacao_x_previsao` → `programacao-x-previsao`. Vale para as chaves de `CATALOG`, para o argumento dos comandos (`quantilica ons sync programacao-diaria`), para o `group` (cada conjunto passa a ser o próprio grupo, e o grupo `programacao` fica só com os dois conjuntos listados), para a pasta e o prefixo do bruto e para o `dataset_id` do lake. Quem usa o slug antigo, em código ou em linha de comando, precisa trocá-lo; o slug do CKAN (`ckan_slug`) não muda. Os cinco só estavam listados no catálogo anterior (sem download), então não há bruto nem lake com o nome antigo para renomear.
- `discover`: os conjuntos de granularidade diária ficam de fora da comparação de períodos (`PERIODIC_GRANULARITIES`) e o instantâneo deles passa a `(0, "", "")`. Um instantâneo de dias envelhece em 24 horas e alertava todo dia; os dias vêm da listagem do bucket a cada execução, e um dia a mais no CKAN não é novidade em relação ao catálogo. Os conjuntos anuais, mensais e mistos seguem comparados.
- **A casca do fetcher passa a vir do `quantilica-core`.** `cli.py` usa `load_host_app`/`standalone_main`, o `convert` do plugin vem de `lazy_lake_convert`, `contrato()` e a mensagem de erro em uma linha usam `load_packaged_contract` e `one_line` do `quantilica-analytics`, e os quatro testes de molde (identidade, CLI autônoma, `convert` sem o extra e documentação) viram uma classe de `quantilica.core.testing`. Nenhum comportamento muda; a CLI autônoma deixa de alterar `sys.argv`. Os pisos sobem para `quantilica-core>=0.40.0` (dependência base e grupo `dev`) e `quantilica-analytics>=0.25.0` (extra `analysis`), as primeiras versões publicadas com o kit.

## [0.6.0] - 2026-12-22

### Adicionado

- **Contrato de colunas por dataset** (`src/ons_fetcher/contratos/<dataset_id>.columns.toml`, empacotado com o fetcher e lido por `ons_fetcher.lake.contrato()`): nomes descritivos em português, nome na fonte, tipo, formato, sentinelas, descrição e unidade de cada coluna dos 23 datasets. A tabela Variáveis e os esquemas de referência das páginas em `docs/datasets/` passam a derivar dele.

### Alterado

- `storage`: o token de partição trimestral deixa de usar zero à esquerda (`AAAA-T1` em vez de `AAAA-T01`), alinhando `DataRepository.path_for_entry` à convenção de nomes do projeto (nenhum arquivo coletado usava partição trimestral).

- **BREAKING (para quem lê o lake): o Parquet passa a ser tipado e os nomes das colunas mudam** (`contract_version` 2, `quantilica.schema_version` 2). Os nomes seguem o glossário do lake, todos em português: `din_instante` → `data_hora_referencia` (ou `data_medicao`, `data_referencia_semana_operativa`, `data_fim_mes` e `data_hora_inicio_periodo`, conforme o dataset), `id_subsistema` → `sigla_subsistema`, `nom_subsistema` → `nome_subsistema`, `id_estado` → `sigla_uf`, `ceg` → `codigo_ceg`, `val_cargaenergiamwmed` → `carga_energia_mwmed`, `val_cmo` → `valor_custo_marginal_operacao`, `ear_data` e `ena_data` → `data_medicao`, `val_vazaoafluente` → `vazao_afluente_m3s`. As medidas levam a unidade no nome (`_mwmed`, `_mwmes`, `_m3s`, `_hm3`, `_m`, `_mw`). Os preços do CMO e do CVU viram `decimal(18,2)`; as demais medidas, `double`; datas viram `date` (`ear_data`, `ena_data` e `dat_*`, que eram texto); `din_instante`, que era `timestamp[ns]`, `timestamp[us]` ou texto, passa a `timestamp[us]` (ou a `date`, nos datasets de data sem hora); os códigos (`cod_*`, `id_conjuntousina`, `cod_usinaplanejamento`), que eram `int32` ou `int64`, viram texto. Um lake gerado por versões anteriores precisa ser reconstruído (`convert --force` não basta: misturaria colunas antigas e novas). Cada página em `docs/datasets/` lista os nomes anteriores.
- Uma coluna do arquivo do ONS que o contrato não declara faz a conversão do arquivo falhar, com o nome da coluna na mensagem; antes ela era gravada como veio.
- O CSV é lido todo como texto (sem inferência de tipos) e o conversor deixa de normalizar nomes de coluna e de acrescentar a coluna de partição ao quadro: o contrato casa o cabeçalho sem diferenciar caixa nem acento, e `ano` e `mes` vêm só do caminho.
- A mensagem de erro de conversão de um arquivo passa a ter o texto completo do erro do motor, em uma linha, para que a coluna que falhou apareça.
- O extra `analysis` passa a depender de um `quantilica-analytics` (e de um `quantilica-core`) com contrato de colunas tipado (`DataContract.from_toml`, `SCHEMA_VERSION`); os pisos são `quantilica-core>=0.40.0` e `quantilica-analytics>=0.25.0`.

### Removido

- `ons_fetcher.tipos` (`COLUNAS_NUMERICAS`) e `ons_fetcher.lake.converter_numericas`: o contrato declara o tipo e o separador decimal de cada coluna. O colapso de `0E-8` em zero e o texto vazio como nulo continuam, agora pelo motor.

## [0.5.1] - 2026-11-28

### Corrigido

- `client`/`constants`: o `discover` falhava sempre com `HTTP 404 ... /api/3/api/3/action/package_search`. `CKAN_BASE_URL` trazia `/api/3` e o `CkanClient` do core acrescenta `/api/3/action/<ação>`, de modo que o caminho saía duplicado (desde a primeira versão; só o `discover` usa o CKAN, o `check`, o `sync` e o catálogo leem a listagem do bucket). `CKAN_BASE_URL` agora é a raiz do site (`https://dados.ons.org.br`). Os testes antigos simulavam `iter_packages` e `package_show` do cliente do core e por isso nunca viam o endereço; os novos passam por transporte simulado e conferem a URL final e a paginação do `package_search`, e o `discover` sem pacotes é exercitado de ponta a ponta.

## [0.5.0] - 2026-11-28

### Adicionado

- `plugin`: declara `expected_empty_groups` com `programacao` e `indicadores`, grupos só de catálogo (sem conjunto R1 para baixar). Com o `quantilica-cli` 0.30.0, que trata catálogo vazio como erro, eles não geram aviso nem erro. Os grupos que baixam seguem falhando se esvaziarem. Exige `quantilica-cli>=0.30.1` no host.
- `catalog`: `group_failures(grupo)` devolve as falhas de descoberta da última listagem do grupo (`<conjunto>: <causa>`).

### Corrigido

- `catalog`/`plugin`: renomeação no bucket deixa de passar em silêncio. O catálogo casa por expressão regular os nomes dos objetos de cada prefixo, e um conjunto cujos objetos deixavam de casar virava lista vazia sem aviso. Agora (1) os objetos do prefixo que não casam o padrão vão a WARNING, por conjunto, com a contagem e até cinco exemplos (o dicionário e os metadados continuam ignorados por desenho); (2) o conjunto estático sem nenhum objeto com o prefixo, que já usava o maior objeto, avisa em WARNING qual usou; (3) o conjunto que fica com zero arquivos enquanto o prefixo tem objetos é falha de descoberta: log em ERROR com os exemplos e, no `sync`, um erro `descoberta:<grupo>` no resultado e no `--summary-json` (sai 3 se algo baixou e 1 se nada baixou). Os demais conjuntos do grupo continuam sendo coletados. A falha não vai para o cache de grupo: a próxima listagem tenta de novo. No modo de plano, o `check` não aborta: cada conjunto cuja descoberta falhou (padrão que não casa mais, ou listagem do bucket que falhou) vira um item `skip-unavailable` com motivo `listing-error` (a causa em `entry["error"]` e `entry["error_class"]`), o `check` sai 0 e grava o plano dos demais; o `sync --from-plan` (`quantilica-cli` 0.30.1) conta cada item como erro do sync e sai 3 ou 1. Fora do `check`, a listagem do bucket que falha continua levantando `CatalogListingError`. Só os objetos de dados contam para dizer que o prefixo "tem objetos": uma pasta só com dicionário e metadados não é falha (fica em WARNING), e prefixo sem nenhum objeto também.
- `lake`: o bruto que não casa com nenhum conjunto deixa de ser pulado em silêncio. Um WARNING traz a contagem e até cinco exemplos (caminho relativo à pasta de entrada). O resultado da conversão não muda para esses arquivos.
- `lake`: pasta de entrada inexistente passa a ser erro do `ConvertResult` (antes devolvia resultado vazio sem erros).
- `client`: `OnsClient.download_resource` chamava `download_with_manifest` com `manifest_path=` e sem `source_id`, `dataset_id` e `producer` (`TypeError` em qualquer chamada real; o teste mockava o método do core). Agora recebe `dataset_id` (obrigatório), `source_id="ons"`, `producer="ons-fetcher"`, `force` e `expected_format` (por padrão, o da extensão do destino, de modo que página de erro com HTTP 200 não vira arquivo) e devolve o `Path` baixado, como o core, em vez de um manifesto. Testada com o `download_with_manifest` real sobre transporte simulado. Nada no monorepo a chamava.
- `client`: o cliente da descoberta (CKAN e listagem do bucket) deixa de ser um `HttpClient` próprio e passa a ser o cliente padrão do host, que respeita `QUANTILICA_HTTP_*`, `QUANTILICA_SSL_VERIFY` e o bundle de CA. Sem o host instalado, cai num cliente do core com a verificação TLS lida do ambiente.

### Alterado

- Dependência de desenvolvimento: `quantilica-cli>=0.30.1`.

## [0.4.1] - 2026-11-19

### Alterado

- CI e infraestrutura alinhados ao template (fetcher-template v0.2.1).

### Corrigido

- `lake`: o build sem mudança não lê mais o bruto. Antes de ler o Parquet ou o CSV, confere no rodapé do Parquet do lake se o arquivo já está em dia e, estando, só conta `skipped`. Mesma contagem de `converted`/`skipped`/`errors`; `force` e bruto novo seguem convertendo.  Exige `quantilica-analytics>=0.14.0` (o sha256 do bruto sai do sidecar, sem lê-lo). Os testes usam sidecar e espiam as leituras do bruto.

## [0.4.0] - 2026-11-16
### Adicionado
- Testes: identidade do registro conferida.
- Documentação dos dados em `docs/`, conforme a norma de documentação dos dados: página da fonte, página e esquema de referência para cada um dos 23 datasets, com o dicionário de todas as variáveis. Um teste a verifica.

### Corrigido
- Conversor do lake: as colunas numéricas saem `double` em todos os anos. O CSV do ONS usa ponto decimal e era lido com vírgula decimal, então `intercambio-nacional` e `intercambio-internacional` (2000 a 2022), `val_intercambiomwmed` em 2026 e os demais CSV ficavam como texto. O separador decimal agora é detectado por coluna (vírgula ou ponto; os dois juntos na mesma coluna são erro) e as colunas numéricas de cada dataset (`ons_fetcher.tipos`) passam a sair `double` mesmo quando o ONS as publica como texto (Parquet com oito casas decimais e zero como `0E-8`). Texto vazio vira nulo; valor não numérico falha a conversão do arquivo em vez de virar nulo. O número de linhas não muda. **Os tipos das colunas mudam: o lake precisa ser reconvertido** (`balanco-energia-subsistema`, `carga-energia`, `carga-mensal`, `cmo-semanal`, `cmo-semi-horario`, `curva-carga`, `ear-diario-por-ree`, `ena-diario-por-ree`, `fator-capacidade-2`, `geracao-usina-2`, `intercambio-internacional`, `intercambio-nacional` e `reservatorio`).
- CI: o pyproject declara o PyPI antes do índice Quantilica (`[[tool.uv.index]]`), e o workflow perde `--index` e `--index-strategy`. Com a estratégia padrão `first-index`, o `uv sync` só consulta o índice para o que não está no PyPI (`quantilica-analytics`) e deixa de receber o 503 intermitente que o GitHub Pages devolve a caminhos inexistentes.

## [0.3.0] - 2026-11-14

### Adicionado
- O fetcher declara os fatos da fonte (`FetcherInfo`: id canônico, apelidos, órgão, licença, página e cadência) para o registro de fetchers da Quantilica.

### Alterado
- Requer `quantilica-core>=0.19.0` (e `quantilica-cli>=0.17.0` como host).
- `FetcherInfo.licenca` passa a declarar a licença da fonte: CC BY (evidência: https://dados.ons.org.br/dataset/carga-energia).

## [0.2.1] - 2026-11-06

### Corrigido
- Falha ao listar o diretório de um conjunto no bucket do ONS deixa de sumir do catálogo em silêncio: é registrada em `warning` com o conjunto e o erro, o resultado parcial não é guardado em cache e `list`/`sync` terminam com erro (`CatalogListingError`).

### Alterado
- A saída do CLI passa a usar o console Rich em vez de `typer.echo`.

## [0.2.0] - 2026-11-04

### Adicionado
- Catálogo completo por domínio (`catalog_<dominio>.py`, 8 grupos): os 88 pacotes do CKAN do ONS (2026-11-03) estão catalogados (87 conjuntos + 1 link externo excluído), com `s3_dir`, prefixo, granularidade e `tier` (`r1` baixa hoje; `listed` = listado, download em release futura). R1 segue com 23 conjuntos; `programacao` (7) e `indicadores` (23) ficam como listados.
- `MACRO_ALIASES` (`avaliacao-da-operacao`, `programacao-da-operacao`, `integracao-de-instalacoes`, `energia`); `GROUP_ALIASES` agora mapeia para listas.
- `quantilica ons catalogo [grupo] [--tier]`: catálogo estático completo, sem rede.
- `quantilica ons discover [--json] [--fail-on-change]` e `ons_fetcher.discover.discover()`: detecta pacotes novos/removidos, diretórios S3 movidos e períodos posteriores ao snapshot (`catalog_snapshot.py`).
- `geracao-usina-2` e `fator-capacidade-2` com granularidade `mixed`: o catálogo cobre as duas faixas (anual `GERACAO_USINA-2_AAAA` / `FATOR_CAPACIDADE_AAAA`, esta com prefixo próprio, até 2021; mensal `..._AAAA_MM` desde 2022). No lake, partição `ano/mes` com `mes=0` para os arquivos anuais (sem colisão com o mensal) e coluna `periodicidade` (`anual`/`mensal`). Reconverter (`--force`) esses dois conjuntos se já houver parquet legado só da faixa mensal.
- `list`/`sync` continuam restritos aos conjuntos R1 (ids inalterados).

### Corrigido
- Lake: reconversão idempotente conta `skipped` (antes contava tudo como convertido).
- Política de frescor volta a F1 (`HEAD_OR_MANIFEST`): `REMOTE_ONLY` (F3, para fontes sem validadores) causava re-download diário de fontes com Last-Modified/ETag, porque descartava o Last-Modified e o nome do arquivo caía em `@hoje`.
- O catálogo passa a listar o bucket S3 público: diretórios e nomes mudaram
  (`curva-carga-ho`, `EAR_DIARIO_BACIAS`, `GERACAO_USINA-2`,
  `RELACIONAMENTO_USINA_CONJUNTO`), causando 404 em massa.
- Um formato por arquivo (parquet > csv > zip > xlsx), sem duplicar anos.
- Sem o extra `analysis`, o comando `convert` termina com código 1 e a instrução de instalação (`quantilica install ons --extra analysis`), sem traceback.

## [0.1.0] - 2026-11-01

### Adicionado
- Versão inicial do pacote `ons-fetcher` (`quantilica ons`).
- Suporte a `list`, `check`, `sync` e verificação de frescor via SDK `FetcherApp`.

- Conversor Universal Hive Parquet Lake com `DatasetSpec` em `lake.py`.

