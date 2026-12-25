---
dataset:
  id: ear-diario-por-reservatorio
  fonte: ons
  titulo: "EAR Diário por Reservatório (ONS)"
  resumo: "Energia armazenada (EAR) diária por reservatório, separada entre o próprio subsistema e o subsistema à jusante, com a contribuição de cada reservatório para a EAR da bacia, do subsistema e do SIN."
  orgao: Operador Nacional do Sistema Elétrico (ONS)
  pagina_oficial: https://dados.ons.org.br/dataset/ear-diario-por-reservatorio
  licenca: "Creative Commons Atribuição (CC BY), conforme o portal de dados abertos do ONS: https://dados.ons.org.br/dataset/ear-diario-por-reservatorio"
  periodicidade: "diária (o ONS atualiza duas vezes ao dia)"
  cobertura: {inicio: 2000, fim: em-curso}
  unidade: "a EAR de um reservatório em um dia"
  granularidade: {espacial: "reservatório", temporal: "diária"}
  formato_bruto: "arquivos Parquet (ou CSV com ponto e vírgula, quando não há Parquet) no bucket público S3 do ONS, um por ano"
  lake: {estado: convertido, particoes: [ano], chave: [ano, codigo_reservatorio_planejamento, nome_reservatorio, data_medicao], colunas: 25}
  unidades_de_medida:
    energia_armazenada_subsistema_proprio_mwmes: "MWmês"
    energia_armazenada_subsistema_jusante_mwmes: "MWmês"
    energia_armazenada_maxima_subsistema_proprio_mwmes: "MWmês"
    energia_armazenada_maxima_subsistema_jusante_mwmes: "MWmês"
    percentual_energia_armazenada: "% da EAR máxima"
    energia_armazenada_total_mwmes: "MWmês"
    energia_armazenada_maxima_total_mwmes: "MWmês"
    contribuicao_energia_armazenada_bacia: "% (contribuição)"
    contribuicao_energia_armazenada_maxima_bacia: "% (contribuição)"
    contribuicao_energia_armazenada_subsistema: "% (contribuição)"
    contribuicao_energia_armazenada_maxima_subsistema: "% (contribuição)"
    contribuicao_energia_armazenada_subsistema_jusante: "% (contribuição)"
    contribuicao_energia_armazenada_maxima_subsistema_jusante: "% (contribuição)"
    contribuicao_energia_armazenada_sin: "% (contribuição)"
    contribuicao_energia_armazenada_maxima_sin: "% (contribuição)"
  dados_pessoais: nenhum
  eras: []
  revisado_em: 2026-11-15
  versao_fetcher: 0.3.0
---

# EAR Diário por Reservatório

## Resumo

Energia armazenada (EAR) diária por reservatório, separada entre o próprio subsistema e o subsistema à jusante, com a contribuição de cada reservatório para a EAR da bacia, do subsistema e do SIN. A energia armazenada (EAR) é a energia associada ao volume de água nos reservatórios que pode virar geração na própria usina e em todas as usinas à jusante na cascata; a EAR máxima é a capacidade de armazenamento com todos os reservatórios cheios.

## Ficha técnica

<!-- gerado:ficha -->

| Campo | Valor |
|---|---|
| Dataset | `ons/ear-diario-por-reservatorio` |
| Órgão | Operador Nacional do Sistema Elétrico (ONS) |
| Página oficial | https://dados.ons.org.br/dataset/ear-diario-por-reservatorio |
| Licença | Creative Commons Atribuição (CC BY), conforme o portal de dados abertos do ONS: https://dados.ons.org.br/dataset/ear-diario-por-reservatorio |
| Periodicidade | diária (o ONS atualiza duas vezes ao dia) |
| Cobertura | 2000 a em-curso |
| Unidade (uma linha) | a EAR de um reservatório em um dia |
| Granularidade | espacial: reservatório; temporal: diária |
| Formato bruto | arquivos Parquet (ou CSV com ponto e vírgula, quando não há Parquet) no bucket público S3 do ONS, um por ano |
| Estado no lake | convertido |
| Partições | `ano` |
| Chave | `ano`, `codigo_reservatorio_planejamento`, `nome_reservatorio`, `data_medicao` |
| Colunas | 25 |
| Unidades de medida | `energia_armazenada_subsistema_proprio_mwmes`: MWmês; `energia_armazenada_subsistema_jusante_mwmes`: MWmês; `energia_armazenada_maxima_subsistema_proprio_mwmes`: MWmês; `energia_armazenada_maxima_subsistema_jusante_mwmes`: MWmês; `percentual_energia_armazenada`: % da EAR máxima; `energia_armazenada_total_mwmes`: MWmês; `energia_armazenada_maxima_total_mwmes`: MWmês; `codigo_reservatorio_planejamento`: código (sem unidade); `contribuicao_energia_armazenada_bacia`: % (contribuição); `contribuicao_energia_armazenada_maxima_bacia`: % (contribuição); `contribuicao_energia_armazenada_subsistema`: % (contribuição); `contribuicao_energia_armazenada_maxima_subsistema`: % (contribuição); `contribuicao_energia_armazenada_subsistema_jusante`: % (contribuição); `contribuicao_energia_armazenada_maxima_subsistema_jusante`: % (contribuição); `contribuicao_energia_armazenada_sin`: % (contribuição); `contribuicao_energia_armazenada_maxima_sin`: % (contribuição) |
| Dados pessoais | nenhum |
| Eras | nenhuma |
| Revisado em | 2026-11-15 |
| Versão do fetcher | 0.3.0 |

