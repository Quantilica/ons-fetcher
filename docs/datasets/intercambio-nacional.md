---
dataset:
  id: intercambio-nacional
  fonte: ons
  titulo: "Intercâmbios Entre Subsistemas (ONS)"
  resumo: "Intercâmbio de energia entre subsistemas em base horária, em MWmed: a soma do fluxo de potência ativa nas linhas de transmissão de fronteira entre dois subsistemas."
  orgao: Operador Nacional do Sistema Elétrico (ONS)
  pagina_oficial: https://dados.ons.org.br/dataset/intercambio-nacional
  licenca: "Creative Commons Atribuição (CC BY), conforme o portal de dados abertos do ONS: https://dados.ons.org.br/dataset/intercambio-nacional"
  periodicidade: "diária (o ONS atualiza duas vezes ao dia)"
  cobertura: {inicio: 2000, fim: em-curso}
  unidade: "o intercâmbio de um par de subsistemas (origem e destino) em uma hora"
  granularidade: {espacial: "par de subsistemas", temporal: "horária"}
  formato_bruto: "arquivos Parquet (ou CSV com ponto e vírgula, quando não há Parquet) no bucket público S3 do ONS, um por ano"
  lake: {estado: convertido, particoes: [ano], chave: [ano, sigla_subsistema_origem, sigla_subsistema_destino, data_hora_inicio_periodo], colunas: 7}
  unidades_de_medida:
    intercambio_verificado_mwmed: "MWmed"
    intercambio_programado_mwmed: "MWmed"
  dados_pessoais: nenhum
  eras:
    - {desde: 2023, mudanca: "formato do arquivo: só CSV até 2022 e Parquet desde 2023; o lake grava `data_hora_inicio_periodo` como `timestamp` nos dois"}
  revisado_em: 2026-12-25
  versao_fetcher: 0.8.0
---

# Intercâmbios Entre Subsistemas

## Resumo

Intercâmbio de energia entre subsistemas em base horária, em MWmed: a soma do fluxo de potência ativa nas linhas de transmissão de fronteira entre dois subsistemas.

## Ficha técnica

<!-- gerado:ficha -->

| Campo | Valor |
|---|---|
| Dataset | `ons/intercambio-nacional` |
| Órgão | Operador Nacional do Sistema Elétrico (ONS) |
| Página oficial | https://dados.ons.org.br/dataset/intercambio-nacional |
| Licença | Creative Commons Atribuição (CC BY), conforme o portal de dados abertos do ONS: https://dados.ons.org.br/dataset/intercambio-nacional |
| Periodicidade | diária (o ONS atualiza duas vezes ao dia) |
| Cobertura | 2000 a em-curso |
| Unidade (uma linha) | o intercâmbio de um par de subsistemas (origem e destino) em uma hora |
| Granularidade | espacial: par de subsistemas; temporal: horária |
| Formato bruto | arquivos Parquet (ou CSV com ponto e vírgula, quando não há Parquet) no bucket público S3 do ONS, um por ano |
| Estado no lake | convertido |
| Partições | `ano` |
| Chave | `ano`, `sigla_subsistema_origem`, `sigla_subsistema_destino`, `data_hora_inicio_periodo` |
| Colunas | 7 |
| Unidades de medida | `intercambio_verificado_mwmed`: MWmed; `intercambio_programado_mwmed`: MWmed |
| Dados pessoais | nenhum |
| Eras | 2023: formato do arquivo: só CSV até 2022 e Parquet desde 2023; o lake grava `data_hora_inicio_periodo` como `timestamp` nos dois |
| Revisado em | 2026-12-25 |
| Versão do fetcher | 0.8.0 |

## Origem e coleta

