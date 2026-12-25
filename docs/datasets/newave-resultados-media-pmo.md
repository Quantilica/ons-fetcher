---
dataset:
  id: newave-resultados-media-pmo
  fonte: ons
  titulo: "NEWAVE - Resultados da Simulação Final do PMO (cenário médio) (ONS)"
  resumo: "Resultados consolidados da simulação final (NWLISTOP) do modelo NEWAVE usada no Programa Mensal da Operação (PMO), por período, cenário, variável, patamar e nível de agregação (usina, REE, subsistema e intercâmbio). Esta é a versão do cenário médio (mean) por patamar de carga, de uma edição do PMO por arquivo."
  orgao: Operador Nacional do Sistema Elétrico (ONS)
  pagina_oficial: https://dados.ons.org.br/dataset/newave-resultados-pmo
  licenca: "Creative Commons Atribuição (CC BY), conforme o portal de dados abertos do ONS: https://dados.ons.org.br/dataset/newave-resultados-pmo"
  periodicidade: "mensal (uma edição do PMO por mês)"
  cobertura: {inicio: "2025-12", fim: em-curso}
  unidade: "o valor médio de uma variável do NEWAVE para um elemento (usina, REE, subsistema ou par de subsistemas), num período e patamar, numa edição do PMO"
  granularidade: {espacial: "usina, REE, subsistema ou par de subsistemas", temporal: "mensal (um mês de início do período por linha)"}
  formato_bruto: "arquivos Parquet (ou CSV com ponto e vírgula) no bucket público S3 do ONS, um por edição do PMO"
  lake: {estado: convertido, particoes: [ano, mes], chave: [ano, mes, sigla_tipo_agregacao, codigo_elemento, codigo_variavel, nome_patamar, data_inicio_periodo], colunas: 10}
  unidades_de_medida:
    valor_variavel: "conforme a variável (ver nome_variavel)"
  dados_pessoais: nenhum
  eras: []
  revisado_em: 2026-12-25
  versao_fetcher: 0.7.0
---

# NEWAVE - Resultados da Simulação Final do PMO (cenário médio)

## Resumo

Resultados consolidados da simulação final (NWLISTOP) do modelo NEWAVE usada no Programa Mensal da Operação (PMO), por período, cenário, variável, patamar e nível de agregação (usina, REE, subsistema e intercâmbio). Esta é a versão do cenário médio (mean) por patamar de carga, de uma edição do PMO por arquivo.

## Ficha técnica

<!-- gerado:ficha -->

| Campo | Valor |
|---|---|
| Dataset | `ons/newave-resultados-media-pmo` |
| Órgão | Operador Nacional do Sistema Elétrico (ONS) |
| Página oficial | https://dados.ons.org.br/dataset/newave-resultados-pmo |
| Licença | Creative Commons Atribuição (CC BY), conforme o portal de dados abertos do ONS: https://dados.ons.org.br/dataset/newave-resultados-pmo |
| Periodicidade | mensal (uma edição do PMO por mês) |
| Cobertura | 2025-12 a em-curso |
| Unidade (uma linha) | o valor médio de uma variável do NEWAVE para um elemento (usina, REE, subsistema ou par de subsistemas), num período e patamar, numa edição do PMO |
| Granularidade | espacial: usina, REE, subsistema ou par de subsistemas; temporal: mensal (um mês de início do período por linha) |
| Formato bruto | arquivos Parquet (ou CSV com ponto e vírgula) no bucket público S3 do ONS, um por edição do PMO |
| Estado no lake | convertido |
| Partições | `ano`, `mes` |
| Chave | `ano`, `mes`, `sigla_tipo_agregacao`, `codigo_elemento`, `codigo_variavel`, `nome_patamar`, `data_inicio_periodo` |
| Colunas | 10 |
| Unidades de medida | `valor_variavel`: conforme a variável (ver nome_variavel) |
| Dados pessoais | nenhum |
| Eras | nenhuma |
| Revisado em | 2026-12-25 |
| Versão do fetcher | 0.7.0 |

## Origem e coleta

