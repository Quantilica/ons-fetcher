---
dataset:
  id: programacao-diaria
  fonte: ons
  titulo: "Valores da Programação Diária (ONS)"
  resumo: "Valores da programação diária da operação por usina (hidráulica, térmica, eólica e solar) e por patamar de meia hora: geração programada, disponibilidade líquida e, nas térmicas, as parcelas de ordem de mérito, inflexibilidade, unit commitment, razão elétrica, exportação e restrição por falta de combustível, em MWmed. Um arquivo por dia."
  orgao: Operador Nacional do Sistema Elétrico (ONS)
  pagina_oficial: https://dados.ons.org.br/dataset/programacao_diaria
  licenca: "Creative Commons Atribuição (CC BY), conforme o portal de dados abertos do ONS: https://dados.ons.org.br/dataset/programacao_diaria"
  periodicidade: "diária (um arquivo por dia de programação)"
  cobertura: {inicio: "2024-10", fim: em-curso}
  unidade: "uma usina num patamar de meia hora de um dia de programação"
  granularidade: {espacial: "usina, com subsistema e UF", temporal: "patamar de meia hora (48 por dia)"}
  formato_bruto: "arquivos Parquet (ou CSV com ponto e vírgula) no bucket público S3 do ONS, um por dia"
  lake: {estado: convertido, particoes: [ano, mes], chave: [data_programacao, numero_patamar, codigo_exibicao_usina], colunas: 21}
  unidades_de_medida:
    geracao_programada_mwmed: "MWmed"
    disponibilidade_liquida_mwmed: "MWmed"
    ordem_merito_mwmed: "MWmed"
    inflexibilidade_mwmed: "MWmed"
    unit_commitment_mwmed: "MWmed"
    razao_eletrica_mwmed: "MWmed"
    garantia_energetica_mwmed: "MWmed"
    realocacao_energia_mwmed: "MWmed"
    exportacao_mwmed: "MWmed"
    reposicao_exportacao_mwmed: "MWmed"
    restricao_falta_combustivel_mwmed: "MWmed"
  dados_pessoais: nenhum
  eras: []
  revisado_em: 2026-12-25
  versao_fetcher: 0.7.0
---

# Valores da Programação Diária

## Resumo

Valores da programação diária da operação por usina (hidráulica, térmica, eólica e solar) e por patamar de meia hora: geração programada, disponibilidade líquida e, nas térmicas, as parcelas de ordem de mérito, inflexibilidade, unit commitment, razão elétrica, exportação e restrição por falta de combustível, em MWmed. Um arquivo por dia.

## Ficha técnica

<!-- gerado:ficha -->

| Campo | Valor |
|---|---|
| Dataset | `ons/programacao-diaria` |
| Órgão | Operador Nacional do Sistema Elétrico (ONS) |
| Página oficial | https://dados.ons.org.br/dataset/programacao_diaria |
| Licença | Creative Commons Atribuição (CC BY), conforme o portal de dados abertos do ONS: https://dados.ons.org.br/dataset/programacao_diaria |
| Periodicidade | diária (um arquivo por dia de programação) |
| Cobertura | 2024-10 a em-curso |
| Unidade (uma linha) | uma usina num patamar de meia hora de um dia de programação |
| Granularidade | espacial: usina, com subsistema e UF; temporal: patamar de meia hora (48 por dia) |
| Formato bruto | arquivos Parquet (ou CSV com ponto e vírgula) no bucket público S3 do ONS, um por dia |
| Estado no lake | convertido |
| Partições | `ano`, `mes` |
| Chave | `data_programacao`, `numero_patamar`, `codigo_exibicao_usina` |
| Colunas | 21 |
| Unidades de medida | `geracao_programada_mwmed`: MWmed; `disponibilidade_liquida_mwmed`: MWmed; `ordem_merito_mwmed`: MWmed; `inflexibilidade_mwmed`: MWmed; `unit_commitment_mwmed`: MWmed; `razao_eletrica_mwmed`: MWmed; `garantia_energetica_mwmed`: MWmed; `realocacao_energia_mwmed`: MWmed; `exportacao_mwmed`: MWmed; `reposicao_exportacao_mwmed`: MWmed; `restricao_falta_combustivel_mwmed`: MWmed |
| Dados pessoais | nenhum |
| Eras | nenhuma |
| Revisado em | 2026-12-25 |
| Versão do fetcher | 0.7.0 |

