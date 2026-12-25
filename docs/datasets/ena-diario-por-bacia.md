---
dataset:
  id: ena-diario-por-bacia
  fonte: ons
  titulo: "ENA Diário por Bacia (ONS)"
  resumo: "Energia natural afluente (ENA) diária por bacia hidro-energética, bruta e armazenável, em MWmed e como percentual da média de longo termo (MLT)."
  orgao: Operador Nacional do Sistema Elétrico (ONS)
  pagina_oficial: https://dados.ons.org.br/dataset/ena-diario-por-bacia
  licenca: "Creative Commons Atribuição (CC BY), conforme o portal de dados abertos do ONS: https://dados.ons.org.br/dataset/ena-diario-por-bacia"
  periodicidade: "diária (o ONS atualiza duas vezes ao dia)"
  cobertura: {inicio: 2000, fim: em-curso}
  unidade: "a ENA de uma bacia em um dia"
  granularidade: {espacial: "bacia hidro-energética", temporal: "diária"}
  formato_bruto: "arquivos Parquet (ou CSV com ponto e vírgula, quando não há Parquet) no bucket público S3 do ONS, um por ano"
  lake: {estado: convertido, particoes: [ano], chave: [ano, nome_bacia, data_medicao], colunas: 6}
  unidades_de_medida:
    energia_natural_afluente_bruta_mwmed: "MWmed"
    percentual_energia_natural_afluente_bruta_mlt: "% da MLT"
    energia_natural_afluente_armazenavel_mwmed: "MWmed"
    percentual_energia_natural_afluente_armazenavel_mlt: "% da MLT"
  dados_pessoais: nenhum
  eras: []
  revisado_em: 2026-11-15
  versao_fetcher: 0.3.0
---

# ENA Diário por Bacia

## Resumo

Energia natural afluente (ENA) diária por bacia hidro-energética, bruta e armazenável, em MWmed e como percentual da média de longo termo (MLT). A energia natural afluente (ENA) bruta é a energia produzível pela usina, calculada pelo produto das vazões naturais pelas produtividades a 65% dos volumes úteis; a ENA armazenável desconta as vazões vertidas.

## Ficha técnica

<!-- gerado:ficha -->

| Campo | Valor |
|---|---|
| Dataset | `ons/ena-diario-por-bacia` |
| Órgão | Operador Nacional do Sistema Elétrico (ONS) |
| Página oficial | https://dados.ons.org.br/dataset/ena-diario-por-bacia |
| Licença | Creative Commons Atribuição (CC BY), conforme o portal de dados abertos do ONS: https://dados.ons.org.br/dataset/ena-diario-por-bacia |
| Periodicidade | diária (o ONS atualiza duas vezes ao dia) |
| Cobertura | 2000 a em-curso |
| Unidade (uma linha) | a ENA de uma bacia em um dia |
| Granularidade | espacial: bacia hidro-energética; temporal: diária |
| Formato bruto | arquivos Parquet (ou CSV com ponto e vírgula, quando não há Parquet) no bucket público S3 do ONS, um por ano |
| Estado no lake | convertido |
| Partições | `ano` |
| Chave | `ano`, `nome_bacia`, `data_medicao` |
| Colunas | 6 |
| Unidades de medida | `energia_natural_afluente_bruta_mwmed`: MWmed; `percentual_energia_natural_afluente_bruta_mlt`: % da MLT; `energia_natural_afluente_armazenavel_mwmed`: MWmed; `percentual_energia_natural_afluente_armazenavel_mlt`: % da MLT |
| Dados pessoais | nenhum |
| Eras | nenhuma |
| Revisado em | 2026-11-15 |
| Versão do fetcher | 0.3.0 |

## Origem e coleta