- Fonte: Portal de Dados Abertos do ONS (conjunto `intercambio-nacional`, https://dados.ons.org.br/dataset/intercambio-nacional). Os arquivos ficam no bucket público S3 do ONS, em `dataset/intercambio_nacional_ho/`.
- O ONS publica um arquivo por ano com o prefixo `INTERCAMBIO_NACIONAL` (`INTERCAMBIO_NACIONAL_AAAA.parquet`), cada um também em CSV e em XLSX. Listagem do bucket em 2026-11-15: 4 arquivos Parquet e 27 CSV, de 2000 a 2026.
- **Só há Parquet para parte dos anos**: o fetcher escolhe o melhor formato de cada período (Parquet, depois CSV, ZIP e XLSX); os anos sem Parquet vêm do CSV.
- No bruto, o arquivo fica em `intercambio/intercambio-nacional_AAAA@AAAAMMDD.<extensão>`; o carimbo é a data do `Last-Modified` do objeto no bucket e o lake converte a versão mais recente.
- O dicionário de dados do ONS (PDF e JSON) fica no mesmo diretório e o fetcher não o baixa; as descrições da seção Variáveis vêm do JSON do dicionário, conferidas contra os valores observados.

## Conteúdo

- Unidade de análise: o intercâmbio de um par de subsistemas (origem e destino) em uma hora.
- 27 arquivos convertidos (todos os publicados), de 2000 a 2026: 26.349 linhas no primeiro e 30.528 no último; 914.759 linhas no total. O arquivo do ano corrente cresce a cada atualização.
- Mudanças de tipo entre arquivos (conferidas nos Parquet convertidos):
    - 2023: `data_hora_inicio_periodo`: texto até 2022, data e hora desde 2023.

## Variáveis

Descrições do dicionário de dados do ONS (JSON publicado com o conjunto), adaptadas ao contrato de colunas. Os nomes do lake seguem o glossário do lake e vêm do contrato (`contratos/<dataset>.columns.toml`); a coluna 'Na fonte' mostra o nome da coluna no arquivo do ONS.

| Coluna no lake | Na fonte | Tipo | Descrição | Unidade / códigos | Período |
|---|---|---|---|---|---|
| `data_hora_inicio_periodo` | `din_instante` | data e hora | Início do período de agregação (uma hora) do intercâmbio. O ONS não informa fuso: o valor é o horário de Brasília (UTC-3) da fonte, gravado sem fuso e sem conversão. | — | 2000 a 2026 |
| `sigla_subsistema_origem` | `id_subsistema_origem` | texto | Sigla do subsistema do Sistema Interligado Nacional (SIN): N (Norte), NE (Nordeste), S (Sul) e SE (Sudeste/Centro-Oeste). Em parte dos arquivos a fonte completa a sigla de uma letra com um espaço no fim (`N `); o lake a grava sem espaços nas pontas (`N`). | — | 2000 a 2026 |
| `nome_subsistema_origem` | `nom_subsistema_origem` | texto | Nome do subsistema do SIN, como o ONS publica (origem). A caixa varia entre arquivos (`NORDESTE`, `Nordeste`); o espaço no fim que a fonte traz em parte deles (`NORDESTE       `) não vai para o lake. | — | 2000 a 2026 |
| `sigla_subsistema_destino` | `id_subsistema_destino` | texto | Sigla do subsistema do Sistema Interligado Nacional (SIN): N (Norte), NE (Nordeste), S (Sul) e SE (Sudeste/Centro-Oeste). Em parte dos arquivos a fonte completa a sigla de uma letra com um espaço no fim (`N `); o lake a grava sem espaços nas pontas (`N`). | — | 2000 a 2026 |
| `nome_subsistema_destino` | `nom_subsistema_destino` | texto | Nome do subsistema do SIN, como o ONS publica (destino). A caixa varia entre arquivos (`NORDESTE`, `Nordeste`); o espaço no fim que a fonte traz em parte deles (`NORDESTE       `) não vai para o lake. | — | 2000 a 2026 |
| `intercambio_verificado_mwmed` | `val_intercambiomwmed` | número | Intercâmbio verificado na hora, em MWmed: soma do fluxo de potência ativa nas linhas de transmissão de fronteira entre os dois subsistemas. | MWmed | 2000 a 2026 |
| `intercambio_programado_mwmed` | `val_intercambioprogmwmed` | número | Intercâmbio programado na hora, em MWmed. O ONS passou a publicá-lo em 2026; antes, nulo. | MWmed | 2026 |

## No lake

- Dataset `ons/intercambio-nacional`, particionado por `ano`; um Parquet por arquivo de origem.
- Os nomes e os tipos das colunas vêm do contrato de colunas do fetcher (`contratos/intercambio-nacional.columns.toml`), que guarda também o nome de cada coluna no arquivo do ONS (`nome_na_fonte`). O conversor lê o Parquet ou o CSV (`;`, UTF-8 ou ISO-8859-1; o CSV todo como texto) e grava o Parquet tipado, igual em todos os anos: números como `double` (ou `decimal(18,2)` nos preços), datas como `date`, instantes como `timestamp` sem fuso (horário de Brasília) e códigos como texto. Os números que o ONS publica como texto (oito casas decimais, zero como `0E-8`) e o texto vazio nas colunas numéricas (nulo) passam pelo mesmo contrato. Uma coluna nova no arquivo do ONS faz a conversão falhar, com o nome da coluna, até o contrato a declarar.
- Nomes anteriores (lake gerado antes do contrato de colunas; reconstruir a fonte, não reconverter por cima): `din_instante` → `data_hora_inicio_periodo`; `id_subsistema_origem` → `sigla_subsistema_origem`; `nom_subsistema_origem` → `nome_subsistema_origem`; `id_subsistema_destino` → `sigla_subsistema_destino`; `nom_subsistema_destino` → `nome_subsistema_destino`; `val_intercambiomwmed` → `intercambio_verificado_mwmed`; `val_intercambioprogmwmed` → `intercambio_programado_mwmed`.
- A partição vem do nome do arquivo (`INTERCAMBIO_NACIONAL_AAAA`) e não é uma coluna do Parquet.
- O texto é gravado sem espaços nas pontas (o bruto preserva o original); o texto que fica vazio depois de aparar vira nulo.

## Cuidados de uso

- **Cada arquivo é a série do período, com o ano corrente em atualização.** O ONS reenvia o arquivo do ano (ou do mês) corrente e avisa que os dados passam por consistência; valores já publicados podem mudar. Reconverta depois de cada atualização antes de fechar um período.
- **Formatos mistos.** De 2000 a 2022 o ONS só publica CSV, com ponto decimal; desde 2023 há Parquet. O contrato dá o mesmo tipo às duas eras (`data_hora_inicio_periodo` é `timestamp` e as medidas são `double`), então não é preciso `CAST` nos arquivos antigos.
- O valor é negativo quando o fluxo vai no sentido contrário ao par origem e destino da linha (nas amostras conferidas há pares com sinal negativo).
- **Espaços nas pontas do texto.** O bruto traz valores preenchidos com espaços em: `nome_subsistema_origem` (30.528 linhas); `nome_subsistema_destino` (30.528 linhas). O lake os grava sem espaços nas pontas; não é preciso aplicar `trim`.

## Exemplos

Intercâmbio líquido médio entre pares de subsistemas em 2026, em MWmed.

```python
import duckdb

duckdb.sql("""
    SELECT sigla_subsistema_origem, sigla_subsistema_destino, round(avg(intercambio_verificado_mwmed), 0) AS mwmed
    FROM read_parquet('lake/ons/intercambio-nacional/**/*.parquet', hive_partitioning = true, union_by_name = true)
    WHERE ano = 2026
    GROUP BY 1, 2
    ORDER BY 1, 2
""").show()
```

## Referências

- Conjunto no portal de dados abertos do ONS: https://dados.ons.org.br/dataset/intercambio-nacional
- Dicionário de dados (PDF): https://ons-aws-prod-opendata.s3.amazonaws.com/dataset/intercambio_nacional_ho/DicionarioDados_Intercambio_Nacional.pdf
- Programa de dados abertos da AWS com o catálogo do ONS: https://registry.opendata.aws/ons-opendata-portal/