## Origem e coleta

- Fonte: Portal de Dados Abertos do ONS (conjunto `ear-diario-por-reservatorio`, https://dados.ons.org.br/dataset/ear-diario-por-reservatorio). Os arquivos ficam no bucket público S3 do ONS, em `dataset/ear_reservatorio_di/`.
- O ONS publica um arquivo por ano com o prefixo `EAR_DIARIO_RESERVATORIOS` (`EAR_DIARIO_RESERVATORIOS_AAAA.parquet`), cada um também em CSV e em XLSX. Listagem do bucket em 2026-11-15: 27 arquivos Parquet e 27 CSV, de 2000 a 2026.
- No bruto, o arquivo fica em `hidrologia/ear-diario-por-reservatorio_AAAA@AAAAMMDD.<extensão>`; o carimbo é a data do `Last-Modified` do objeto no bucket e o lake converte a versão mais recente.
- O dicionário de dados do ONS (PDF e JSON) fica no mesmo diretório e o fetcher não o baixa; as descrições da seção Variáveis vêm do JSON do dicionário, conferidas contra os valores observados.

## Conteúdo

- Unidade de análise: a EAR de um reservatório em um dia.
- 27 arquivos convertidos (todos os publicados), de 2000 a 2026: 25.978 linhas no primeiro e 24.092 no último; 709.754 linhas no total. O arquivo do ano corrente cresce a cada atualização.

## Variáveis

Descrições do dicionário de dados do ONS (JSON publicado com o conjunto), adaptadas ao contrato de colunas. Os nomes do lake seguem o glossário do lake e vêm do contrato (`contratos/<dataset>.columns.toml`); a coluna 'Na fonte' mostra o nome da coluna no arquivo do ONS.

| Coluna no lake | Na fonte | Tipo | Descrição | Unidade / códigos | Período |
|---|---|---|---|---|---|
| `nome_reservatorio` | `nom_reservatorio` | texto | Nome do reservatório. | — | 2000 a 2026 |
| `codigo_reservatorio_planejamento` | `cod_resplanejamento` | texto | Código do reservatório nos modelos de planejamento; texto, não número. | — | 2000 a 2026 |
| `tipo_reservatorio` | `tip_reservatorio` | texto | Tipo do reservatório (`Reservatório com Usina` ou `Reservatório sem usina`). | — | 2000 a 2026 |
| `nome_bacia` | `nom_bacia` | texto | Nome da bacia. | — | 2000 a 2026 |
| `nome_ree` | `nom_ree` | texto | Nome do reservatório equivalente de energia (REE); nulo quando o reservatório não pertence a um REE. | — | 2000 a 2026 |
| `sigla_subsistema` | `id_subsistema` | texto | Sigla do subsistema do Sistema Interligado Nacional (SIN): N (Norte), NE (Nordeste), S (Sul) e SE (Sudeste/Centro-Oeste). Em parte dos arquivos a fonte completa a sigla de uma letra com um espaço no fim (`N `); o lake a grava sem espaços nas pontas (`N`). | — | 2000 a 2026 |
| `nome_subsistema` | `nom_subsistema` | texto | Nome do subsistema do SIN, como o ONS publica. A caixa varia entre arquivos (`NORDESTE`, `Nordeste`); o espaço no fim que a fonte traz em parte deles (`NORDESTE       `) não vai para o lake. | — | 2000 a 2026 |
| `sigla_subsistema_jusante` | `id_subsistema_jusante` | texto | Sigla do subsistema a jusante; nulo quando o reservatório não tem subsistema a jusante. | — | 2000 a 2026 |
| `nome_subsistema_jusante` | `nom_subsistema_jusante` | texto | Nome do subsistema a jusante; nulo quando não há. | — | 2000 a 2026 |
| `data_medicao` | `ear_data` | data | Dia observado da medida. | — | 2000 a 2026 |
| `energia_armazenada_subsistema_proprio_mwmes` | `ear_reservatorio_subsistema_proprio_mwmes` | número | Energia armazenada (EAR) do reservatório no próprio subsistema, em MWmês. | MWmês | 2000 a 2026 |
| `energia_armazenada_subsistema_jusante_mwmes` | `ear_reservatorio_subsistema_jusante_mwmes` | número | Energia armazenada (EAR) do reservatório no subsistema a jusante, em MWmês. | MWmês | 2000 a 2026 |
| `energia_armazenada_maxima_subsistema_proprio_mwmes` | `earmax_reservatorio_subsistema_proprio_mwmes` | número | EAR máxima do reservatório no próprio subsistema, em MWmês. | MWmês | 2000 a 2026 |
| `energia_armazenada_maxima_subsistema_jusante_mwmes` | `earmax_reservatorio_subsistema_jusante_mwmes` | número | EAR máxima do reservatório no subsistema a jusante, em MWmês. | MWmês | 2000 a 2026 |
| `percentual_energia_armazenada` | `ear_reservatorio_percentual` | número | Energia armazenada (EAR) do reservatório, em percentual da EAR máxima. | % da EAR máxima | 2000 a 2026 |
| `energia_armazenada_total_mwmes` | `ear_total_mwmes` | número | EAR total do reservatório (próprio subsistema mais subsistema a jusante), em MWmês. | MWmês | 2000 a 2026 |
| `energia_armazenada_maxima_total_mwmes` | `ear_maxima_total_mwmes` | número | EAR máxima total do reservatório (próprio subsistema mais subsistema a jusante), em MWmês. | MWmês | 2000 a 2026 |
| `contribuicao_energia_armazenada_bacia` | `val_contribearbacia` | número | Contribuição do reservatório para a EAR da bacia, como fração de 0 a 1 (o dicionário do ONS diz percentual, mas os valores somam 1 por dia no SIN e 1 por bacia). | fração (0 a 1) | 2000 a 2026 |
| `contribuicao_energia_armazenada_maxima_bacia` | `val_contribearmaxbacia` | número | Contribuição do reservatório para a EAR máxima da bacia, como fração de 0 a 1 (o dicionário do ONS diz percentual). | fração (0 a 1) | 2000 a 2026 |
| `contribuicao_energia_armazenada_subsistema` | `val_contribearsubsistema` | número | Contribuição do reservatório para a EAR do próprio subsistema, como fração de 0 a 1 (o dicionário do ONS diz percentual, mas os valores somam 1 por dia no SIN). | fração (0 a 1) | 2000 a 2026 |
| `contribuicao_energia_armazenada_maxima_subsistema` | `val_contribearmaxsubsistema` | número | Contribuição do reservatório para a EAR máxima do próprio subsistema, como fração de 0 a 1 (o dicionário do ONS diz percentual). | fração (0 a 1) | 2000 a 2026 |
| `contribuicao_energia_armazenada_subsistema_jusante` | `val_contribearsubsistemajusante` | número | Contribuição do reservatório para a EAR do subsistema a jusante, como fração de 0 a 1 (o dicionário do ONS diz percentual, mas os valores somam 1 por dia no SIN). | fração (0 a 1) | 2000 a 2026 |
| `contribuicao_energia_armazenada_maxima_subsistema_jusante` | `val_contribearmaxsubsistemajusante` | número | Contribuição do reservatório para a EAR máxima do subsistema a jusante, como fração de 0 a 1 (o dicionário do ONS diz percentual). | fração (0 a 1) | 2000 a 2026 |
| `contribuicao_energia_armazenada_sin` | `val_contribearsin` | número | Contribuição do reservatório para a EAR do SIN, como fração de 0 a 1 (o dicionário do ONS diz percentual, mas os valores somam 1 por dia no SIN). | fração (0 a 1) | 2000 a 2026 |
| `contribuicao_energia_armazenada_maxima_sin` | `val_contribearmaxsin` | número | Contribuição do reservatório para a EAR máxima do SIN, como fração de 0 a 1 (o dicionário do ONS diz percentual). | fração (0 a 1) | 2000 a 2026 |

## No lake

- Dataset `ons/ear-diario-por-reservatorio`, particionado por `ano`; um Parquet por arquivo de origem.
- Os nomes e os tipos das colunas vêm do contrato de colunas do fetcher (`contratos/ear-diario-por-reservatorio.columns.toml`), que guarda também o nome de cada coluna no arquivo do ONS (`nome_na_fonte`). O conversor lê o Parquet ou o CSV (`;`, UTF-8 ou ISO-8859-1; o CSV todo como texto) e grava o Parquet tipado, igual em todos os anos: números como `double` (ou `decimal(18,2)` nos preços), datas como `date`, instantes como `timestamp` sem fuso (horário de Brasília) e códigos como texto. Os números que o ONS publica como texto (oito casas decimais, zero como `0E-8`) e o texto vazio nas colunas numéricas (nulo) passam pelo mesmo contrato. Uma coluna nova no arquivo do ONS faz a conversão falhar, com o nome da coluna, até o contrato a declarar.
- Nomes anteriores (lake gerado antes do contrato de colunas; reconstruir a fonte, não reconverter por cima): `nom_reservatorio` → `nome_reservatorio`; `cod_resplanejamento` → `codigo_reservatorio_planejamento`; `tip_reservatorio` → `tipo_reservatorio`; `nom_bacia` → `nome_bacia`; `nom_ree` → `nome_ree`; `id_subsistema` → `sigla_subsistema`; `nom_subsistema` → `nome_subsistema`; `id_subsistema_jusante` → `sigla_subsistema_jusante`; `nom_subsistema_jusante` → `nome_subsistema_jusante`; `ear_data` → `data_medicao`; `ear_reservatorio_subsistema_proprio_mwmes` → `energia_armazenada_subsistema_proprio_mwmes`; `ear_reservatorio_subsistema_jusante_mwmes` → `energia_armazenada_subsistema_jusante_mwmes`; `earmax_reservatorio_subsistema_proprio_mwmes` → `energia_armazenada_maxima_subsistema_proprio_mwmes`; `earmax_reservatorio_subsistema_jusante_mwmes` → `energia_armazenada_maxima_subsistema_jusante_mwmes`; `ear_reservatorio_percentual` → `percentual_energia_armazenada`; `ear_total_mwmes` → `energia_armazenada_total_mwmes`; `ear_maxima_total_mwmes` → `energia_armazenada_maxima_total_mwmes`; `val_contribearbacia` → `contribuicao_energia_armazenada_bacia`; `val_contribearmaxbacia` → `contribuicao_energia_armazenada_maxima_bacia`; `val_contribearsubsistema` → `contribuicao_energia_armazenada_subsistema`; `val_contribearmaxsubsistema` → `contribuicao_energia_armazenada_maxima_subsistema`; `val_contribearsubsistemajusante` → `contribuicao_energia_armazenada_subsistema_jusante`; `val_contribearmaxsubsistemajusante` → `contribuicao_energia_armazenada_maxima_subsistema_jusante`; `val_contribearsin` → `contribuicao_energia_armazenada_sin`; `val_contribearmaxsin` → `contribuicao_energia_armazenada_maxima_sin`.
- A partição vem do nome do arquivo (`EAR_DIARIO_RESERVATORIOS_AAAA`) e não é uma coluna do Parquet.
- O texto é gravado sem espaços nas pontas (o bruto preserva o original); o texto que fica vazio depois de aparar vira nulo.

## Cuidados de uso

- **Cada arquivo é a série do período, com o ano corrente em atualização.** O ONS reenvia o arquivo do ano (ou do mês) corrente e avisa que os dados passam por consistência; valores já publicados podem mudar. Reconverta depois de cada atualização antes de fechar um período.
- `codigo_reservatorio_planejamento` sozinho não identifica o reservatório: o mesmo código aparece com nomes diferentes em 2024, 2025 e 2026 (730 repetições em 2025 em `codigo_reservatorio_planejamento` e `data_medicao`); use o nome junto.
- `data_medicao` é `date`: o ONS publica o dia como texto `AAAA-MM-DD` e o contrato o converte.

## Exemplos

Reservatórios com maior EAR percentual no último dia publicado.

```python
import duckdb

duckdb.sql("""
    SELECT nome_reservatorio, nome_ree, percentual_energia_armazenada
    FROM read_parquet('lake/ons/ear-diario-por-reservatorio/**/*.parquet', hive_partitioning = true, union_by_name = true)
    WHERE ano = 2026 AND data_medicao = (SELECT max(data_medicao) FROM read_parquet('lake/ons/ear-diario-por-reservatorio/**/*.parquet', hive_partitioning = true, union_by_name = true) WHERE ano = 2026)
    ORDER BY 3 DESC
    LIMIT 10
""").show()
```

## Referências

- Conjunto no portal de dados abertos do ONS: https://dados.ons.org.br/dataset/ear-diario-por-reservatorio
- Dicionário de dados (PDF): https://ons-aws-prod-opendata.s3.amazonaws.com/dataset/ear_reservatorio_di/DicionarioDados_EarPorReservatorio.pdf
- Programa de dados abertos da AWS com o catálogo do ONS: https://registry.opendata.aws/ons-opendata-portal/
