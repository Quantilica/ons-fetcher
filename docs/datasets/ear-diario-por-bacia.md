---
dataset:
  id: ear-diario-por-bacia
  fonte: ons
  titulo: "EAR Diário por Bacia (ONS)"
  resumo: "Energia armazenada (EAR) diária por bacia hidro-energética, em MWmês e em percentual da EAR máxima."
  orgao: Operador Nacional do Sistema Elétrico (ONS)
  pagina_oficial: https://dados.ons.org.br/dataset/ear-diario-por-bacia
  licenca: "Creative Commons Atribuição (CC BY), conforme o portal de dados abertos do ONS: https://dados.ons.org.br/dataset/ear-diario-por-bacia"
  periodicidade: "diária (o ONS atualiza duas vezes ao dia)"
  cobertura: {inicio: 2000, fim: em-curso}
  unidade: "a EAR de uma bacia em um dia"
  granularidade: {espacial: "bacia hidro-energética", temporal: "diária"}
  formato_bruto: "arquivos Parquet (ou CSV com ponto e vírgula, quando não há Parquet) no bucket público S3 do ONS, um por ano"
  lake: {estado: convertido, particoes: [ano], chave: [ano, nome_bacia, data_medicao], colunas: 5}
  unidades_de_medida:
    energia_armazenada_maxima_mwmes: "MWmês"
    energia_armazenada_verificada_mwmes: "MWmês"
    percentual_energia_armazenada_verificada: "%"
  dados_pessoais: nenhum
  eras: []
  revisado_em: 2026-12-25
  versao_fetcher: 0.8.0
---

# EAR Diário por Bacia

## Resumo

Energia armazenada (EAR) diária por bacia hidro-energética, em MWmês e em percentual da EAR máxima. A energia armazenada (EAR) é a energia associada ao volume de água nos reservatórios que pode virar geração na própria usina e em todas as usinas à jusante na cascata; a EAR máxima é a capacidade de armazenamento com todos os reservatórios cheios.

## Ficha técnica

<!-- gerado:ficha -->

| Campo | Valor |
|---|---|
| Dataset | `ons/ear-diario-por-bacia` |
| Órgão | Operador Nacional do Sistema Elétrico (ONS) |
| Página oficial | https://dados.ons.org.br/dataset/ear-diario-por-bacia |
| Licença | Creative Commons Atribuição (CC BY), conforme o portal de dados abertos do ONS: https://dados.ons.org.br/dataset/ear-diario-por-bacia |
| Periodicidade | diária (o ONS atualiza duas vezes ao dia) |
| Cobertura | 2000 a em-curso |
| Unidade (uma linha) | a EAR de uma bacia em um dia |
| Granularidade | espacial: bacia hidro-energética; temporal: diária |
| Formato bruto | arquivos Parquet (ou CSV com ponto e vírgula, quando não há Parquet) no bucket público S3 do ONS, um por ano |
| Estado no lake | convertido |
| Partições | `ano` |
| Chave | `ano`, `nome_bacia`, `data_medicao` |
| Colunas | 5 |
| Unidades de medida | `energia_armazenada_maxima_mwmes`: MWmês; `energia_armazenada_verificada_mwmes`: MWmês; `percentual_energia_armazenada_verificada`: % |
| Dados pessoais | nenhum |
| Eras | nenhuma |
| Revisado em | 2026-12-25 |
| Versão do fetcher | 0.8.0 |

## Origem e coleta

