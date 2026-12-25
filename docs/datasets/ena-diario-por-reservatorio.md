---
dataset:
  id: ena-diario-por-reservatorio
  fonte: ons
  titulo: "ENA Diário por Reservatório (ONS)"
  resumo: "Energia natural afluente (ENA) diária por reservatório, bruta, armazenável e por queda, com a média de longo termo (MLT)."
  orgao: Operador Nacional do Sistema Elétrico (ONS)
  pagina_oficial: https://dados.ons.org.br/dataset/ena-diario-por-reservatorio
  licenca: "Creative Commons Atribuição (CC BY), conforme o portal de dados abertos do ONS: https://dados.ons.org.br/dataset/ena-diario-por-reservatorio"
  periodicidade: "diária (o ONS atualiza duas vezes ao dia)"
  cobertura: {inicio: 2000, fim: em-curso}
  unidade: "a ENA de um reservatório em um dia"
  granularidade: {espacial: "reservatório", temporal: "diária"}
  formato_bruto: "arquivos Parquet (ou CSV com ponto e vírgula, quando não há Parquet) no bucket público S3 do ONS, um por ano"
  lake: {estado: convertido, particoes: [ano], chave: [ano, codigo_reservatorio_planejamento, nome_reservatorio, data_medicao], colunas: 14}
  unidades_de_medida:
    energia_natural_afluente_bruta_mwmed: "MWmed"
    percentual_energia_natural_afluente_bruta_mlt: "% da MLT"
    energia_natural_afluente_armazenavel_mwmed: "MWmed"
    percentual_energia_natural_afluente_armazenavel_mlt: "% da MLT"
    energia_natural_afluente_queda_bruta_mwmed: "MWmed"
    energia_natural_afluente_media_longo_termo_mwmed: "MWmed"
  dados_pessoais: nenhum
  eras: []
  revisado_em: 2026-11-15
  versao_fetcher: 0.3.0
---

# ENA Diário por Reservatório

## Resumo

Energia natural afluente (ENA) diária por reservatório, bruta, armazenável e por queda, com a média de longo termo (MLT). A energia natural afluente (ENA) bruta é a energia produzível pela usina, calculada pelo produto das vazões naturais pelas produtividades a 65% dos volumes úteis; a ENA armazenável desconta as vazões vertidas.

## Ficha técnica

<!-- gerado:ficha -->

| Campo | Valor |
|---|---|
| Dataset | `ons/ena-diario-por-reservatorio` |
| Órgão | Operador Nacional do Sistema Elétrico (ONS) |
| Página oficial | https://dados.ons.org.br/dataset/ena-diario-por-reservatorio |
| Licença | Creative Commons Atribuição (CC BY), conforme o portal de dados abertos do ONS: https://dados.ons.org.br/dataset/ena-diario-por-reservatorio |
| Periodicidade | diária (o ONS atualiza duas vezes ao dia) |
| Cobertura | 2000 a em-curso |
| Unidade (uma linha) | a ENA de um reservatório em um dia |
| Granularidade | espacial: reservatório; temporal: diária |
| Formato bruto | arquivos Parquet (ou CSV com ponto e vírgula, quando não há Parquet) no bucket público S3 do ONS, um por ano |
| Estado no lake | convertido |
| Partições | `ano` |
| Chave | `ano`, `codigo_reservatorio_planejamento`, `nome_reservatorio`, `data_medicao` |
| Colunas | 14 |
| Unidades de medida | `energia_natural_afluente_bruta_mwmed`: MWmed; `percentual_energia_natural_afluente_bruta_mlt`: % da MLT; `energia_natural_afluente_armazenavel_mwmed`: MWmed; `percentual_energia_natural_afluente_armazenavel_mlt`: % da MLT; `energia_natural_afluente_queda_bruta_mwmed`: MWmed; `energia_natural_afluente_media_longo_termo_mwmed`: MWmed; `codigo_reservatorio_planejamento`: código (sem unidade) |
| Dados pessoais | nenhum |
| Eras | nenhuma |
| Revisado em | 2026-11-15 |
| Versão do fetcher | 0.3.0 |

## Origem e coleta

