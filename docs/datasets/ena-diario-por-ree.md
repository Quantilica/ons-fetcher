---
dataset:
  id: ena-diario-por-ree
  fonte: ons
  titulo: "ENA Diário por REE - Reservatório Equivalente de Energia (ONS)"
  resumo: "Energia natural afluente (ENA) diária por reservatório equivalente de energia (REE), bruta e armazenável."
  orgao: Operador Nacional do Sistema Elétrico (ONS)
  pagina_oficial: https://dados.ons.org.br/dataset/ena-diario-por-ree-reservatorio-equivalente-de-energia
  licenca: "Creative Commons Atribuição (CC BY), conforme o portal de dados abertos do ONS: https://dados.ons.org.br/dataset/ena-diario-por-ree-reservatorio-equivalente-de-energia"
  periodicidade: "diária (o ONS atualiza duas vezes ao dia)"
  cobertura: {inicio: 2016, fim: em-curso}
  unidade: "a ENA de um REE em um dia"
  granularidade: {espacial: "reservatório equivalente de energia (REE)", temporal: "diária"}
  formato_bruto: "arquivos Parquet (ou CSV com ponto e vírgula, quando não há Parquet) no bucket público S3 do ONS, um por ano"
  lake: {estado: convertido, particoes: [ano], chave: [ano, nome_ree, data_medicao], colunas: 6}
  unidades_de_medida:
    energia_natural_afluente_bruta_mwmed: "MWmed"
    percentual_energia_natural_afluente_bruta_mlt: "% da MLT"
    energia_natural_afluente_armazenavel_mwmed: "MWmed"
    percentual_energia_natural_afluente_armazenavel_mlt: "% da MLT"
  dados_pessoais: nenhum
  eras: []
  revisado_em: 2026-12-25
  versao_fetcher: 0.8.0
---

# ENA Diário por REE - Reservatório Equivalente de Energia

## Resumo

Energia natural afluente (ENA) diária por reservatório equivalente de energia (REE), bruta e armazenável. A energia natural afluente (ENA) bruta é a energia produzível pela usina, calculada pelo produto das vazões naturais pelas produtividades a 65% dos volumes úteis; a ENA armazenável desconta as vazões vertidas.

## Ficha técnica

<!-- gerado:ficha -->

| Campo | Valor |
|---|---|
| Dataset | `ons/ena-diario-por-ree` |
| Órgão | Operador Nacional do Sistema Elétrico (ONS) |
| Página oficial | https://dados.ons.org.br/dataset/ena-diario-por-ree-reservatorio-equivalente-de-energia |
| Licença | Creative Commons Atribuição (CC BY), conforme o portal de dados abertos do ONS: https://dados.ons.org.br/dataset/ena-diario-por-ree-reservatorio-equivalente-de-energia |
| Periodicidade | diária (o ONS atualiza duas vezes ao dia) |
| Cobertura | 2016 a em-curso |
| Unidade (uma linha) | a ENA de um REE em um dia |
| Granularidade | espacial: reservatório equivalente de energia (REE); temporal: diária |
| Formato bruto | arquivos Parquet (ou CSV com ponto e vírgula, quando não há Parquet) no bucket público S3 do ONS, um por ano |
| Estado no lake | convertido |
| Partições | `ano` |
| Chave | `ano`, `nome_ree`, `data_medicao` |
| Colunas | 6 |
| Unidades de medida | `energia_natural_afluente_bruta_mwmed`: MWmed; `percentual_energia_natural_afluente_bruta_mlt`: % da MLT; `energia_natural_afluente_armazenavel_mwmed`: MWmed; `percentual_energia_natural_afluente_armazenavel_mlt`: % da MLT |
| Dados pessoais | nenhum |
| Eras | nenhuma |
| Revisado em | 2026-12-25 |
| Versão do fetcher | 0.8.0 |

## Origem e coleta