- Fonte: Portal de Dados Abertos do ONS (conjunto `ena-diario-por-bacia`, https://dados.ons.org.br/dataset/ena-diario-por-bacia). Os arquivos ficam no bucket público S3 do ONS, em `dataset/ena_bacia_di/`.
- O ONS publica um arquivo por ano com o prefixo `ENA_DIARIO_BACIAS` (`ENA_DIARIO_BACIAS_AAAA.parquet`), cada um também em CSV e em XLSX. Listagem do bucket em 2026-11-15: 27 arquivos Parquet e 27 CSV, de 2000 a 2026.
- No bruto, o arquivo fica em `hidrologia/ena-diario-por-bacia_AAAA@AAAAMMDD.<extensão>`; o carimbo é a data do `Last-Modified` do objeto no bucket e o lake converte a versão mais recente.
- O dicionário de dados do ONS (PDF e JSON) fica no mesmo diretório e o fetcher não o baixa; as descrições da seção Variáveis vêm do JSON do dicionário, conferidas contra os valores observados.

## Conteúdo

- Unidade de análise: a ENA de uma bacia em um dia.
- 27 arquivos convertidos (todos os publicados), de 2000 a 2026: 8.475 linhas no primeiro e 11.112 no último; 222.242 linhas no total. O arquivo do ano corrente cresce a cada atualização.

## Variáveis

Descrições do dicionário de dados do ONS (JSON publicado com o conjunto), adaptadas ao contrato de colunas. Os nomes do lake seguem o glossário do lake e vêm do contrato (`contratos/<dataset>.columns.toml`); a coluna 'Na fonte' mostra o nome da coluna no arquivo do ONS.

| Coluna no lake | Na fonte | Tipo | Descrição | Unidade / códigos | Período |
|---|---|---|---|---|---|
| `nome_bacia` | `nom_bacia` | texto | Nome curto da bacia hidro-energética. | — | 2000 a 2026 |
| `data_medicao` | `ena_data` | data | Dia observado da medida. | — | 2000 a 2026 |
| `energia_natural_afluente_bruta_mwmed` | `ena_bruta_bacia_mwmed` | número | Energia natural afluente (ENA) bruta, em MWmed. | MWmed | 2000 a 2026 |
| `percentual_energia_natural_afluente_bruta_mlt` | `ena_bruta_bacia_percentualmlt` | número | ENA bruta, em percentual da média de longo termo (MLT). | % da MLT | 2000 a 2026 |
| `energia_natural_afluente_armazenavel_mwmed` | `ena_armazenavel_bacia_mwmed` | número | ENA armazenável, em MWmed. | MWmed | 2000 a 2026 |
| `percentual_energia_natural_afluente_armazenavel_mlt` | `ena_armazenavel_bacia_percentualmlt` | número | ENA armazenável, em percentual da média de longo termo (MLT). | % da MLT | 2000 a 2026 |

## No lake

- Dataset `ons/ena-diario-por-bacia`, particionado por `ano`; um Parquet por arquivo de origem.
- Os nomes e os tipos das colunas vêm do contrato de colunas do fetcher (`contratos/ena-diario-por-bacia.columns.toml`), que guarda também o nome de cada coluna no arquivo do ONS (`nome_na_fonte`). O conversor lê o Parquet ou o CSV (`;`, UTF-8 ou ISO-8859-1; o CSV todo como texto) e grava o Parquet tipado, igual em todos os anos: números como `double` (ou `decimal(18,2)` nos preços), datas como `date`, instantes como `timestamp` sem fuso (horário de Brasília) e códigos como texto. Os números que o ONS publica como texto (oito casas decimais, zero como `0E-8`) e o texto vazio nas colunas numéricas (nulo) passam pelo mesmo contrato. Uma coluna nova no arquivo do ONS faz a conversão falhar, com o nome da coluna, até o contrato a declarar.
- Nomes anteriores (lake gerado antes do contrato de colunas; reconstruir a fonte, não reconverter por cima): `nom_bacia` → `nome_bacia`; `ena_data` → `data_medicao`; `ena_bruta_bacia_mwmed` → `energia_natural_afluente_bruta_mwmed`; `ena_bruta_bacia_percentualmlt` → `percentual_energia_natural_afluente_bruta_mlt`; `ena_armazenavel_bacia_mwmed` → `energia_natural_afluente_armazenavel_mwmed`; `ena_armazenavel_bacia_percentualmlt` → `percentual_energia_natural_afluente_armazenavel_mlt`.
- A partição vem do nome do arquivo (`ENA_DIARIO_BACIAS_AAAA`) e não é uma coluna do Parquet.
- O texto é gravado sem espaços nas pontas (o bruto preserva o original); o texto que fica vazio depois de aparar vira nulo.

## Cuidados de uso

- **Cada arquivo é a série do período, com o ano corrente em atualização.** O ONS reenvia o arquivo do ano (ou do mês) corrente e avisa que os dados passam por consistência; valores já publicados podem mudar. Reconverta depois de cada atualização antes de fechar um período.
- A descrição oficial das colunas `*_mwmed` diz 'MWmês'; o nome da coluna e o conjunto de ENA por reservatório usam MWmed.
- `data_medicao` é `date`: o ONS publica o dia como texto `AAAA-MM-DD` e o contrato o converte.

## Exemplos

ENA bruta (percentual da MLT) por bacia no último dia publicado.

```python
import duckdb

duckdb.sql("""
    SELECT nome_bacia, data_medicao, percentual_energia_natural_afluente_bruta_mlt
    FROM read_parquet('lake/ons/ena-diario-por-bacia/**/*.parquet', hive_partitioning = true, union_by_name = true)
    WHERE ano = 2026 AND data_medicao = (SELECT max(data_medicao) FROM read_parquet('lake/ons/ena-diario-por-bacia/**/*.parquet', hive_partitioning = true, union_by_name = true) WHERE ano = 2026)
    ORDER BY 3 DESC
""").show()
```

## Referências

- Conjunto no portal de dados abertos do ONS: https://dados.ons.org.br/dataset/ena-diario-por-bacia
- Dicionário de dados (PDF): https://ons-aws-prod-opendata.s3.amazonaws.com/dataset/ena_bacia_di/DicionarioDados_EnaPorBacia.pdf
- Programa de dados abertos da AWS com o catálogo do ONS: https://registry.opendata.aws/ons-opendata-portal/
