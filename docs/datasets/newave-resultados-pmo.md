---
dataset:
  id: newave-resultados-pmo
  fonte: ons
  titulo: "NEWAVE - Resultados da Simulação Final do PMO (completo) (ONS)"
  resumo: "Resultados consolidados da simulação final (NWLISTOP) do modelo NEWAVE usada no Programa Mensal da Operação (PMO), por período, cenário, variável, patamar e nível de agregação (usina, REE, subsistema e intercâmbio). Esta é a versão completa, com todos os cenários estatísticos e as faixas de cada patamar."
  orgao: Operador Nacional do Sistema Elétrico (ONS)
  pagina_oficial: https://dados.ons.org.br/dataset/newave-resultados-pmo
  licenca: "Creative Commons Atribuição (CC BY), conforme o portal de dados abertos do ONS: https://dados.ons.org.br/dataset/newave-resultados-pmo"
  periodicidade: "mensal (uma edição do PMO por mês)"
  cobertura: {inicio: "2025-12", fim: em-curso}
  unidade: "o valor de uma variável do NEWAVE para um elemento (usina, REE, subsistema ou par de subsistemas), num período, cenário e patamar, numa edição do PMO"
  granularidade: {espacial: "usina, REE, subsistema ou par de subsistemas", temporal: "mensal (um mês de início do período por linha)"}
  formato_bruto: "arquivos Parquet (só esse formato) no bucket público S3 do ONS, um por edição do PMO"
  lake: {estado: convertido, particoes: [ano, mes], chave: [ano, mes, sigla_tipo_agregacao, codigo_elemento, codigo_variavel, nome_cenario, nome_patamar, data_inicio_periodo], colunas: 11}
  unidades_de_medida:
    valor_variavel: "conforme a variável (ver nome_variavel)"
  dados_pessoais: nenhum
  eras: []
  revisado_em: 2026-12-25
  versao_fetcher: 0.8.0
---

# NEWAVE - Resultados da Simulação Final do PMO (completo)

## Resumo

Resultados consolidados da simulação final (NWLISTOP) do modelo NEWAVE usada no Programa Mensal da Operação (PMO), por período, cenário, variável, patamar e nível de agregação (usina, REE, subsistema e intercâmbio). Esta é a versão completa, com todos os cenários estatísticos e as faixas de cada patamar.

## Ficha técnica

<!-- gerado:ficha -->

| Campo | Valor |
|---|---|
| Dataset | `ons/newave-resultados-pmo` |
| Órgão | Operador Nacional do Sistema Elétrico (ONS) |
| Página oficial | https://dados.ons.org.br/dataset/newave-resultados-pmo |
| Licença | Creative Commons Atribuição (CC BY), conforme o portal de dados abertos do ONS: https://dados.ons.org.br/dataset/newave-resultados-pmo |
| Periodicidade | mensal (uma edição do PMO por mês) |
| Cobertura | 2025-12 a em-curso |
| Unidade (uma linha) | o valor de uma variável do NEWAVE para um elemento (usina, REE, subsistema ou par de subsistemas), num período, cenário e patamar, numa edição do PMO |
| Granularidade | espacial: usina, REE, subsistema ou par de subsistemas; temporal: mensal (um mês de início do período por linha) |
| Formato bruto | arquivos Parquet (só esse formato) no bucket público S3 do ONS, um por edição do PMO |
| Estado no lake | convertido |
| Partições | `ano`, `mes` |
| Chave | `ano`, `mes`, `sigla_tipo_agregacao`, `codigo_elemento`, `codigo_variavel`, `nome_cenario`, `nome_patamar`, `data_inicio_periodo` |
| Colunas | 11 |
| Unidades de medida | `valor_variavel`: conforme a variável (ver nome_variavel) |
| Dados pessoais | nenhum |
| Eras | nenhuma |
| Revisado em | 2026-12-25 |
| Versão do fetcher | 0.8.0 |

## Origem e coleta