## Origem e coleta

- Fonte: Portal de Dados Abertos do ONS (conjunto `programacao_diaria`, https://dados.ons.org.br/dataset/programacao_diaria). Os arquivos ficam no bucket público S3 do ONS, em `dataset/programacao_diaria/`.
- O ONS publica um arquivo por dia, com o prefixo `PROGRAMACAO_DIARIA` (`PROGRAMACAO_DIARIA_AAAA_MM_DD.parquet`), cada um também em CSV e em XLSX. Listagem do bucket em 2026-12-25: 815 dias, de 2024-10-01 a 2026-12-25; sem arquivo em 2025-03-26 (1 dia).
- A lista de dias vem da listagem do bucket a cada execução: o fetcher não tem primeiro nem último dia no código. A primeira execução baixa o histórico todo (815 arquivos Parquet, 126 MB); as seguintes baixam só os dias que faltam e os que o ONS regravou (o `Last-Modified` do bucket é o critério de frescor, como nos outros conjuntos).
- No bruto, o arquivo fica em `programacao-diaria/programacao-diaria_AAAA-MM-DD@AAAAMMDD.parquet`; o carimbo é a data do `Last-Modified` do objeto no bucket. Um dia que o ONS regrava com outra data de `Last-Modified` vira versão nova ao lado da anterior, e o lake converte a mais recente. Limitação conhecida: o carimbo tem a resolução de um dia (data em UTC), então uma regravação no mesmo dia (UTC) do `Last-Modified` já baixado não cria versão nova. Se o tamanho é o mesmo, a versão nova não é baixada; se o tamanho é diferente, o arquivo de mesmo nome é regravado no lugar. O conjunto é o próprio grupo e a própria pasta (`sync programacao-diaria`); os apelidos `programacao-por-dia` (os cinco diários da programação), `dessem` (os dois balanços) e `programacao-da-operacao` o incluem.
- O dicionário de dados do ONS (PDF e JSON) fica no mesmo diretório e o fetcher não o baixa; as descrições da seção Variáveis vêm do JSON do dicionário, conferidas contra os valores observados.
- Dicionário de dados em PDF: https://ons-aws-prod-opendata.s3.amazonaws.com/dataset/programacao_diaria/DicionarioDados_Valores_Programacao_Diaria.pdf

## Conteúdo

- Unidade de análise: uma usina num patamar de meia hora (1 a 48) de um dia de programação.
- 815 arquivos convertidos, de 2024-10-01 a 2026-12-25, com 156.232.848 linhas (de 157.824 a 211.872 por arquivo, mediana de 192.192). São 5.186 usinas no total (1.138 hidráulicas, 1.052 térmicas, 265 eólicas e 2.731 solares) e de 3.288 a 4.414 por dia: a lista cresce com a entrada de usinas. A fonte não tem arquivo em 2025-03-26.
- O dia do arquivo é o mesmo `data_programacao` de todas as linhas, em todos os 815, e todos os dias têm os 48 patamares. Não há chave repetida (dia, patamar e usina).

## Variáveis

<!-- gerado:legenda-variaveis -->

Cada linha é uma coluna do Parquet do lake, na ordem do arquivo.

- **Coluna no lake**: o nome gravado no arquivo, já padronizado. **Na fonte**: o cabeçalho com que a fonte publica a coluna.
- **Tipo**: o tipo declarado no contrato de colunas. O valor é convertido na carga e gravado já com esse tipo (`texto`, `inteiro`, `decimal`, `número`, `data`, `data e hora`, `hora` ou `lógico`); `decimal` guarda o valor exato, sem arredondamento de ponto flutuante. As datas e horas são lidas no formato da fonte e gravadas no padrão do lake.
- **Nulos**: o campo vazio e os marcadores de ausência que o contrato declara (as sentinelas) viram nulo. O valor que não converte ao tipo também vira nulo e é contado no rodapé do Parquet; se passa do limite do contrato, a carga falha em vez de gravar dado ruim.
- **Unidade / códigos**: a unidade de medida da coluna ou o significado dos códigos; `—` quando o contrato não informa.
- **Período**: o primeiro e o último período, nas partições do lake, em que a coluna aparece; `—` quando o dataset não tem partição de período.

<!-- /gerado:legenda-variaveis -->

Descrições do dicionário de dados do ONS (JSON publicado com o conjunto), adaptadas ao contrato de colunas. Os nomes do lake seguem o glossário do lake e vêm do contrato (`contratos/<dataset>.columns.toml`); a coluna 'Na fonte' mostra o nome da coluna no arquivo do ONS.

| Coluna no lake | Na fonte | Tipo | Descrição | Unidade / códigos | Período |
|---|---|---|---|---|---|
| `data_programacao` | `din_programacaodia` | data | Dia da programação diária a que o registro se refere (no dicionário do ONS, "Data de Referência da Programação Diária"). É o mesmo dia do nome do arquivo em todos os arquivos conferidos. O arquivo de 2025-05-31, que o ONS republicou em 2025-06-04, é o único em outra forma: o dia vem como texto `31/05/2025`, as medidas como número (não como texto) e o patamar como inteiro de 64 bits; o contrato lê as duas formas e o Parquet do lake sai igual. | — | 2024-10 a 2026-12 |
| `numero_patamar` | `num_patamar` | inteiro | Número do patamar da programação, de 1 a 48: cada dia tem 48 patamares de meia hora. Dedução, que o dicionário do ONS não confirma (diz só "Número do Patamar"): o patamar 1 é o intervalo de 00:00 a 00:30, porque a geração fotovoltaica do balanço é zero nos patamares 1 e 48 e tem o pico entre o 23 e o 27, e a demanda tem o mínimo no 9 e o máximo no 40. | — | 2024-10 a 2026-12 |
| `codigo_exibicao_usina` | `cod_exibicaousina` | texto | Código de exibição da usina na programação (`CEUCZ`, `ALBENB`...), como o ONS publica. Com o dia e o patamar, identifica a linha (nenhuma repetição nos arquivos conferidos). | — | 2024-10 a 2026-12 |
| `nome_usina` | `nom_usina` | texto | Nome da usina, como o ONS publica (`EOL ICARAIZINHO`, `AGUA VERMELHA`). | — | 2024-10 a 2026-12 |
| `nome_tipo_geracao` | `tip_geracao` | texto | Tipo de geração da usina: `EÓLICA`, `HIDRÁULICA`, `SOLAR` ou `TÉRMICA` (os quatro valores dos arquivos conferidos). | — | 2024-10 a 2026-12 |
| `nome_modalidade_operacao` | `nom_modalidadeoperacao` | texto | Modalidade de operação da usina na programação (`TIPO I`, `TIPO II-A`, `TIPO II-B`, `TIPO II-C`, `TIPO III`), como o ONS publica. Nulo em 12,5% das linhas térmicas (487 usinas) e numa usina hidráulica; as eólicas e solares sempre a trazem. | — | 2024-10 a 2026-12 |
| `sigla_subsistema` | `id_subsistema` | texto | Sigla do subsistema da usina: `N`, `NE`, `S` e `SE` (Sudeste/Centro-Oeste). A fonte completa a sigla com espaços à direita (`'N '`, `'S '`); o lake grava o texto sem espaços nas pontas (`'N'`, `'S'`), como nos balanços do DESSEM, e a coluna cruza por igualdade com a `sigla_subsistema` deles. | — | 2024-10 a 2026-12 |
| `nome_subsistema` | `nom_subsistema` | texto | Nome do subsistema, como o ONS publica: `SUBSISTEMA NORDESTE`, `SUBSISTEMA NORTE`, `SUBSISTEMA SUDESTE` e `SUBSISTEMA SUL`, que a fonte completa com espaços à direita até 60 posições; o lake os grava sem espaços nas pontas. | — | 2024-10 a 2026-12 |
| `sigla_uf` | `id_estado` | texto | Sigla da unidade da federação onde a usina está (no dicionário do ONS, "Sigla do Estado Onde Está Localizada a Usina"). Nula em 2.229 usinas solares, todas de micro e minigeração distribuída (`MMGD Fotovoltaica Totalizada...`; outras 2.301 usinas `MMGD` trazem a UF) e em 235 usinas térmicas. | — | 2024-10 a 2026-12 |
| `nome_uf` | `nom_estado` | texto | Nome da unidade da federação, como o ONS publica, em maiúsculas e sem acento (`CEARA`), que a fonte completa com espaços à direita até 30 posições; o lake o grava sem espaços nas pontas. Nulo quando `sigla_uf` é nula. | — | 2024-10 a 2026-12 |
| `geracao_programada_mwmed` | `val_geracaoprogramada` | número | Geração programada da usina no patamar, em MWmed (no dicionário do ONS, "Valor de geração programada"). Tem valor negativo só em três usinas hidráulicas (`RINCON S. M.`, `MELO` e `SANTA CECILIA`, até -256 MWmed); a leitura como consumo de bombeamento é dedução, o dicionário não explica o sinal. | MWmed | 2024-10 a 2026-12 |
| `disponibilidade_liquida_mwmed` | `val_disponibilidade` | número | Disponibilidade líquida da usina para apuração no patamar, em MWmed. Vazia em 206.880 linhas térmicas (1% delas), as mesmas em que `ordem_merito_mwmed` e as demais colunas só das térmicas são vazias. | MWmed | 2024-10 a 2026-12 |
| `ordem_merito_mwmed` | `val_ordemmerito` | número | Parcela da geração despachada por ordem de mérito, em MWmed. Preenchida só nas usinas térmicas, menos nas 206.880 linhas em que a disponibilidade também é vazia (as demais usinas vêm vazias). | MWmed | 2024-10 a 2026-12 |
| `inflexibilidade_mwmed` | `val_inflexibilidade` | número | Parcela inflexível da geração, em MWmed. Preenchida só nas usinas térmicas. | MWmed | 2024-10 a 2026-12 |
| `unit_commitment_mwmed` | `val_uc` | número | Valor de unit commitment, em MWmed (no dicionário do ONS, "Valor de Unit Commitment"). Preenchido só nas usinas térmicas. | MWmed | 2024-10 a 2026-12 |
| `razao_eletrica_mwmed` | `val_razaoeletrica` | número | Geração por razão elétrica, em MWmed. Preenchida nas térmicas e em parte das hidráulicas, eólicas e solares (2,9 milhões de linhas fora das térmicas), vazia nas demais. | MWmed | 2024-10 a 2026-12 |
| `garantia_energetica_mwmed` | `val_geracaoenergetica` | número | Valor de garantia energética, em MWmed (no dicionário do ONS; o cabeçalho da fonte é `val_geracaoenergetica`). Preenchida só nas usinas térmicas; é zero em quase todas as linhas (diferente de zero em 2.727 das 156,2 milhões). | MWmed | 2024-10 a 2026-12 |
| `realocacao_energia_mwmed` | `val_gesubgsub` | número | Valor de realocação de energia, em MWmed (no dicionário do ONS, "Valor de Realocação de Energia"; o cabeçalho da fonte é `val_gesubgsub`). Preenchido só nas usinas térmicas. | MWmed | 2024-10 a 2026-12 |
| `exportacao_mwmed` | `val_exportacao` | número | Valor da exportação, em MWmed. Preenchido só nas usinas térmicas. | MWmed | 2024-10 a 2026-12 |
| `reposicao_exportacao_mwmed` | `val_reposicaoexportacao` | número | Valor da energia de reposição de exportação, em MWmed. Preenchido só nas usinas térmicas, e sempre zero em todos os arquivos. | MWmed | 2024-10 a 2026-12 |
| `restricao_falta_combustivel_mwmed` | `val_faltacombustivel` | número | Valor da restrição por falta de combustível, em MWmed. Preenchido só nas usinas térmicas. | MWmed | 2024-10 a 2026-12 |

## No lake

- Dataset `ons/programacao-diaria`, particionado por `ano`, `mes` (o ano e o mês do dia, do nome do arquivo); um Parquet por dia (`ano=AAAA/mes=M/programacao-diaria_AAAA-MM-DD.parquet`), de modo que cada mês tem até 31 arquivos.
- Os nomes e os tipos das colunas vêm do contrato de colunas do fetcher (`contratos/programacao-diaria.columns.toml`), que guarda também o nome de cada coluna no arquivo do ONS (`nome_na_fonte`). O conversor lê o Parquet (ou o CSV, `;`, todo como texto) e grava o Parquet tipado, igual em todos os arquivos: medidas como `double`, o dia como `date`, o patamar como `int32` e códigos como texto. Uma coluna nova no arquivo do ONS faz a conversão falhar, com o nome da coluna, até o contrato a declarar.
- Dataset novo: não há nomes anteriores a mapear.
- A partição vem do nome do arquivo (`PROGRAMACAO_DIARIA_AAAA_MM_DD`) e não é uma coluna do Parquet; coincide com o ano e o mês de `data_programacao` em todos os arquivos convertidos.
- O dia é uma coluna, não uma partição: com um Parquet por dia, a leitura de um dia só abre um arquivo.
- O texto é gravado sem espaços nas pontas (o bruto preserva o original); o texto que fica vazio depois de aparar vira nulo.

## Cuidados de uso

- **É o maior dos conjuntos diários (156 milhões de linhas, 98 MB de Parquet).** Filtre por `ano` e `mes` (e pelo dia, `data_programacao`) antes de ler.
- **`sigla_subsistema` cruza por igualdade com os balanços do DESSEM.** A fonte completa a sigla de uma letra com um espaço à direita (`'N '`, `'S '`; `'NE'` e `'SE'` vêm sem espaço, em todos os 815 arquivos); o lake grava o texto sem espaços nas pontas e o bruto preserva o original. Os valores no lake são `'N'`, `'NE'`, `'S'` e `'SE'`, os mesmos de `balanco-dessem-detalhe` e `balanco-dessem-geral`, e as quatro siglas casam nos dois balanços (`ON p.sigla_subsistema = b.sigla_subsistema`). Por isso o contrato declara `sigla_subsistema` como chave de cruzamento.
- `nome_subsistema` (60 posições) e `nome_uf` (30 posições) também vêm completados com espaços à direita no bruto; o lake os grava sem eles.
- Várias colunas só existem para as térmicas (`ordem_merito_mwmed`, `inflexibilidade_mwmed`, `unit_commitment_mwmed`, `garantia_energetica_mwmed`, `realocacao_energia_mwmed`, `exportacao_mwmed`, `reposicao_exportacao_mwmed` e `restricao_falta_combustivel_mwmed`) e vêm nulas nas demais usinas; `razao_eletrica_mwmed` existe também para parte das outras. Em 206.880 linhas térmicas (1%) elas e a disponibilidade vêm vazias. O lake não preenche o vazio com zero.
- `reposicao_exportacao_mwmed` é zero em todas as linhas; `garantia_energetica_mwmed`, em quase todas (2.727 diferentes de zero em 156 milhões).
- `geracao_programada_mwmed` tem valor negativo só em três usinas hidráulicas (`RINCON S. M.`, `MELO` e `SANTA CECILIA`, até -256 MWmed). Que seja o consumo no bombeamento é dedução, o dicionário não explica o sinal.
- `sigla_uf` e `nome_uf` são nulos em 2.229 usinas solares, todas de micro e minigeração distribuída (`MMGD Fotovoltaica Totalizada...`), e em 235 térmicas. `nome_modalidade_operacao` é nulo em 487 térmicas e numa hidráulica.
- As usinas mudam de nome e entram na lista ao longo do tempo (3.288 por dia no começo, 4.414 no fim): para comparar dias, junte por `codigo_exibicao_usina`.
- O arquivo de 2025-05-31 foi republicado pelo ONS em 2025-06-04 em outra forma (o dia como `31/05/2025`, as medidas como número e o patamar como inteiro de 64 bits); o contrato lê as duas formas e o Parquet do lake sai igual. É o único arquivo assim.
- A unidade é MWmed, como diz o dicionário; o patamar é de meia hora e o patamar 1 começa à meia-noite (dedução; ver o `balanco-dessem-detalhe`).

## Exemplos

Geração programada média do dia 2026-12-24, por tipo de geração (soma das usinas, dividida pelos 48 patamares).

```python
import duckdb

duckdb.sql("""
SELECT nome_tipo_geracao, round(sum(geracao_programada_mwmed) / 48) AS mwmed_medio_do_dia
FROM read_parquet('lake/ons/programacao-diaria/ano=2026/mes=12/*.parquet', hive_partitioning = true, union_by_name = true)
WHERE data_programacao = DATE '2026-12-24'
GROUP BY 1 ORDER BY 2 DESC
""").show()
```

## Referências

- Conjunto no portal de dados abertos do ONS: https://dados.ons.org.br/dataset/programacao_diaria
- Dicionário de dados (PDF): https://ons-aws-prod-opendata.s3.amazonaws.com/dataset/programacao_diaria/DicionarioDados_Valores_Programacao_Diaria.pdf
- Programa de dados abertos da AWS com o catálogo do ONS: https://registry.opendata.aws/ons-opendata-portal/