- Fonte: Portal de Dados Abertos do ONS (conjunto `ear-diario-por-bacia`, https://dados.ons.org.br/dataset/ear-diario-por-bacia). Os arquivos ficam no bucket público S3 do ONS, em `dataset/ear_bacia_di/`.
- O ONS publica um arquivo por ano com o prefixo `EAR_DIARIO_BACIAS` (`EAR_DIARIO_BACIAS_AAAA.parquet`), cada um também em CSV e em XLSX. Listagem do bucket em 2026-11-15: 27 arquivos Parquet e 27 CSV, de 2000 a 2026.
- No bruto, o arquivo fica em `hidrologia/ear-diario-por-bacia_AAAA@AAAAMMDD.<extensão>`; o carimbo é a data do `Last-Modified` do objeto no bucket e o lake converte a versão mais recente.
- O dicionário de dados do ONS (PDF e JSON) fica no mesmo diretório e o fetcher não o baixa; as descrições da seção Variáveis vêm do JSON do dicionário, conferidas contra os valores observados.

## Conteúdo

- Unidade de análise: a EAR de uma bacia em um dia.
- 27 arquivos convertidos (todos os publicados), de 2000 a 2026: 8.475 linhas no primeiro e 11.112 no último; 222.242 linhas no total. O arquivo do ano corrente cresce a cada atualização.

## Variáveis

Descrições do dicionário de dados do ONS (JSON publicado com o conjunto), adaptadas ao contrato de colunas. Os nomes do lake seguem o glossário do lake e vêm do contrato (`contratos/<dataset>.columns.toml`); a coluna 'Na fonte' mostra o nome da coluna no arquivo do ONS.

| Coluna no lake | Na fonte | Tipo | Descrição | Unidade / códigos | Período |
|---|---|---|---|---|---|
| `nome_bacia` | `nomecurto` | texto | Nome curto da bacia hidro-energética. | — | 2000 a 2026 |
| `data_medicao` | `ear_data` | data | Dia observado da medida. | — | 2000 a 2026 |
| `energia_armazenada_maxima_mwmes` | `ear_max_bacia` | número | Energia armazenada (EAR) máxima, em MWmês. | MWmês | 2000 a 2026 |
| `energia_armazenada_verificada_mwmes` | `ear_verif_bacia_mwmes` | número | Energia armazenada (EAR) verificada no dia, em MWmês. | MWmês | 2000 a 2026 |
| `percentual_energia_armazenada_verificada` | `ear_verif_bacia_percentual` | número | Energia armazenada (EAR) verificada no dia, em percentual da EAR máxima. | % da EAR máxima | 2000 a 2026 |

## No lake

- Dataset `ons/ear-diario-por-bacia`, particionado por `ano`; um Parquet por arquivo de origem.
- Os nomes e os tipos das colunas vêm do contrato de colunas do fetcher (`contratos/ear-diario-por-bacia.columns.toml`), que guarda também o nome de cada coluna no arquivo do ONS (`nome_na_fonte`). O conversor lê o Parquet ou o CSV (`;`, UTF-8 ou ISO-8859-1; o CSV todo como texto) e grava o Parquet tipado, igual em todos os anos: números como `double` (ou `decimal(18,2)` nos preços), datas como `date`, instantes como `timestamp` sem fuso (horário de Brasília) e códigos como texto. Os números que o ONS publica como texto (oito casas decimais, zero como `0E-8`) e o texto vazio nas colunas numéricas (nulo) passam pelo mesmo contrato. Uma coluna nova no arquivo do ONS faz a conversão falhar, com o nome da coluna, até o contrato a declarar.
- Nomes anteriores (lake gerado antes do contrato de colunas; reconstruir a fonte, não reconverter por cima): `nomecurto` → `nome_bacia`; `ear_data` → `data_medicao`; `ear_max_bacia` → `energia_armazenada_maxima_mwmes`; `ear_verif_bacia_mwmes` → `energia_armazenada_verificada_mwmes`; `ear_verif_bacia_percentual` → `percentual_energia_armazenada_verificada`.
- A partição vem do nome do arquivo (`EAR_DIARIO_BACIAS_AAAA`) e não é uma coluna do Parquet.
- O texto é gravado sem espaços nas pontas (o bruto preserva o original); o texto que fica vazio depois de aparar vira nulo.

## Cuidados de uso

- **Cada arquivo é a série do período, com o ano corrente em atualização.** O ONS reenvia o arquivo do ano (ou do mês) corrente e avisa que os dados passam por consistência; valores já publicados podem mudar. Reconverta depois de cada atualização antes de fechar um período.
- O arquivo do ONS chama a coluna da bacia de `nomecurto` (o dicionário oficial escreve `nom_curto`); no lake ela é `nome_bacia`.
- `data_medicao` é `date`: o ONS publica o dia como texto `AAAA-MM-DD` e o contrato o converte.

## Exemplos

EAR verificada (percentual) por bacia no último dia publicado.

```python
import duckdb

duckdb.sql("""
    SELECT nome_bacia, data_medicao, percentual_energia_armazenada_verificada
    FROM read_parquet('lake/ons/ear-diario-por-bacia/**/*.parquet', hive_partitioning = true, union_by_name = true)
    WHERE ano = 2026 AND data_medicao = (SELECT max(data_medicao) FROM read_parquet('lake/ons/ear-diario-por-bacia/**/*.parquet', hive_partitioning = true, union_by_name = true) WHERE ano = 2026)
    ORDER BY 3 DESC
""").show()
```

## Referências

- Conjunto no portal de dados abertos do ONS: https://dados.ons.org.br/dataset/ear-diario-por-bacia
- Dicionário de dados (PDF): https://ons-aws-prod-opendata.s3.amazonaws.com/dataset/ear_bacia_di/DicionarioDados_EarPorBacia.pdf
- Programa de dados abertos da AWS com o catálogo do ONS: https://registry.opendata.aws/ons-opendata-portal/
