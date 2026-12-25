---
dataset:
  id: balanco-dessem-geral
  fonte: ons
  titulo: "DESSEM - Balanço de Energia Geral (ONS)"
  resumo: "Balanço de energia da programação diária do modelo DESSEM, por subsistema e por patamar de meia hora, na versão agregada: a demanda, a geração renovável (sem a hidráulica), a hidráulica, a térmica e o consumo das usinas elevatórias, em MW. Um arquivo por dia."
  orgao: Operador Nacional do Sistema Elétrico (ONS)
  pagina_oficial: https://dados.ons.org.br/dataset/balanco_dessem_geral
  licenca: "Creative Commons Atribuição (CC BY), conforme o portal de dados abertos do ONS: https://dados.ons.org.br/dataset/balanco_dessem_geral"
  periodicidade: "diária (um arquivo por dia de programação)"
  cobertura: {inicio: "2025-05", fim: em-curso}
  unidade: "a demanda e a geração agregada por fonte de um subsistema num patamar de meia hora de um dia de programação"
  granularidade: {espacial: "subsistema (N, NE, S, SE)", temporal: "patamar de meia hora (48 por dia)"}
  formato_bruto: "arquivos Parquet (ou CSV com ponto e vírgula) no bucket público S3 do ONS, um por dia"
  lake: {estado: convertido, particoes: [ano, mes], chave: [data_programacao, numero_patamar, sigla_subsistema], colunas: 8}
  unidades_de_medida:
    demanda_mw: "MW"
    geracao_renovavel_mw: "MW"
    geracao_hidraulica_mw: "MW"
    geracao_termica_mw: "MW"
    consumo_elevatoria_mw: "MW"
  dados_pessoais: nenhum
  eras: []
  revisado_em: 2026-12-25
  versao_fetcher: 0.8.0
---

# DESSEM - Balanço de Energia Geral

## Resumo

Balanço de energia da programação diária do modelo DESSEM, por subsistema e por patamar de meia hora, na versão agregada: a demanda, a geração renovável (sem a hidráulica), a hidráulica, a térmica e o consumo das usinas elevatórias, em MW. Um arquivo por dia.

## Ficha técnica

<!-- gerado:ficha -->

| Campo | Valor |
|---|---|
| Dataset | `ons/balanco-dessem-geral` |
| Órgão | Operador Nacional do Sistema Elétrico (ONS) |
| Página oficial | https://dados.ons.org.br/dataset/balanco_dessem_geral |
| Licença | Creative Commons Atribuição (CC BY), conforme o portal de dados abertos do ONS: https://dados.ons.org.br/dataset/balanco_dessem_geral |
| Periodicidade | diária (um arquivo por dia de programação) |
| Cobertura | 2025-05 a em-curso |
| Unidade (uma linha) | a demanda e a geração agregada por fonte de um subsistema num patamar de meia hora de um dia de programação |
| Granularidade | espacial: subsistema (N, NE, S, SE); temporal: patamar de meia hora (48 por dia) |
| Formato bruto | arquivos Parquet (ou CSV com ponto e vírgula) no bucket público S3 do ONS, um por dia |
| Estado no lake | convertido |
| Partições | `ano`, `mes` |
| Chave | `data_programacao`, `numero_patamar`, `sigla_subsistema` |
| Colunas | 8 |
| Unidades de medida | `demanda_mw`: MW; `geracao_renovavel_mw`: MW; `geracao_hidraulica_mw`: MW; `geracao_termica_mw`: MW; `consumo_elevatoria_mw`: MW |
| Dados pessoais | nenhum |
| Eras | nenhuma |
| Revisado em | 2026-12-25 |
| Versão do fetcher | 0.8.0 |

## Origem e coleta

