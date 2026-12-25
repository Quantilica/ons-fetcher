---
dataset:
  id: previsao-carga-global-pmo
  fonte: ons
  titulo: "Previsão de Carga Global para o PMO (ONS)"
  resumo: "Acompanhamento e previsão da carga global para o Programa Mensal da Operação (PMO) nos últimos três anos a partir do ano corrente, por subsistema e para o SIN, em MWmed, com as taxas de crescimento verificada e ajustada."
  orgao: Operador Nacional do Sistema Elétrico (ONS)
  pagina_oficial: https://dados.ons.org.br/dataset/previsaocargaglobalpmo
  licenca: "Creative Commons Atribuição (CC BY), conforme o portal de dados abertos do ONS: https://dados.ons.org.br/dataset/previsaocargaglobalpmo"
  periodicidade: "mensal (o ONS reescreve o arquivo a cada atualização)"
  cobertura: {inicio: 2024, fim: em-curso}
  unidade: "a carga global (verificada e prevista) de um subsistema, ou do SIN, num mês"
  granularidade: {espacial: "subsistema (N, NE, S, SECO) e SIN", temporal: "mensal"}
  formato_bruto: "arquivo Parquet (ou CSV com ponto e vírgula) único no bucket público S3 do ONS, sem histórico"
  lake: {estado: convertido, particoes: [], chave: [ano, sigla_mes_referencia, sigla_subsistema], colunas: 7}
  unidades_de_medida:
    carga_verificada_mwmed: "MWmed"
    carga_prevista_mwmed: "MWmed"
    percentual_crescimento_carga_verificada: "%"
    percentual_crescimento_carga_ajustada: "%"
  dados_pessoais: nenhum
  eras: []
  revisado_em: 2026-12-25
  versao_fetcher: 0.7.0
---

# Previsão de Carga Global para o PMO

## Resumo

Acompanhamento e previsão da carga global para o Programa Mensal da Operação (PMO) nos últimos três anos a partir do ano corrente, por subsistema e para o SIN, em MWmed, com as taxas de crescimento verificada e ajustada.

## Ficha técnica

<!-- gerado:ficha -->

| Campo | Valor |
|---|---|
| Dataset | `ons/previsao-carga-global-pmo` |
| Órgão | Operador Nacional do Sistema Elétrico (ONS) |
| Página oficial | https://dados.ons.org.br/dataset/previsaocargaglobalpmo |
| Licença | Creative Commons Atribuição (CC BY), conforme o portal de dados abertos do ONS: https://dados.ons.org.br/dataset/previsaocargaglobalpmo |
| Periodicidade | mensal (o ONS reescreve o arquivo a cada atualização) |
| Cobertura | 2024 a em-curso |
| Unidade (uma linha) | a carga global (verificada e prevista) de um subsistema, ou do SIN, num mês |
| Granularidade | espacial: subsistema (N, NE, S, SECO) e SIN; temporal: mensal |
| Formato bruto | arquivo Parquet (ou CSV com ponto e vírgula) único no bucket público S3 do ONS, sem histórico |
| Estado no lake | convertido |
| Partições | — |
| Chave | `ano`, `sigla_mes_referencia`, `sigla_subsistema` |
| Colunas | 7 |
| Unidades de medida | `carga_verificada_mwmed`: MWmed; `carga_prevista_mwmed`: MWmed; `percentual_crescimento_carga_verificada`: %; `percentual_crescimento_carga_ajustada`: % |
| Dados pessoais | nenhum |
| Eras | nenhuma |
| Revisado em | 2026-12-25 |
| Versão do fetcher | 0.7.0 |

## Origem e coleta

