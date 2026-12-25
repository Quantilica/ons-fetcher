---
dataset:
  id: ena-diario-por-subsistema
  fonte: ons
  titulo: "ENA Diário por Subsistema (ONS)"
  resumo: "Energia natural afluente (ENA) diária por subsistema, bruta e armazenável, em MWmed e percentual da média de longo termo (MLT)."
  orgao: Operador Nacional do Sistema Elétrico (ONS)
  pagina_oficial: https://dados.ons.org.br/dataset/ena-diario-por-subsistema
  licenca: "Creative Commons Atribuição (CC BY), conforme o portal de dados abertos do ONS: https://dados.ons.org.br/dataset/ena-diario-por-subsistema"
  periodicidade: "diária (o ONS atualiza duas vezes ao dia)"
  cobertura: {inicio: 2000, fim: em-curso}
  unidade: "a ENA de um subsistema em um dia"
  granularidade: {espacial: "subsistema (Norte, Nordeste, Sul e Sudeste/Centro-Oeste)", temporal: "diária"}
  formato_bruto: "arquivos Parquet (ou CSV com ponto e vírgula, quando não há Parquet) no bucket público S3 do ONS, um por ano"
  lake: {estado: convertido, particoes: [ano], chave: [ano, sigla_subsistema, data_medicao], colunas: 7}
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

# ENA Diário por Subsistema

## Resumo

Energia natural afluente (ENA) diária por subsistema, bruta e armazenável, em MWmed e percentual da média de longo termo (MLT). A energia natural afluente (ENA) bruta é a energia produzível pela usina, calculada pelo produto das vazões naturais pelas produtividades a 65% dos volumes úteis; a ENA armazenável desconta as vazões vertidas.

## Ficha técnica

<!-- gerado:ficha -->

| Campo | Valor |
|---|---|
| Dataset | `ons/ena-diario-por-subsistema` |
| Órgão | Operador Nacional do Sistema Elétrico (ONS) |
| Página oficial | https://dados.ons.org.br/dataset/ena-diario-por-subsistema |
| Licença | Creative Commons Atribuição (CC BY), conforme o portal de dados abertos do ONS: https://dados.ons.org.br/dataset/ena-diario-por-subsistema |
| Periodicidade | diária (o ONS atualiza duas vezes ao dia) |
| Cobertura | 2000 a em-curso |
| Unidade (uma linha) | a ENA de um subsistema em um dia |
| Granularidade | espacial: subsistema (Norte, Nordeste, Sul e Sudeste/Centro-Oeste); temporal: diária |
| Formato bruto | arquivos Parquet (ou CSV com ponto e vírgula, quando não há Parquet) no bucket público S3 do ONS, um por ano |
| Estado no lake | convertido |
| Partições | `ano` |
| Chave | `ano`, `sigla_subsistema`, `data_medicao` |
| Colunas | 7 |
| Unidades de medida | `energia_natural_afluente_bruta_mwmed`: MWmed; `percentual_energia_natural_afluente_bruta_mlt`: % da MLT; `energia_natural_afluente_armazenavel_mwmed`: MWmed; `percentual_energia_natural_afluente_armazenavel_mlt`: % da MLT |
| Dados pessoais | nenhum |
| Eras | nenhuma |
| Revisado em | 2026-12-25 |
| Versão do fetcher | 0.8.0 |

## Origem e coleta