- Fonte: Portal de Dados Abertos do ONS (conjunto `newave-resultados-pmo`, https://dados.ons.org.br/dataset/newave-resultados-pmo). Os arquivos ficam no bucket público S3 do ONS, em `dataset/newave_resultados_pmo/`.
- O ONS publica um arquivo por edição do PMO, de 2025-12 a 2026-12, com o prefixo `NEWAVE_RESULTADOS_MEDIA_PMO` (`NEWAVE_RESULTADOS_MEDIA_PMO_AAAA_MM.parquet`), cada um também em CSV (46 a 57 MB) e em XLSX; está no mesmo pacote do CKAN e no mesmo diretório do bucket dos resultados completos (`newave-resultados-pmo`). Listagem do bucket em 2026-12-25: 13 arquivos Parquet, 13 CSV e 13 XLSX.
- O fetcher baixa o Parquet (3 a 3,5 MB por arquivo), o melhor formato.
- No bruto, o arquivo fica em `newave-resultados-media-pmo/newave-resultados-media-pmo_AAAA-MM@AAAAMMDD.parquet`; o carimbo é a data do `Last-Modified` do objeto no bucket e o lake converte a versão mais recente. O conjunto é o próprio grupo e a própria pasta (`sync newave-resultados-media-pmo`); o apelido `pmo` baixa todos os conjuntos do PMO e do NEWAVE.
- O dicionário de dados do ONS (PDF e JSON) fica no mesmo diretório e o fetcher não o baixa; as descrições da seção Variáveis vêm do JSON do dicionário, conferidas contra os valores observados.
- Dicionário de dados em PDF: https://ons-aws-prod-opendata.s3.amazonaws.com/dataset/newave_resultados_pmo/DicionarioDados_NEWAVE_ResultadosPMO.pdf

## Conteúdo

- Unidade de análise: o valor do cenário médio de uma variável do NEWAVE para um elemento, num mês e patamar, numa edição do PMO.
- 13 arquivos convertidos, de 2025-12 a 2026-12: entre 526.604 e 644.821 linhas por arquivo e 7.665.270 linhas no total. É o recorte `mean` do conjunto completo (`newave-resultados-pmo`), sem as faixas `_inf` e `_sup`; na edição 2026-12 as duas têm as mesmas 543.606 linhas e chaves.
- 47 variáveis e cinco níveis de agregação (`UHE`, `UTE`, `REE`, `SBM`, `SBP`); em 2026-12, 171 usinas hidrelétricas, 167 termelétricas, 12 REE, 5 subsistemas e 10 pares de subsistemas.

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
| `nome_cenario` | `nom_cenario` | texto | Cenário dos resultados: no arquivo do cenário médio, sempre `mean`. | — | 2025-12 a 2026-12 |
| `sigla_tipo_agregacao` | `tip_agregacao` | texto | Nível de agregação do elemento: `UHE` (usina hidrelétrica), `UTE` (usina termelétrica), `REE` (reservatório equivalente de energia), `SBM` (subsistema) e `SBP` (par de subsistemas, para os intercâmbios). | — | 2025-12 a 2026-12 |
| `codigo_elemento` | `cod_elemento` | texto | Código do elemento: da usina, do REE, do subsistema ou do SIN; no `SBP`, o par de subsistemas (`1-2`). Texto, para não perder o par. | — | 2025-12 a 2026-12 |
| `nome_elemento` | `nom_elemento` | texto | Nome do elemento, como o ONS publica (`STA CLARA MG`). | — | 2025-12 a 2026-12 |
| `codigo_variavel` | `cod_variavel` | texto | Identificador da variável do NEWAVE (`GHID`, geração hidráulica). | — | 2025-12 a 2026-12 |
| `nome_variavel` | `nom_variavel` | texto | Nome completo da variável, com a unidade entre colchetes (`Geração Hidráulica [MWmes]`). | — | 2025-12 a 2026-12 |
| `nome_patamar` | `nom_patamar` | texto | Patamar de carga do resultado, com o número na frente (`0_Média`, `1_Pesado`, `2_Médio`, `3_Leve`). | — | 2025-12 a 2026-12 |
| `valor_variavel` | `val_variavel` | número | Valor da variável, na unidade indicada em `nome_variavel`. | conforme a variável (ver `nome_variavel`) | 2025-12 a 2026-12 |

## No lake

- Dataset `ons/newave-resultados-media-pmo`, particionado por `ano`, `mes` (o ano e o mês da edição do PMO, do nome do arquivo); um Parquet por arquivo de origem.
- Os nomes e os tipos das colunas vêm do contrato de colunas do fetcher (`contratos/newave-resultados-media-pmo.columns.toml`), que guarda também o nome de cada coluna no arquivo do ONS (`nome_na_fonte`). O conversor lê o Parquet (ou o CSV, `;`, todo como texto) e grava o Parquet tipado, igual em todos os arquivos: números como `double`, datas como `date` e códigos como texto. Uma coluna nova no arquivo do ONS faz a conversão falhar, com o nome da coluna, até o contrato a declarar.
- Dataset novo: não há nomes anteriores a mapear.
- A partição vem do nome do arquivo (`NEWAVE_RESULTADOS_MEDIA_PMO_AAAA_MM`) e não é uma coluna do Parquet; coincide com `codigo_pmo`.
- No Parquet de 2026-12, `dat_inicio` é texto (`AAAA-MM-DD`), e no conjunto completo é data; o contrato lê as duas formas e grava `date`.
- O texto é gravado sem espaços nas pontas (o bruto preserva o original); o texto que fica vazio depois de aparar vira nulo.

## Cuidados de uso

- `valor_variavel` mistura unidades (MWmes, hm3, m3/s, R$/MWh, %, m...): a unidade vem entre colchetes em `nome_variavel`. `codigo_variavel` não identifica a unidade sozinho (`VAGUA` aparece em R$/MWh e em R$/hm3).
- `codigo_elemento` é texto: no `SBP` é o par de subsistemas (`1-2`), nos demais, o número da usina, do REE ou do subsistema.
- `valor_variavel` é nulo, por valor ausente na fonte, em 49 a 99 linhas por arquivo.
- Para os outros cenários (percentis, mediana, mínimo e máximo) e as faixas de cada patamar, use `newave-resultados-pmo`.

## Exemplos

Custo marginal de operação (CMO, patamar médio) por subsistema na edição 2026-12 do PMO, nos primeiros meses do horizonte.

```python
import duckdb

duckdb.sql("""
SELECT codigo_elemento, data_inicio_periodo, round(valor_variavel, 2) AS cmo
FROM read_parquet('lake/ons/newave-resultados-media-pmo/**/*.parquet', hive_partitioning = true, union_by_name = true)
WHERE ano = 2026 AND mes = 12 AND codigo_variavel = 'CMO' AND nome_patamar = '0_Média' AND sigla_tipo_agregacao = 'SBM'
ORDER BY 1, 2 LIMIT 6
""").show()
```

## Referências

- Conjunto no portal de dados abertos do ONS: https://dados.ons.org.br/dataset/newave-resultados-pmo
- Dicionário de dados (PDF): https://ons-aws-prod-opendata.s3.amazonaws.com/dataset/newave_resultados_pmo/DicionarioDados_NEWAVE_ResultadosPMO.pdf
- Programa de dados abertos da AWS com o catálogo do ONS: https://registry.opendata.aws/ons-opendata-portal/