- Fonte: Portal de Dados Abertos do ONS (conjunto `balanco_dessem_geral`, https://dados.ons.org.br/dataset/balanco_dessem_geral). Os arquivos ficam no bucket público S3 do ONS, em `dataset/balanco_dessem_geral/`.
- O ONS publica um arquivo por dia, com o prefixo `BALANCO_DESSEM_GERAL` (`BALANCO_DESSEM_GERAL_AAAA_MM_DD.parquet`), cada um também em CSV e em XLSX. Listagem do bucket em 2026-12-25: 573 dias, de 2025-05-23 a 2026-12-25; sem arquivo em 2026-01-21, 2026-05-30, 2026-08-09, 2026-09-05, 2026-09-10, 2026-10-06, 2026-12-06, 2026-12-09 e 2026-12-23 (9 dias).
- A lista de dias vem da listagem do bucket a cada execução: o fetcher não tem primeiro nem último dia no código. A primeira execução baixa o histórico todo (573 arquivos Parquet, 9,1 MB); as seguintes baixam só os dias que faltam e os que o ONS regravou (o `Last-Modified` do bucket é o critério de frescor, como nos outros conjuntos).
- No bruto, o arquivo fica em `balanco-dessem-geral/balanco-dessem-geral_AAAA-MM-DD@AAAAMMDD.parquet`; o carimbo é a data do `Last-Modified` do objeto no bucket. Um dia que o ONS regrava com outra data de `Last-Modified` vira versão nova ao lado da anterior, e o lake converte a mais recente. Limitação conhecida: o carimbo tem a resolução de um dia (data em UTC), então uma regravação no mesmo dia (UTC) do `Last-Modified` já baixado não cria versão nova. Se o tamanho é o mesmo, a versão nova não é baixada; se o tamanho é diferente, o arquivo de mesmo nome é regravado no lugar. O conjunto é o próprio grupo e a própria pasta (`sync balanco-dessem-geral`); os apelidos `programacao-por-dia` (os cinco diários da programação), `dessem` (os dois balanços) e `programacao-da-operacao` o incluem.
- O dicionário de dados do ONS (PDF e JSON) fica no mesmo diretório e o fetcher não o baixa; as descrições da seção Variáveis vêm do JSON do dicionário, conferidas contra os valores observados.
- Dicionário de dados em PDF: https://ons-aws-prod-opendata.s3.amazonaws.com/dataset/balanco_dessem_geral/DicionarioDados_Balanco_Dessem_Geral.pdf

## Conteúdo

- Unidade de análise: um subsistema (`N`, `NE`, `S` ou `SE`) num patamar de meia hora (1 a 48) de um dia de programação.
- 573 arquivos convertidos, de 2025-05-23 a 2026-12-25, com 110.016 linhas: 192 em todos os dias (4 subsistemas e 48 patamares). A fonte não tem arquivo em 9 dias (2026-01-21, 2026-05-30, 2026-08-09, 2026-09-05, 2026-09-10, 2026-10-06, 2026-12-06, 2026-12-09 e 2026-12-23); o fetcher não os inventa.
- O dia do arquivo é o mesmo `data_programacao` de todas as linhas, em todos os 573. Não há chave repetida (dia, patamar e subsistema) nem valor nulo.

## Variáveis

<!-- gerado:legenda-variaveis -->

Cada linha é uma coluna do Parquet do lake, na ordem do arquivo.

- **Coluna no lake**: o nome gravado no arquivo, já padronizado. **Na fonte**: o cabeçalho com que a fonte publica a coluna; quando há mais de um, a fonte mudou o nome ao longo do tempo e todos levam à mesma coluna do lake.
- **Tipo**: o tipo declarado no contrato de colunas. O valor é convertido na carga e gravado já com esse tipo (`texto`, `inteiro`, `decimal`, `número`, `data`, `data e hora`, `hora` ou `lógico`); `decimal` guarda o valor exato, sem arredondamento de ponto flutuante. As datas e horas são lidas no formato da fonte e gravadas no padrão do lake.
- **Nulos**: o campo vazio e os marcadores de ausência que o contrato declara (as sentinelas) viram nulo. O valor que não converte ao tipo também vira nulo e é contado no rodapé do Parquet; se passa do limite do contrato, a carga falha em vez de gravar dado ruim.
- **Unidade / códigos**: a unidade de medida da coluna ou o significado dos códigos; `—` quando o contrato não informa.
- **Período**: o primeiro e o último período, nas partições do lake, em que a coluna aparece; `—` quando o dataset não tem partição de período.

<!-- /gerado:legenda-variaveis -->

Descrições do dicionário de dados do ONS (JSON publicado com o conjunto), adaptadas ao contrato de colunas. Os nomes do lake seguem o glossário do lake e vêm do contrato (`contratos/<dataset>.columns.toml`); a coluna 'Na fonte' mostra o nome da coluna no arquivo do ONS.

| Coluna no lake | Na fonte | Tipo | Descrição | Unidade / códigos | Período |
|---|---|---|---|---|---|
| `data_programacao` | `din_programacaodia` | data | Dia da programação diária a que o registro se refere (no dicionário do ONS, "Data de Referência da Programação Diária"). É o mesmo dia do nome do arquivo em todos os arquivos conferidos. | — | 2025-05 a 2026-12 |
| `numero_patamar` | `num_patamar` | inteiro | Número do patamar da programação, de 1 a 48: cada dia tem 48 patamares de meia hora. Dedução, que o dicionário do ONS não confirma (diz só "Número do Patamar"): o patamar 1 é o intervalo de 00:00 a 00:30, porque a geração fotovoltaica é zero nos patamares 1 e 48 e tem o pico entre o 23 e o 27, e a demanda tem o mínimo no 9 e o máximo no 40. | — | 2025-05 a 2026-12 |
| `sigla_subsistema` | `cod_subsistema` | texto | Sigla do subsistema do Sistema Interligado Nacional (SIN): `N` (Norte), `NE` (Nordeste), `S` (Sul) e `SE` (Sudeste/Centro-Oeste). No dicionário do ONS é o "Código do Subsistema", mas os valores são as siglas. | — | 2025-05 a 2026-12 |
| `demanda_mw` | `val_demanda` | número | Demanda do subsistema no patamar, em MW. | MW | 2025-05 a 2026-12 |
| `geracao_renovavel_mw` | `val_geracao_renovavel` | número | Geração de fonte renovável do subsistema no patamar, em MW. Não inclui a hidráulica (que tem coluna própria). Nas linhas conferidas é a soma de PCH, PCT, eólica, fotovoltaica e MMGD de `balanco-dessem-detalhe`, com diferença de até 0,01 MW em 95,9% das 107.789 linhas que os dois conjuntos têm em comum e de mais de 1 MW em 1,7% delas, até 24.655 MW (dedução do conteúdo da coluna: o dicionário do ONS diz só "Valor da Geração de usina Renovável"). | MW | 2025-05 a 2026-12 |
| `geracao_hidraulica_mw` | `val_geracao_hidraulica` / `val_ger_hidraulica` | número | Geração das usinas hidráulicas do subsistema no patamar, em MW. | MW | 2025-05 a 2026-12 |
| `geracao_termica_mw` | `val_geracao_termica` / `val_ger_termica` | número | Geração das usinas térmicas do subsistema no patamar, em MW. | MW | 2025-05 a 2026-12 |
| `consumo_elevatoria_mw` | `val_cons_elevatoria` | número | Consumo das usinas elevatórias (bombeamento) do subsistema no patamar, em MW. | MW | 2025-05 a 2026-12 |

## No lake

- Dataset `ons/balanco-dessem-geral`, particionado por `ano`, `mes` (o ano e o mês do dia, do nome do arquivo); um Parquet por dia (`ano=AAAA/mes=M/balanco-dessem-geral_AAAA-MM-DD.parquet`), de modo que cada mês tem até 31 arquivos.
- Os nomes e os tipos das colunas vêm do contrato de colunas do fetcher (`contratos/balanco-dessem-geral.columns.toml`), que guarda também o nome de cada coluna no arquivo do ONS (`nome_na_fonte`). O conversor lê o Parquet (ou o CSV, `;`, todo como texto) e grava o Parquet tipado, igual em todos os arquivos: medidas como `double`, o dia como `date`, o patamar como `int32` e códigos como texto. Uma coluna nova no arquivo do ONS faz a conversão falhar, com o nome da coluna, até o contrato a declarar.
- Dataset novo: não há nomes anteriores a mapear.
- A partição vem do nome do arquivo (`BALANCO_DESSEM_GERAL_AAAA_MM_DD`) e não é uma coluna do Parquet; coincide com o ano e o mês de `data_programacao` em todos os arquivos convertidos.
- O dia é uma coluna, não uma partição: com um Parquet por dia, a leitura de um dia só abre um arquivo.
- O texto é gravado sem espaços nas pontas (o bruto preserva o original); o texto que fica vazio depois de aparar vira nulo.

## Cuidados de uso

- `geracao_renovavel_mw` não inclui a hidráulica. Nas linhas que o `balanco-dessem-detalhe` também tem, ela é a soma de PCH, PCT, eólica, fotovoltaica e MMGD do detalhe com diferença de até 0,01 MW em 95,9% das 107.789 linhas em comum e de mais de 1 MW em 1,7% delas (até 24.655 MW); o dicionário diz só "Valor da Geração de usina Renovável", e o conteúdo é dedução.
- Os dois balanços não fecham em tudo: a demanda é igual nas 107.789 linhas em comum, mas a geração hidráulica difere em 139 (até 358 MW), a térmica em 31 e o consumo das elevatórias em 2. Quem tem a razão não consta na fonte.
- O `balanco-dessem-geral` tem os 48 patamares em todos os dias; o detalhe falta patamares em 34 dias.
- O patamar é de meia hora e o patamar 1 começa à meia-noite: é dedução (o dicionário diz só "Número do Patamar"); ver a página do `balanco-dessem-detalhe`.
- A unidade é MW, como diz o dicionário; que seja a potência média da meia hora é dedução.
- `consumo_elevatoria_mw` tem duas casas decimais nos arquivos deste conjunto e três no detalhe; o lake grava `double` nos dois.
- `sigla_subsistema` é `'N'`, `'NE'`, `'S'` ou `'SE'`. Na `programacao-diaria` (`sigla_subsistema`) e na `programacao-fluxo-controlado` (`sigla_submercado`) a fonte completa a sigla com espaços à direita (`'N '`, `'S  '`) e o lake a grava sem eles, de modo que as siglas cruzam por igualdade.

## Exemplos

Geração renovável (sem a hidráulica) sobre a demanda, por mês.

```python
import duckdb

duckdb.sql("""
SELECT ano, mes, round(sum(geracao_renovavel_mw) / sum(demanda_mw), 3) AS renovavel_sobre_demanda
FROM read_parquet('lake/ons/balanco-dessem-geral/**/*.parquet', hive_partitioning = true, union_by_name = true)
GROUP BY 1, 2 ORDER BY 1, 2
""").show()
```

## Referências

- Conjunto no portal de dados abertos do ONS: https://dados.ons.org.br/dataset/balanco_dessem_geral
- Dicionário de dados (PDF): https://ons-aws-prod-opendata.s3.amazonaws.com/dataset/balanco_dessem_geral/DicionarioDados_Balanco_Dessem_Geral.pdf
- Programa de dados abertos da AWS com o catálogo do ONS: https://registry.opendata.aws/ons-opendata-portal/