- Fonte: Portal de Dados Abertos do ONS (conjunto `ena-diario-por-reservatorio`, https://dados.ons.org.br/dataset/ena-diario-por-reservatorio). Os arquivos ficam no bucket público S3 do ONS, em `dataset/ena_reservatorio_di/`.
- O ONS publica um arquivo por ano com o prefixo `ENA_DIARIO_RESERVATORIOS` (`ENA_DIARIO_RESERVATORIOS_AAAA.parquet`), cada um também em CSV e em XLSX. Listagem do bucket em 2026-11-15: 27 arquivos Parquet e 27 CSV, de 2000 a 2026.
- No bruto, o arquivo fica em `hidrologia/ena-diario-por-reservatorio_AAAA@AAAAMMDD.<extensão>`; o carimbo é a data do `Last-Modified` do objeto no bucket e o lake converte a versão mais recente.
- O dicionário de dados do ONS (PDF e JSON) fica no mesmo diretório e o fetcher não o baixa; as descrições da seção Variáveis vêm do JSON do dicionário, conferidas contra os valores observados.

## Conteúdo

- Unidade de análise: a ENA de um reservatório em um dia.
- 27 arquivos convertidos (todos os publicados), de 2000 a 2026: 55.980 linhas no primeiro e 49.135 no último; 1.511.617 linhas no total. O arquivo do ano corrente cresce a cada atualização.

## Variáveis

Descrições do dicionário de dados do ONS (JSON publicado com o conjunto), adaptadas ao contrato de colunas. Os nomes do lake seguem o glossário do lake e vêm do contrato (`contratos/<dataset>.columns.toml`); a coluna 'Na fonte' mostra o nome da coluna no arquivo do ONS.

| Coluna no lake | Na fonte | Tipo | Descrição | Unidade / códigos | Período |
|---|---|---|---|---|---|
| `nome_reservatorio` | `nom_reservatorio` | texto | Nome do reservatório. | — | 2000 a 2026 |
| `codigo_reservatorio_planejamento` | `cod_resplanejamento` | texto | Código do reservatório nos modelos de planejamento; texto, não número. | — | 2000 a 2026 |
| `tipo_reservatorio` | `tip_reservatorio` | texto | Tipo do reservatório (`Fio dagua` ou `Reservatório com Usina`). | — | 2000 a 2026 |
| `nome_bacia` | `nom_bacia` | texto | Nome da bacia. | — | 2000 a 2026 |
| `nome_ree` | `nom_ree` | texto | Nome do reservatório equivalente de energia (REE); nulo quando o reservatório não pertence a um REE. | — | 2000 a 2026 |
| `sigla_subsistema` | `id_subsistema` | texto | Sigla do subsistema do Sistema Interligado Nacional (SIN): N (Norte), NE (Nordeste), S (Sul) e SE (Sudeste/Centro-Oeste). Em parte dos arquivos a fonte completa a sigla de uma letra com um espaço no fim (`N `); o lake a grava sem espaços nas pontas (`N`). | — | 2000 a 2026 |
| `nome_subsistema` | `nom_subsistema` | texto | Nome do subsistema do SIN, como o ONS publica. A caixa varia entre arquivos (`NORDESTE`, `Nordeste`); o espaço no fim que a fonte traz em parte deles (`NORDESTE       `) não vai para o lake. | — | 2000 a 2026 |
| `data_medicao` | `ena_data` | data | Dia observado da medida. | — | 2000 a 2026 |
| `energia_natural_afluente_bruta_mwmed` | `ena_bruta_res_mwmed` | número | Energia natural afluente (ENA) bruta, em MWmed. | MWmed | 2000 a 2026 |
| `percentual_energia_natural_afluente_bruta_mlt` | `ena_bruta_res_percentualmlt` | número | ENA bruta, em percentual da média de longo termo (MLT). | % da MLT | 2000 a 2026 |
| `energia_natural_afluente_armazenavel_mwmed` | `ena_armazenavel_res_mwmed` | número | ENA armazenável, em MWmed. | MWmed | 2000 a 2026 |
| `percentual_energia_natural_afluente_armazenavel_mlt` | `ena_armazenavel_res_percentualmlt` | número | ENA armazenável, em percentual da média de longo termo (MLT). | % da MLT | 2000 a 2026 |
| `energia_natural_afluente_queda_bruta_mwmed` | `ena_queda_bruta` | número | ENA por queda bruta, em MWmed. | MWmed | 2000 a 2026 |
| `energia_natural_afluente_media_longo_termo_mwmed` | `mlt_ena` | número | Média de longo termo (MLT) da ENA do reservatório, em MWmed. | MWmed | 2000 a 2026 |

## No lake

- Dataset `ons/ena-diario-por-reservatorio`, particionado por `ano`; um Parquet por arquivo de origem.
- Os nomes e os tipos das colunas vêm do contrato de colunas do fetcher (`contratos/ena-diario-por-reservatorio.columns.toml`), que guarda também o nome de cada coluna no arquivo do ONS (`nome_na_fonte`). O conversor lê o Parquet ou o CSV (`;`, UTF-8 ou ISO-8859-1; o CSV todo como texto) e grava o Parquet tipado, igual em todos os anos: números como `double` (ou `decimal(18,2)` nos preços), datas como `date`, instantes como `timestamp` sem fuso (horário de Brasília) e códigos como texto. Os números que o ONS publica como texto (oito casas decimais, zero como `0E-8`) e o texto vazio nas colunas numéricas (nulo) passam pelo mesmo contrato. Uma coluna nova no arquivo do ONS faz a conversão falhar, com o nome da coluna, até o contrato a declarar.
- Nomes anteriores (lake gerado antes do contrato de colunas; reconstruir a fonte, não reconverter por cima): `nom_reservatorio` → `nome_reservatorio`; `cod_resplanejamento` → `codigo_reservatorio_planejamento`; `tip_reservatorio` → `tipo_reservatorio`; `nom_bacia` → `nome_bacia`; `nom_ree` → `nome_ree`; `id_subsistema` → `sigla_subsistema`; `nom_subsistema` → `nome_subsistema`; `ena_data` → `data_medicao`; `ena_bruta_res_mwmed` → `energia_natural_afluente_bruta_mwmed`; `ena_bruta_res_percentualmlt` → `percentual_energia_natural_afluente_bruta_mlt`; `ena_armazenavel_res_mwmed` → `energia_natural_afluente_armazenavel_mwmed`; `ena_armazenavel_res_percentualmlt` → `percentual_energia_natural_afluente_armazenavel_mlt`; `ena_queda_bruta` → `energia_natural_afluente_queda_bruta_mwmed`; `mlt_ena` → `energia_natural_afluente_media_longo_termo_mwmed`.
- A partição vem do nome do arquivo (`ENA_DIARIO_RESERVATORIOS_AAAA`) e não é uma coluna do Parquet.
- O texto é gravado sem espaços nas pontas (o bruto preserva o original); o texto que fica vazio depois de aparar vira nulo.

## Cuidados de uso

- **Cada arquivo é a série do período, com o ano corrente em atualização.** O ONS reenvia o arquivo do ano (ou do mês) corrente e avisa que os dados passam por consistência; valores já publicados podem mudar. Reconverta depois de cada atualização antes de fechar um período.
- `codigo_reservatorio_planejamento` sozinho não identifica o reservatório (o mesmo código aparece com nomes diferentes); use o nome junto. Em 2025 há uma repetição mesmo com o nome.
- `data_medicao` é `date`: o ONS publica o dia como texto `AAAA-MM-DD` e o contrato o converte.

## Exemplos

Reservatórios com maior ENA bruta no último dia publicado.

```python
import duckdb

duckdb.sql("""
    SELECT nome_reservatorio, nome_ree, energia_natural_afluente_bruta_mwmed
    FROM read_parquet('lake/ons/ena-diario-por-reservatorio/**/*.parquet', hive_partitioning = true, union_by_name = true)
    WHERE ano = 2026 AND data_medicao = (SELECT max(data_medicao) FROM read_parquet('lake/ons/ena-diario-por-reservatorio/**/*.parquet', hive_partitioning = true, union_by_name = true) WHERE ano = 2026)
    ORDER BY 3 DESC
    LIMIT 10
""").show()
```

## Referências

- Conjunto no portal de dados abertos do ONS: https://dados.ons.org.br/dataset/ena-diario-por-reservatorio
- Dicionário de dados (PDF): https://ons-aws-prod-opendata.s3.amazonaws.com/dataset/ena_reservatorio_di/DicionarioDados_EnaPorReservatorio.pdf
- Programa de dados abertos da AWS com o catálogo do ONS: https://registry.opendata.aws/ons-opendata-portal/