- Fonte: Portal de Dados Abertos do ONS (conjunto `newave-resultados-pmo`, https://dados.ons.org.br/dataset/newave-resultados-pmo). Os arquivos ficam no bucket público S3 do ONS, em `dataset/newave_resultados_pmo/`.
- O ONS publica um arquivo por edição do PMO, de 2025-12 a 2026-12, com o prefixo `NEWAVE_RESULTADOS_PMO` (`NEWAVE_RESULTADOS_PMO_AAAA_MM.parquet`), só em Parquet (40 a 49 MB cada; 13 arquivos, 0,6 GB). O pacote do CKAN publica ainda os arquivos do cenário médio (`NEWAVE_RESULTADOS_MEDIA_PMO_*`), que o fetcher trata como outro conjunto, `newave-resultados-media-pmo`, na pasta `newave-resultados-media-pmo`. Listagem do bucket em 2026-12-25.
- No bruto, o arquivo fica em `newave-resultados-pmo/newave-resultados-pmo_AAAA-MM@AAAAMMDD.parquet`; o carimbo é a data do `Last-Modified` do objeto no bucket e o lake converte a versão mais recente. O conjunto é o próprio grupo e a própria pasta (`sync newave-resultados-pmo`); o apelido `pmo` baixa todos os conjuntos do PMO e do NEWAVE.
- O dicionário de dados do ONS (PDF e JSON) fica no mesmo diretório e o fetcher não o baixa; as descrições da seção Variáveis vêm do JSON do dicionário, conferidas contra os valores observados.
- Dicionário de dados em PDF: https://ons-aws-prod-opendata.s3.amazonaws.com/dataset/newave_resultados_pmo/DicionarioDados_NEWAVE_ResultadosPMO.pdf

## Conteúdo

- Unidade de análise: o valor de uma variável do NEWAVE (47 códigos: custo marginal, energia armazenada e afluente, geração, vertimento, vazões, volumes, cotas...) para um elemento, num mês, cenário e patamar.
- 13 arquivos convertidos, de 2025-12 a 2026-12: entre 34,8 e 42,6 milhões de linhas por arquivo e 505.907.820 linhas no total (0,5 bilhão). Os períodos de cada arquivo vão do mês da edição até dezembro de 2029 (edição 2025-12) ou dezembro de 2030 (edições de 2026).
- 22 cenários estatísticos (`mean`, `median`, `min`, `max` e os percentis `p5` a `p95`, de 5 em 5), cinco níveis de agregação (`UHE`, `UTE`, `REE`, `SBM`, `SBP`) e, por patamar de carga, as faixas inferior (`_inf`) e superior (`_sup`).
- O conjunto do cenário médio (`newave-resultados-media-pmo`) é o recorte `nome_cenario = 'mean'` sem as faixas `_inf` e `_sup`: na edição 2026-12 as duas têm as mesmas 543.606 linhas e chaves (13 valores diferem em mais de 1e-9).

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
| `codigo_pmo` | `cod_pmo` | texto | Código da edição do Programa Mensal da Operação (PMO) a que o arquivo se refere, no formato `AAAA-MM`. É o mesmo mês do nome do arquivo. | — | 2025-12 a 2026-12 |
| `data_inicio_periodo` | `dat_inicio` | data | Data de início do período a que o resultado se refere (primeiro dia do mês, dentro do horizonte do estudo). | — | 2025-12 a 2026-12 |
| `nome_cenario` | `nom_cenario` | texto | Cenário estatístico dos resultados: `mean` (média), `median` (mediana), `min`, `max` e os percentis `p5` a `p95` (de 5 em 5). | — | 2025-12 a 2026-12 |
| `sigla_tipo_agregacao` | `tip_agregacao` | texto | Nível de agregação do elemento: `UHE` (usina hidrelétrica), `UTE` (usina termelétrica), `REE` (reservatório equivalente de energia), `SBM` (subsistema) e `SBP` (par de subsistemas, para os intercâmbios). | — | 2025-12 a 2026-12 |
| `codigo_elemento` | `cod_elemento` | texto | Código do elemento: da usina, do REE, do subsistema ou do SIN; no `SBP`, o par de subsistemas (`1-2`). Texto, para não perder o par. | — | 2025-12 a 2026-12 |
| `nome_elemento` | `nom_elemento` | texto | Nome do elemento, como o ONS publica (`STA CLARA MG`). | — | 2025-12 a 2026-12 |
| `codigo_variavel` | `cod_variavel` | texto | Identificador da variável do NEWAVE (`GHID`, geração hidráulica). | — | 2025-12 a 2026-12 |
| `nome_variavel` | `nom_variavel` | texto | Nome completo da variável, com a unidade entre colchetes (`Geração Hidráulica [MWmes]`). | — | 2025-12 a 2026-12 |
| `nome_patamar` | `nom_patamar` | texto | Patamar de carga com o número na frente: `0_Média`, `1_Pesado`, `2_Médio` e `3_Leve`; no arquivo completo, também as faixas inferior (`_inf`) e superior (`_sup`) de cada patamar (`0_inf`, `0_sup`...). | — | 2025-12 a 2026-12 |
| `valor_variavel` | `val_variavel` | número | Valor da variável, na unidade indicada em `nome_variavel`. Nas faixas `_inf` e `_sup` o ONS publica infinito ("sem limite"); o lake grava nulo e marca `sem_limite`. Nulo sem `sem_limite` é valor ausente na fonte. | conforme a variável (ver `nome_variavel`) | 2025-12 a 2026-12 |
| `sem_limite` | `sem_limite` | lógico | Verdadeiro quando o ONS publicou infinito (`-inf` ou `inf`, "sem limite") no valor, que o lake grava como nulo em `valor_variavel`. Só ocorre nas faixas `_inf` (limite inferior, `-inf`) e `_sup` (limite superior, `inf`) do patamar. Coluna que o conversor acrescenta; não vem do ONS. | — | 2025-12 a 2026-12 |

## No lake

- Dataset `ons/newave-resultados-pmo`, particionado por `ano`, `mes` (o ano e o mês da edição do PMO, do nome do arquivo); um Parquet por arquivo de origem.
- Os nomes e os tipos das colunas vêm do contrato de colunas do fetcher (`contratos/newave-resultados-pmo.columns.toml`), que guarda também o nome de cada coluna no arquivo do ONS (`nome_na_fonte`). O conversor lê o Parquet (ou o CSV, `;`, todo como texto) e grava o Parquet tipado, igual em todos os arquivos: números como `double`, datas como `date` e códigos como texto. Uma coluna nova no arquivo do ONS faz a conversão falhar, com o nome da coluna, até o contrato a declarar.
- Dataset novo: não há nomes anteriores a mapear.
- A partição vem do nome do arquivo (`NEWAVE_RESULTADOS_PMO_AAAA_MM`) e não é uma coluna do Parquet; coincide com `codigo_pmo`.
- **Infinito.** Nas faixas `_inf` e `_sup` o ONS publica `-inf` e `inf` ("sem limite"), 35% das linhas. O contrato tipado não guarda infinito: o conversor grava nulo em `valor_variavel` e marca `sem_limite = true` (coluna que ele acrescenta). O sinal fica no patamar (`_inf` era `-inf`, `_sup` era `inf`, conferido nos 13 arquivos). Nulo com `sem_limite = false` é valor ausente na fonte (35.618 valores nos 13 arquivos).
- **Leitura em fluxo.** Cada arquivo tem mais de 30 milhões de linhas; o Parquet com mais de 5 milhões de linhas é lido e gravado em fluxo (medido na conversão dos 13 arquivos: 1,5 GB de memória e 6 minutos), com o mesmo resultado da leitura de uma vez.
- O texto é gravado sem espaços nas pontas (o bruto preserva o original); o texto que fica vazio depois de aparar vira nulo.

## Cuidados de uso

- **É um conjunto grande.** 0,5 bilhão de linhas e 475 MB de Parquet no lake. Filtre por `ano`, `mes`, `codigo_variavel`, `nome_cenario` e `sigla_tipo_agregacao` antes de agregar; o `union_by_name` nos Parquet não é necessário aqui (o esquema é igual em todos os arquivos).
- `valor_variavel` mistura unidades (MWmes, hm3, m3/s, R$/MWh, %, m...): a unidade vem entre colchetes em `nome_variavel`. `codigo_variavel` não identifica a unidade sozinho (`VAGUA` aparece em R$/MWh e em R$/hm3).
- `codigo_elemento` é texto: no `SBP` é o par de subsistemas (`1-2`), nos demais, o número da usina, do REE ou do subsistema.
- Os patamares levam o número na frente (`0_Média`, `1_Pesado`, `2_Médio`, `3_Leve`) e a grafia difere da previsão de UNSI (`0_Medio`).
- Para o cenário médio sem as faixas, use `newave-resultados-media-pmo` (é bem menor).

## Exemplos

Custo marginal de operação (CMO) do subsistema 1 (patamar médio) nos cenários médio, p5 e p95 da edição 2026-12, nos primeiros meses do horizonte.

```python
import duckdb

duckdb.sql("""
SELECT data_inicio_periodo, nome_cenario, round(valor_variavel, 2) AS cmo
FROM read_parquet('lake/ons/newave-resultados-pmo/ano=2026/mes=12/*.parquet')
WHERE codigo_variavel = 'CMO' AND sigla_tipo_agregacao = 'SBM' AND codigo_elemento = '1'
  AND nome_patamar = '0_Média' AND nome_cenario IN ('mean', 'p5', 'p95')
  AND NOT sem_limite
ORDER BY 1, 2 LIMIT 9
""").show()
```

## Referências

- Conjunto no portal de dados abertos do ONS: https://dados.ons.org.br/dataset/newave-resultados-pmo
- Dicionário de dados (PDF): https://ons-aws-prod-opendata.s3.amazonaws.com/dataset/newave_resultados_pmo/DicionarioDados_NEWAVE_ResultadosPMO.pdf
- Programa de dados abertos da AWS com o catálogo do ONS: https://registry.opendata.aws/ons-opendata-portal/
