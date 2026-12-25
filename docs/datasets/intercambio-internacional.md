---
dataset:
  id: intercambio-internacional
  fonte: ons
  titulo: "Intercâmbio do SIN com Outros Países (ONS)"
  resumo: "Intercâmbio do SIN com outros países em base horária, em MWmed: a soma do fluxo de potência ativa nas conversoras de frequência de fronteira (Argentina, Uruguai e Paraguai)."
  orgao: Operador Nacional do Sistema Elétrico (ONS)
  pagina_oficial: https://dados.ons.org.br/dataset/intercambio-internacional
  licenca: "Creative Commons Atribuição (CC BY), conforme o portal de dados abertos do ONS: https://dados.ons.org.br/dataset/intercambio-internacional"
  periodicidade: "diária (o ONS atualiza duas vezes ao dia)"
  cobertura: {inicio: 2000, fim: em-curso}
  unidade: "o intercâmbio com um país em uma hora"
  granularidade: {espacial: "país de destino", temporal: "horária"}
  formato_bruto: "arquivos Parquet (ou CSV com ponto e vírgula, quando não há Parquet) no bucket público S3 do ONS, um por ano"
  lake: {estado: convertido, particoes: [ano], chave: [ano, nome_pais_destino, data_hora_inicio_periodo], colunas: 4}
  unidades_de_medida:
    intercambio_verificado_mwmed: "MWmed"
    intercambio_programado_mwmed: "MWmed"
  dados_pessoais: nenhum
  eras:
    - {desde: 2023, mudanca: "formato do arquivo: só CSV até 2022 e Parquet desde 2023; o lake grava `data_hora_inicio_periodo` como `timestamp` nos dois"}
  revisado_em: 2026-12-25
  versao_fetcher: 0.8.0
---

# Intercâmbio do SIN com Outros Países

## Resumo

Intercâmbio do SIN com outros países em base horária, em MWmed: a soma do fluxo de potência ativa nas conversoras de frequência de fronteira (Argentina, Uruguai e Paraguai).

## Ficha técnica

<!-- gerado:ficha -->

| Campo | Valor |
|---|---|
| Dataset | `ons/intercambio-internacional` |
| Órgão | Operador Nacional do Sistema Elétrico (ONS) |
| Página oficial | https://dados.ons.org.br/dataset/intercambio-internacional |
| Licença | Creative Commons Atribuição (CC BY), conforme o portal de dados abertos do ONS: https://dados.ons.org.br/dataset/intercambio-internacional |
| Periodicidade | diária (o ONS atualiza duas vezes ao dia) |
| Cobertura | 2000 a em-curso |
| Unidade (uma linha) | o intercâmbio com um país em uma hora |
| Granularidade | espacial: país de destino; temporal: horária |
| Formato bruto | arquivos Parquet (ou CSV com ponto e vírgula, quando não há Parquet) no bucket público S3 do ONS, um por ano |
| Estado no lake | convertido |
| Partições | `ano` |
| Chave | `ano`, `nome_pais_destino`, `data_hora_inicio_periodo` |
| Colunas | 4 |
| Unidades de medida | `intercambio_verificado_mwmed`: MWmed; `intercambio_programado_mwmed`: MWmed |
| Dados pessoais | nenhum |
| Eras | 2023: formato do arquivo: só CSV até 2022 e Parquet desde 2023; o lake grava `data_hora_inicio_periodo` como `timestamp` nos dois |
| Revisado em | 2026-12-25 |
| Versão do fetcher | 0.8.0 |

## Origem e coleta