- Fonte: Portal de Dados Abertos do ONS (conjunto `ena-diario-por-ree-reservatorio-equivalente-de-energia`, https://dados.ons.org.br/dataset/ena-diario-por-ree-reservatorio-equivalente-de-energia). Os arquivos ficam no bucket público S3 do ONS, em `dataset/ena_ree_di/`.
- O ONS publica um arquivo por ano com o prefixo `ENA_DIARIO_REE` (`ENA_DIARIO_REE_AAAA.parquet`), cada um também em CSV e em XLSX. Listagem do bucket em 2026-11-15: 11 arquivos Parquet e 11 CSV, de 2016 a 2026.
- No bruto, o arquivo fica em `hidrologia/ena-diario-por-ree_AAAA@AAAAMMDD.<extensão>`; o carimbo é a data do `Last-Modified` do objeto no bucket e o lake converte a versão mais recente.
- O dicionário de dados do ONS (PDF e JSON) fica no mesmo diretório e o fetcher não o baixa; as descrições da seção Variáveis vêm do JSON do dicionário, conferidas contra os valores observados.

## Conteúdo

- Unidade de análise: a ENA de um REE em um dia.
- 11 arquivos convertidos (todos os publicados), de 2016 a 2026: 3.294 linhas no primeiro e 3.816 no último; 45.465 linhas no total. O arquivo do ano corrente cresce a cada atualização.

## Variáveis

Descrições do dicionário de dados do ONS (JSON publicado com o conjunto), adaptadas ao contrato de colunas. Os nomes do lake seguem o glossário do lake e vêm do contrato (`contratos/<dataset>.columns.toml`); a coluna 'Na fonte' mostra o nome da coluna no arquivo do ONS.

| Coluna no lake | Na fonte | Tipo | Descrição | Unidade / códigos | Período |
|---|---|---|---|---|---|
| `nome_ree` | `nom_reservatorioee` | texto | Nome do reservatório equivalente de energia (REE). | — | 2016 a 2026 |
| `data_medicao` | `ena_data` | data | Dia observado da medida. | — | 2016 a 2026 |
| `energia_natural_afluente_bruta_mwmed` | `ena_bruta_ree_mwmed` | número | Energia natural afluente (ENA) bruta, em MWmed. | MWmed | 2016 a 2026 |
| `percentual_energia_natural_afluente_bruta_mlt` | `ena_bruta_ree_percentualmlt` | número | ENA bruta, em percentual da média de longo termo (MLT). | % da MLT | 2016 a 2026 |
| `energia_natural_afluente_armazenavel_mwmed` | `ena_armazenavel_ree_mwmed` | número | ENA armazenável, em MWmed. | MWmed | 2016 a 2026 |
| `percentual_energia_natural_afluente_armazenavel_mlt` | `ena_armazenavel_ree_percentualmlt` | número | ENA armazenável, em percentual da média de longo termo (MLT). | % da MLT | 2016 a 2026 |

## No lake

- Dataset `ons/ena-diario-por-ree`, particionado por `ano`; um Parquet por arquivo de origem.
- Os nomes e os tipos das colunas vêm do contrato de colunas do fetcher (`contratos/ena-diario-por-ree.columns.toml`), que guarda também o nome de cada coluna no arquivo do ONS (`nome_na_fonte`). O conversor lê o Parquet ou o CSV (`;`, UTF-8 ou ISO-8859-1; o CSV todo como texto) e grava o Parquet tipado, igual em todos os anos: números como `double` (ou `decimal(18,2)` nos preços), datas como `date`, instantes como `timestamp` sem fuso (horário de Brasília) e códigos como texto. Os números que o ONS publica como texto (oito casas decimais, zero como `0E-8`) e o texto vazio nas colunas numéricas (nulo) passam pelo mesmo contrato. Uma coluna nova no arquivo do ONS faz a conversão falhar, com o nome da coluna, até o contrato a declarar.
- Nomes anteriores (lake gerado antes do contrato de colunas; reconstruir a fonte, não reconverter por cima): `nom_reservatorioee` → `nome_ree`; `ena_data` → `data_medicao`; `ena_bruta_ree_mwmed` → `energia_natural_afluente_bruta_mwmed`; `ena_bruta_ree_percentualmlt` → `percentual_energia_natural_afluente_bruta_mlt`; `ena_armazenavel_ree_mwmed` → `energia_natural_afluente_armazenavel_mwmed`; `ena_armazenavel_ree_percentualmlt` → `percentual_energia_natural_afluente_armazenavel_mlt`.
- A partição vem do nome do arquivo (`ENA_DIARIO_REE_AAAA`) e não é uma coluna do Parquet.
- O texto é gravado sem espaços nas pontas (o bruto preserva o original); o texto que fica vazio depois de aparar vira nulo.

## Cuidados de uso

- **Cada arquivo é a série do período, com o ano corrente em atualização.** O ONS reenvia o arquivo do ano (ou do mês) corrente e avisa que os dados passam por consistência; valores já publicados podem mudar. Reconverta depois de cada atualização antes de fechar um período.
- Os valores numéricos vêm como texto na origem (oito casas decimais; zero como `0E-8`); o contrato os converte para `double` e o zero vem como `0.0`.
- O arquivo do ONS chama a coluna do REE de `nom_reservatorioee` (o dicionário oficial escreve `nom_ree`); no lake ela é `nome_ree`.
- `data_medicao` é `date`: o ONS publica o dia como texto `AAAA-MM-DD` e o contrato o converte.

## Exemplos

ENA bruta (percentual da MLT) por REE no último dia publicado.

```python
import duckdb

duckdb.sql("""
    SELECT nome_ree, data_medicao, percentual_energia_natural_afluente_bruta_mlt AS ena_pct_mlt
    FROM read_parquet('lake/ons/ena-diario-por-ree/**/*.parquet', hive_partitioning = true, union_by_name = true)
    WHERE ano = 2026 AND data_medicao = (SELECT max(data_medicao) FROM read_parquet('lake/ons/ena-diario-por-ree/**/*.parquet', hive_partitioning = true, union_by_name = true) WHERE ano = 2026)
    ORDER BY 3 DESC
""").show()
```

## Referências

- Conjunto no portal de dados abertos do ONS: https://dados.ons.org.br/dataset/ena-diario-por-ree-reservatorio-equivalente-de-energia
- Dicionário de dados (PDF): https://ons-aws-prod-opendata.s3.amazonaws.com/dataset/ena_ree_di/DicionarioDados_EnaPorResEquivalente.pdf
- Programa de dados abertos da AWS com o catálogo do ONS: https://registry.opendata.aws/ons-opendata-portal/