- Fonte: Portal de Dados Abertos do ONS (conjunto `ena-diario-por-subsistema`, https://dados.ons.org.br/dataset/ena-diario-por-subsistema). Os arquivos ficam no bucket público S3 do ONS, em `dataset/ena_subsistema_di/`.
- O ONS publica um arquivo por ano com o prefixo `ENA_DIARIO_SUBSISTEMA` (`ENA_DIARIO_SUBSISTEMA_AAAA.parquet`), cada um também em CSV e em XLSX. Listagem do bucket em 2026-11-15: 27 arquivos Parquet e 27 CSV, de 2000 a 2026.
- No bruto, o arquivo fica em `hidrologia/ena-diario-por-subsistema_AAAA@AAAAMMDD.<extensão>`; o carimbo é a data do `Last-Modified` do objeto no bucket e o lake converte a versão mais recente.
- O dicionário de dados do ONS (PDF e JSON) fica no mesmo diretório e o fetcher não o baixa; as descrições da seção Variáveis vêm do JSON do dicionário, conferidas contra os valores observados.

## Conteúdo

- Unidade de análise: a ENA de um subsistema em um dia.
- 27 arquivos convertidos (todos os publicados), de 2000 a 2026: 1.464 linhas no primeiro e 1.272 no último; 39.260 linhas no total. O arquivo do ano corrente cresce a cada atualização.

## Variáveis

Descrições do dicionário de dados do ONS (JSON publicado com o conjunto), adaptadas ao contrato de colunas. Os nomes do lake seguem o glossário do lake e vêm do contrato (`contratos/<dataset>.columns.toml`); a coluna 'Na fonte' mostra o nome da coluna no arquivo do ONS.

| Coluna no lake | Na fonte | Tipo | Descrição | Unidade / códigos | Período |
|---|---|---|---|---|---|
| `sigla_subsistema` | `id_subsistema` | texto | Sigla do subsistema do Sistema Interligado Nacional (SIN): N (Norte), NE (Nordeste), S (Sul) e SE (Sudeste/Centro-Oeste). Em parte dos arquivos a fonte completa a sigla de uma letra com um espaço no fim (`N `); o lake a grava sem espaços nas pontas (`N`). | — | 2000 a 2026 |
| `nome_subsistema` | `nom_subsistema` | texto | Nome do subsistema do SIN, como o ONS publica. A caixa varia entre arquivos (`NORDESTE`, `Nordeste`); o espaço no fim que a fonte traz em parte deles (`NORDESTE       `) não vai para o lake. | — | 2000 a 2026 |
| `data_medicao` | `ena_data` | data | Dia observado da medida. | — | 2000 a 2026 |
| `energia_natural_afluente_bruta_mwmed` | `ena_bruta_regiao_mwmed` | número | Energia natural afluente (ENA) bruta, em MWmed. | MWmed | 2000 a 2026 |
| `percentual_energia_natural_afluente_bruta_mlt` | `ena_bruta_regiao_percentualmlt` | número | ENA bruta, em percentual da média de longo termo (MLT). | % da MLT | 2000 a 2026 |
| `energia_natural_afluente_armazenavel_mwmed` | `ena_armazenavel_regiao_mwmed` | número | ENA armazenável, em MWmed. | MWmed | 2000 a 2026 |
| `percentual_energia_natural_afluente_armazenavel_mlt` | `ena_armazenavel_regiao_percentualmlt` | número | ENA armazenável, em percentual da média de longo termo (MLT). | % da MLT | 2000 a 2026 |

## No lake

- Dataset `ons/ena-diario-por-subsistema`, particionado por `ano`; um Parquet por arquivo de origem.
- Os nomes e os tipos das colunas vêm do contrato de colunas do fetcher (`contratos/ena-diario-por-subsistema.columns.toml`), que guarda também o nome de cada coluna no arquivo do ONS (`nome_na_fonte`). O conversor lê o Parquet ou o CSV (`;`, UTF-8 ou ISO-8859-1; o CSV todo como texto) e grava o Parquet tipado, igual em todos os anos: números como `double` (ou `decimal(18,2)` nos preços), datas como `date`, instantes como `timestamp` sem fuso (horário de Brasília) e códigos como texto. Os números que o ONS publica como texto (oito casas decimais, zero como `0E-8`) e o texto vazio nas colunas numéricas (nulo) passam pelo mesmo contrato. Uma coluna nova no arquivo do ONS faz a conversão falhar, com o nome da coluna, até o contrato a declarar.
- Nomes anteriores (lake gerado antes do contrato de colunas; reconstruir a fonte, não reconverter por cima): `id_subsistema` → `sigla_subsistema`; `nom_subsistema` → `nome_subsistema`; `ena_data` → `data_medicao`; `ena_bruta_regiao_mwmed` → `energia_natural_afluente_bruta_mwmed`; `ena_bruta_regiao_percentualmlt` → `percentual_energia_natural_afluente_bruta_mlt`; `ena_armazenavel_regiao_mwmed` → `energia_natural_afluente_armazenavel_mwmed`; `ena_armazenavel_regiao_percentualmlt` → `percentual_energia_natural_afluente_armazenavel_mlt`.
- A partição vem do nome do arquivo (`ENA_DIARIO_SUBSISTEMA_AAAA`) e não é uma coluna do Parquet.
- O texto é gravado sem espaços nas pontas (o bruto preserva o original); o texto que fica vazio depois de aparar vira nulo.

## Cuidados de uso

- **Cada arquivo é a série do período, com o ano corrente em atualização.** O ONS reenvia o arquivo do ano (ou do mês) corrente e avisa que os dados passam por consistência; valores já publicados podem mudar. Reconverta depois de cada atualização antes de fechar um período.
- `data_medicao` é `date`: o ONS publica o dia como texto `AAAA-MM-DD` e o contrato o converte.
- **Espaços nas pontas do texto.** O bruto traz valores preenchidos com espaços em: `sigla_subsistema` (19.630 linhas). O lake os grava sem espaços nas pontas; não é preciso aplicar `trim`.

## Exemplos

ENA bruta (percentual da MLT) por subsistema no último dia publicado.

```python
import duckdb

duckdb.sql("""
    SELECT sigla_subsistema, data_medicao, percentual_energia_natural_afluente_bruta_mlt
    FROM read_parquet('lake/ons/ena-diario-por-subsistema/**/*.parquet', hive_partitioning = true, union_by_name = true)
    WHERE ano = 2026 AND data_medicao = (SELECT max(data_medicao) FROM read_parquet('lake/ons/ena-diario-por-subsistema/**/*.parquet', hive_partitioning = true, union_by_name = true) WHERE ano = 2026)
    ORDER BY 1
""").show()
```

## Referências

- Conjunto no portal de dados abertos do ONS: https://dados.ons.org.br/dataset/ena-diario-por-subsistema
- Dicionário de dados (PDF): https://ons-aws-prod-opendata.s3.amazonaws.com/dataset/ena_subsistema_di/DicionarioDados_EnaPorSubsistema.pdf
- Programa de dados abertos da AWS com o catálogo do ONS: https://registry.opendata.aws/ons-opendata-portal/