- Fonte: Portal de Dados Abertos do ONS (conjunto `intercambio-internacional`, https://dados.ons.org.br/dataset/intercambio-internacional). Os arquivos ficam no bucket público S3 do ONS, em `dataset/intercambio_internacional_ho/`.
- O ONS publica um arquivo por ano com o prefixo `INTERCAMBIO_INTERNACIONAL` (`INTERCAMBIO_INTERNACIONAL_AAAA.parquet`), cada um também em CSV e em XLSX. Listagem do bucket em 2026-11-15: 4 arquivos Parquet e 27 CSV, de 2000 a 2026.
- **Só há Parquet para parte dos anos**: o fetcher escolhe o melhor formato de cada período (Parquet, depois CSV, ZIP e XLSX); os anos sem Parquet vêm do CSV.
- No bruto, o arquivo fica em `intercambio/intercambio-internacional_AAAA@AAAAMMDD.<extensão>`; o carimbo é a data do `Last-Modified` do objeto no bucket e o lake converte a versão mais recente.
- O dicionário de dados do ONS (PDF e JSON) fica no mesmo diretório e o fetcher não o baixa; as descrições da seção Variáveis vêm do JSON do dicionário, conferidas contra os valores observados.

## Conteúdo

- Unidade de análise: o intercâmbio com um país em uma hora.
- 27 arquivos convertidos (todos os publicados), de 2000 a 2026: 17.566 linhas no primeiro e 15.168 no último; 659.057 linhas no total. O arquivo do ano corrente cresce a cada atualização.
- Mudanças de tipo entre arquivos (conferidas nos Parquet convertidos):
    - 2023: `data_hora_inicio_periodo`: texto até 2022, data e hora desde 2023.

## Variáveis

Descrições do dicionário de dados do ONS (JSON publicado com o conjunto), adaptadas ao contrato de colunas. Os nomes do lake seguem o glossário do lake e vêm do contrato (`contratos/<dataset>.columns.toml`); a coluna 'Na fonte' mostra o nome da coluna no arquivo do ONS.

| Coluna no lake | Na fonte | Tipo | Descrição | Unidade / códigos | Período |
|---|---|---|---|---|---|
| `data_hora_inicio_periodo` | `din_instante` | data e hora | Início do período de agregação (uma hora) do intercâmbio. O ONS não informa fuso: o valor é o horário de Brasília (UTC-3) da fonte, gravado sem fuso e sem conversão. | — | 2000 a 2026 |
| `nome_pais_destino` | `nom_paisdestino` | texto | Nome do país de destino da energia (Argentina, Paraguai, Uruguai, Venezuela), como o ONS publica; a caixa varia entre arquivos; o espaço no fim que a fonte traz em parte deles não vai para o lake. | — | 2000 a 2026 |
| `intercambio_verificado_mwmed` | `val_intercambiomwmed` | número | Intercâmbio verificado na hora, em MWmed: soma do fluxo de potência ativa nas conversoras de frequência de fronteira entre os dois países. | MWmed | 2000 a 2026 |
| `intercambio_programado_mwmed` | `val_intercambioprogmwmed` | número | Intercâmbio programado na hora, em MWmed. O ONS passou a publicá-lo em 2026; antes, nulo. | MWmed | 2026 |

## No lake

- Dataset `ons/intercambio-internacional`, particionado por `ano`; um Parquet por arquivo de origem.
- Os nomes e os tipos das colunas vêm do contrato de colunas do fetcher (`contratos/intercambio-internacional.columns.toml`), que guarda também o nome de cada coluna no arquivo do ONS (`nome_na_fonte`). O conversor lê o Parquet ou o CSV (`;`, UTF-8 ou ISO-8859-1; o CSV todo como texto) e grava o Parquet tipado, igual em todos os anos: números como `double` (ou `decimal(18,2)` nos preços), datas como `date`, instantes como `timestamp` sem fuso (horário de Brasília) e códigos como texto. Os números que o ONS publica como texto (oito casas decimais, zero como `0E-8`) e o texto vazio nas colunas numéricas (nulo) passam pelo mesmo contrato. Uma coluna nova no arquivo do ONS faz a conversão falhar, com o nome da coluna, até o contrato a declarar.
- Nomes anteriores (lake gerado antes do contrato de colunas; reconstruir a fonte, não reconverter por cima): `din_instante` → `data_hora_inicio_periodo`; `nom_paisdestino` → `nome_pais_destino`; `val_intercambiomwmed` → `intercambio_verificado_mwmed`; `val_intercambioprogmwmed` → `intercambio_programado_mwmed`.
- A partição vem do nome do arquivo (`INTERCAMBIO_INTERNACIONAL_AAAA`) e não é uma coluna do Parquet.
- O texto é gravado sem espaços nas pontas (o bruto preserva o original); o texto que fica vazio depois de aparar vira nulo.

## Cuidados de uso

- **Cada arquivo é a série do período, com o ano corrente em atualização.** O ONS reenvia o arquivo do ano (ou do mês) corrente e avisa que os dados passam por consistência; valores já publicados podem mudar. Reconverta depois de cada atualização antes de fechar um período.
- **Formatos mistos.** De 2000 a 2022 o ONS só publica CSV, com ponto decimal; desde 2023 há Parquet. O contrato dá o mesmo tipo às duas eras (`data_hora_inicio_periodo` é `timestamp` e as medidas são `double`), então não é preciso `CAST` nos arquivos antigos.
- O nome do país vem preenchido com espaços à direita no bruto (30 caracteres); o lake o grava sem eles.
- **Espaços nas pontas do texto.** O bruto traz valores preenchidos com espaços em: `nome_pais_destino` (15.168 linhas). O lake os grava sem espaços nas pontas; não é preciso aplicar `trim`.

## Exemplos

Intercâmbio médio com cada país em 2026, em MWmed.

```python
import duckdb

duckdb.sql("""
    SELECT nome_pais_destino AS pais, round(avg(intercambio_verificado_mwmed), 0) AS mwmed
    FROM read_parquet('lake/ons/intercambio-internacional/**/*.parquet', hive_partitioning = true, union_by_name = true)
    WHERE ano = 2026
    GROUP BY 1
    ORDER BY 1
""").show()
```

## Referências

- Conjunto no portal de dados abertos do ONS: https://dados.ons.org.br/dataset/intercambio-internacional
- Dicionário de dados (PDF): https://ons-aws-prod-opendata.s3.amazonaws.com/dataset/intercambio_internacional_ho/DicionarioDados_Intercambio_Internacional.pdf
- Programa de dados abertos da AWS com o catálogo do ONS: https://registry.opendata.aws/ons-opendata-portal/