- Fonte: Portal de Dados Abertos do ONS (conjunto `previsaocargaglobalpmo`, https://dados.ons.org.br/dataset/previsaocargaglobalpmo). Os arquivos ficam no bucket público S3 do ONS, em `dataset/previsaocargaglobalpmo/`.
- O ONS publica um único arquivo, `PREVISAOCARGAGLOBALPMO.parquet` (também CSV e XLSX), que cobre os três anos mais recentes (2024 a 2026 em 2026-12-24) e é reescrito a cada atualização. Os dados passam por consistência recorrente e podem ser atualizados depois da publicação.
- No bruto, o arquivo fica em `previsao-carga-global-pmo/previsao-carga-global-pmo@AAAAMMDD.parquet`; o carimbo é a data do `Last-Modified` do objeto no bucket e o lake converte a versão mais recente. O conjunto é o próprio grupo e a própria pasta (`sync previsao-carga-global-pmo`); o apelido `pmo` baixa todos os conjuntos do PMO e do NEWAVE.
- O dicionário de dados do ONS (PDF e JSON) fica no mesmo diretório e o fetcher não o baixa; as descrições da seção Variáveis vêm do JSON do dicionário, conferidas contra os valores observados.
- Dicionário de dados em PDF: https://ons-aws-prod-opendata.s3.amazonaws.com/dataset/previsaocargaglobalpmo/DicionarioDados_PrevisaoCargaGlobalPMO.pdf

## Conteúdo

- Unidade de análise: a carga global de um subsistema (ou do SIN) num mês, verificada e prevista.
- 360 linhas em 2026-12-24: 3 anos x 12 meses x 5 subsistemas x 2 (a fonte repete cada linha).
- Nos meses ainda sem verificação a carga verificada é nula e a prevista existe; em 2024, só o SIN tem previsão.

## Variáveis

<!-- gerado:legenda-variaveis -->

Cada linha é uma coluna do Parquet do lake, na ordem do arquivo.

- **Coluna no lake**: o nome gravado no arquivo, já padronizado. **Na fonte**: o cabeçalho com que a fonte publica a coluna.
- **Tipo**: o tipo declarado no contrato de colunas. O valor é convertido na carga e gravado já com esse tipo (`texto`, `inteiro`, `decimal`, `número`, `data`, `data e hora`, `hora` ou `lógico`); `decimal` guarda o valor exato, sem arredondamento de ponto flutuante.
- **Nulos**: o campo vazio e os marcadores de ausência que o contrato declara (as sentinelas) viram nulo. O valor que não converte ao tipo também vira nulo e é contado no rodapé do Parquet; se passa do limite do contrato, a carga falha em vez de gravar dado ruim.
- **Unidade / códigos**: a unidade de medida da coluna ou o significado dos códigos; `—` quando o contrato não informa.
- **Período**: o primeiro e o último período, nas partições do lake, em que a coluna aparece; `—` quando o dataset não tem partição de período.

<!-- /gerado:legenda-variaveis -->

Descrições do dicionário de dados do ONS (JSON publicado com o conjunto), adaptadas ao contrato de colunas. Os nomes do lake seguem o glossário do lake e vêm do contrato (`contratos/<dataset>.columns.toml`); a coluna 'Na fonte' mostra o nome da coluna no arquivo do ONS.

| Coluna no lake | Na fonte | Tipo | Descrição | Unidade / códigos | Período |
|---|---|---|---|---|---|
| `ano` | `ano_referencia` | inteiro | Ano de referência da carga. O Parquet do ONS o traz como número decimal (`2024.0`); o lake grava inteiro. | — | — |
| `sigla_mes_referencia` | `mes_referencia` | texto | Mês de referência da carga, pela sigla de três letras em português (`JAN`, `FEV`, `MAR`, `ABR`, `MAI`, `JUN`, `JUL`, `AGO`, `SET`, `OUT`, `NOV`, `DEZ`). | — | — |
| `sigla_subsistema` | `cod_sissubsistema` | texto | Subsistema do Sistema Interligado Nacional (SIN) ou o próprio SIN: `N`, `NE`, `S`, `SECO` (Sudeste/Centro-Oeste, que as demais séries do ONS chamam `SE`) e `SIN`. | — | — |
| `carga_verificada_mwmed` | `val_verificado` | número | Carga global verificada no mês, em MWmed. Nulo nos meses ainda sem verificação. | MWmed | — |
| `carga_prevista_mwmed` | `val_previsto` | número | Carga global prevista no planejamento anual e em suas revisões quadrimestrais, em MWmed. Nulo onde a fonte não traz previsão (em 2024, só o SIN traz). | MWmed | — |
| `percentual_crescimento_carga_verificada` | `val_taxacgverificada` | número | Taxa de crescimento da carga global verificada, em porcentagem. Nulo em parte dos meses (110 das 360 linhas do arquivo de 2026-12-24). | % | — |
| `percentual_crescimento_carga_ajustada` | `val_taxacgajustada` | número | Taxa de crescimento da carga global ajustada, em porcentagem. Nulo em parte dos meses (110 das 360 linhas do arquivo de 2026-12-24). | % | — |

## No lake

- Dataset `ons/previsao-carga-global-pmo`, sem partição; um Parquet por arquivo de origem.
- Os nomes e os tipos das colunas vêm do contrato de colunas do fetcher (`contratos/previsao-carga-global-pmo.columns.toml`), que guarda também o nome de cada coluna no arquivo do ONS (`nome_na_fonte`). O conversor lê o Parquet (ou o CSV, `;`, todo como texto) e grava o Parquet tipado, igual em todos os arquivos: números como `double`, datas como `date` e códigos como texto. Uma coluna nova no arquivo do ONS faz a conversão falhar, com o nome da coluna, até o contrato a declarar.
- Dataset novo: não há nomes anteriores a mapear.
- Sem partição: o arquivo da fonte é único e o lake guarda só a última versão (a anterior é substituída na reconversão).
- O texto é gravado sem espaços nas pontas (o bruto preserva o original); o texto que fica vazio depois de aparar vira nulo.

## Cuidados de uso

- **A fonte repete cada linha duas vezes** (360 linhas, 180 distintas, nos 5 subsistemas x 36 meses). O lake preserva as repetições; use `DISTINCT` antes de somar.
- `sigla_subsistema` usa `SECO` para o Sudeste/Centro-Oeste (`SE/CO` nos conjuntos do NEWAVE e `SE` nas demais séries do ONS) e `SIN` para o total.
- O mês é a sigla de três letras em português (`JAN`...`DEZ`), guardada como texto, e `ano` vem como número decimal no Parquet do ONS (`2024.0`), gravado como inteiro. Para ordenar por data, junte `ano` e o mês.
- O arquivo cobre só os três anos mais recentes e o ano corrente muda a janela: não é uma série longa. Guarde cópias do bruto se precisar do histórico.
- As taxas de crescimento são nulas em parte dos meses (110 das 360 linhas).

## Exemplos

Carga global verificada e prevista do SIN em 2025, por mês (sem as linhas repetidas).

```python
import duckdb

duckdb.sql("""
SELECT sigla_mes_referencia, carga_verificada_mwmed, carga_prevista_mwmed
FROM (SELECT DISTINCT * FROM read_parquet('lake/ons/previsao-carga-global-pmo/*.parquet'))
WHERE ano = 2025 AND sigla_subsistema = 'SIN'
""").show()
```

## Referências

- Conjunto no portal de dados abertos do ONS: https://dados.ons.org.br/dataset/previsaocargaglobalpmo
- Dicionário de dados (PDF): https://ons-aws-prod-opendata.s3.amazonaws.com/dataset/previsaocargaglobalpmo/DicionarioDados_PrevisaoCargaGlobalPMO.pdf
- Programa de dados abertos da AWS com o catálogo do ONS: https://registry.opendata.aws/ons-opendata-portal/
