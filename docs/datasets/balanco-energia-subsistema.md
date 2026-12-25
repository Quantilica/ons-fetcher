---
dataset:
  id: balanco-energia-subsistema
  fonte: ons
  titulo: "Balanço de Energia nos Subsistemas (ONS)"
  resumo: "Balanço de energia por subsistema em base horária: a carga e a oferta verificadas (geração hidráulica, térmica, eólica e fotovoltaica) e o intercâmbio líquido, em MWmed."
  orgao: Operador Nacional do Sistema Elétrico (ONS)
  pagina_oficial: https://dados.ons.org.br/dataset/balanco-energia-subsistema
  licenca: "Creative Commons Atribuição (CC BY), conforme o portal de dados abertos do ONS: https://dados.ons.org.br/dataset/balanco-energia-subsistema"
  periodicidade: "diária (o ONS atualiza duas vezes ao dia)"
  cobertura: {inicio: 2000, fim: em-curso}
  unidade: "o balanço de energia de um subsistema em uma hora"
  granularidade: {espacial: "subsistema (Norte, Nordeste, Sul e Sudeste/Centro-Oeste) e SIN", temporal: "horária"}
  formato_bruto: "arquivos Parquet (ou CSV com ponto e vírgula, quando não há Parquet) no bucket público S3 do ONS, um por ano"
  lake: {estado: convertido, particoes: [ano], chave: [ano, sigla_subsistema, data_hora_referencia], colunas: 9}
  unidades_de_medida:
    geracao_hidraulica_mwmed: "MWmed"
    geracao_termica_mwmed: "MWmed"
    geracao_eolica_mwmed: "MWmed"
    geracao_solar_mwmed: "MWmed"
    carga_mwmed: "MWmed"
    intercambio_liquido_mwmed: "MWmed"
  dados_pessoais: nenhum
  eras: []
  revisado_em: 2026-12-25
  versao_fetcher: 0.8.0
---

# Balanço de Energia nos Subsistemas

## Resumo

Balanço de energia por subsistema em base horária: a carga e a oferta verificadas (geração hidráulica, térmica, eólica e fotovoltaica) e o intercâmbio líquido, em MWmed.

## Ficha técnica

<!-- gerado:ficha -->

| Campo | Valor |
|---|---|
| Dataset | `ons/balanco-energia-subsistema` |
| Órgão | Operador Nacional do Sistema Elétrico (ONS) |
| Página oficial | https://dados.ons.org.br/dataset/balanco-energia-subsistema |
| Licença | Creative Commons Atribuição (CC BY), conforme o portal de dados abertos do ONS: https://dados.ons.org.br/dataset/balanco-energia-subsistema |
| Periodicidade | diária (o ONS atualiza duas vezes ao dia) |
| Cobertura | 2000 a em-curso |
| Unidade (uma linha) | o balanço de energia de um subsistema em uma hora |
| Granularidade | espacial: subsistema (Norte, Nordeste, Sul e Sudeste/Centro-Oeste) e SIN; temporal: horária |
| Formato bruto | arquivos Parquet (ou CSV com ponto e vírgula, quando não há Parquet) no bucket público S3 do ONS, um por ano |
| Estado no lake | convertido |
| Partições | `ano` |
| Chave | `ano`, `sigla_subsistema`, `data_hora_referencia` |
| Colunas | 9 |
| Unidades de medida | `geracao_hidraulica_mwmed`: MWmed; `geracao_termica_mwmed`: MWmed; `geracao_eolica_mwmed`: MWmed; `geracao_solar_mwmed`: MWmed; `carga_mwmed`: MWmed; `intercambio_liquido_mwmed`: MWmed |
| Dados pessoais | nenhum |
| Eras | nenhuma |
| Revisado em | 2026-12-25 |
| Versão do fetcher | 0.8.0 |

## Origem e coleta

- Fonte: Portal de Dados Abertos do ONS (conjunto `balanco-energia-subsistema`, https://dados.ons.org.br/dataset/balanco-energia-subsistema). Os arquivos ficam no bucket público S3 do ONS, em `dataset/balanco_energia_subsistema_ho/`.
- O ONS publica um arquivo por ano com o prefixo `BALANCO_ENERGIA_SUBSISTEMA` (`BALANCO_ENERGIA_SUBSISTEMA_AAAA.parquet`), cada um também em CSV e em XLSX. Listagem do bucket em 2026-11-15: 27 arquivos Parquet e 27 CSV, de 2000 a 2026.
- No bruto, o arquivo fica em `intercambio/balanco-energia-subsistema_AAAA@AAAAMMDD.<extensão>`; o carimbo é a data do `Last-Modified` do objeto no bucket e o lake converte a versão mais recente.
- O dicionário de dados do ONS (PDF e JSON) fica no mesmo diretório e o fetcher não o baixa; as descrições da seção Variáveis vêm do JSON do dicionário, conferidas contra os valores observados.

## Conteúdo

- Unidade de análise: o balanço de energia de um subsistema em uma hora.
- 27 arquivos convertidos (todos os publicados), de 2000 a 2026: 43.915 linhas no primeiro e 38.040 no último; 1.177.557 linhas no total. O arquivo do ano corrente cresce a cada atualização.

## Variáveis

Descrições do dicionário de dados do ONS (JSON publicado com o conjunto), adaptadas ao contrato de colunas. Os nomes do lake seguem o glossário do lake e vêm do contrato (`contratos/<dataset>.columns.toml`); a coluna 'Na fonte' mostra o nome da coluna no arquivo do ONS.

| Coluna no lake | Na fonte | Tipo | Descrição | Unidade / códigos | Período |
|---|---|---|---|---|---|
| `sigla_subsistema` | `id_subsistema` | texto | Sigla do subsistema do Sistema Interligado Nacional (SIN): N (Norte), NE (Nordeste), S (Sul) e SE (Sudeste/Centro-Oeste); o arquivo traz também SIN (total do sistema) e subsistemas de fronteira. Em parte dos arquivos a fonte completa a sigla de uma letra com um espaço no fim (`N `); o lake a grava sem espaços nas pontas (`N`). | — | 2000 a 2026 |
| `nome_subsistema` | `nom_subsistema` | texto | Nome do subsistema do SIN, como o ONS publica. A caixa varia entre arquivos (`NORDESTE`, `Nordeste`); o espaço no fim que a fonte traz em parte deles (`NORDESTE       `) não vai para o lake. | — | 2000 a 2026 |
| `data_hora_referencia` | `din_instante` | data e hora | Instante de referência da medida, em base horária. O ONS não informa fuso: o valor é o horário de Brasília (UTC-3) da fonte, gravado sem fuso e sem conversão. | — | 2000 a 2026 |
| `geracao_hidraulica_mwmed` | `val_gerhidraulica` | número | Geração hidráulica verificada na hora, em MWmed. | MWmed | 2000 a 2026 |
| `geracao_termica_mwmed` | `val_gertermica` | número | Geração térmica verificada na hora, em MWmed. | MWmed | 2000 a 2026 |
| `geracao_eolica_mwmed` | `val_gereolica` | número | Geração eólica verificada na hora, em MWmed. | MWmed | 2000 a 2026 |
| `geracao_solar_mwmed` | `val_gersolar` | número | Geração fotovoltaica verificada na hora, em MWmed. | MWmed | 2000 a 2026 |
| `carga_mwmed` | `val_carga` | número | Carga verificada na hora, em MWmed. | MWmed | 2000 a 2026 |
| `intercambio_liquido_mwmed` | `val_intercambio` | número | Intercâmbio líquido verificado na hora, em MWmed; valor negativo indica saldo exportador. | MWmed | 2000 a 2026 |

## No lake

- Dataset `ons/balanco-energia-subsistema`, particionado por `ano`; um Parquet por arquivo de origem.
- Os nomes e os tipos das colunas vêm do contrato de colunas do fetcher (`contratos/balanco-energia-subsistema.columns.toml`), que guarda também o nome de cada coluna no arquivo do ONS (`nome_na_fonte`). O conversor lê o Parquet ou o CSV (`;`, UTF-8 ou ISO-8859-1; o CSV todo como texto) e grava o Parquet tipado, igual em todos os anos: números como `double` (ou `decimal(18,2)` nos preços), datas como `date`, instantes como `timestamp` sem fuso (horário de Brasília) e códigos como texto. Os números que o ONS publica como texto (oito casas decimais, zero como `0E-8`) e o texto vazio nas colunas numéricas (nulo) passam pelo mesmo contrato. Uma coluna nova no arquivo do ONS faz a conversão falhar, com o nome da coluna, até o contrato a declarar.
- Nomes anteriores (lake gerado antes do contrato de colunas; reconstruir a fonte, não reconverter por cima): `id_subsistema` → `sigla_subsistema`; `nom_subsistema` → `nome_subsistema`; `din_instante` → `data_hora_referencia`; `val_gerhidraulica` → `geracao_hidraulica_mwmed`; `val_gertermica` → `geracao_termica_mwmed`; `val_gereolica` → `geracao_eolica_mwmed`; `val_gersolar` → `geracao_solar_mwmed`; `val_carga` → `carga_mwmed`; `val_intercambio` → `intercambio_liquido_mwmed`.
- A partição vem do nome do arquivo (`BALANCO_ENERGIA_SUBSISTEMA_AAAA`) e não é uma coluna do Parquet.
- O texto é gravado sem espaços nas pontas (o bruto preserva o original); o texto que fica vazio depois de aparar vira nulo.

## Cuidados de uso

- **Cada arquivo é a série do período, com o ano corrente em atualização.** O ONS reenvia o arquivo do ano (ou do mês) corrente e avisa que os dados passam por consistência; valores já publicados podem mudar. Reconverta depois de cada atualização antes de fechar um período.
- O arquivo traz as linhas dos quatro subsistemas e a do total (`SIN`).
- O código do subsistema vem com espaços à direita em 2026 no bruto (`'N  '`, `'SE '`); o lake grava `'N'` e `'SE'`, e a coluna agrupa e junta direto.
- **Espaços nas pontas do texto.** O bruto traz valores preenchidos com espaços em: `sigla_subsistema` (30.432 linhas). O lake os grava sem espaços nas pontas; não é preciso aplicar `trim`.

## Exemplos

Geração por fonte do SIN em 2026, em MWmed médios.

```python
import duckdb

duckdb.sql("""
    SELECT round(avg(geracao_hidraulica_mwmed), 0) AS hidraulica, round(avg(geracao_termica_mwmed), 0) AS termica,
           round(avg(geracao_eolica_mwmed), 0) AS eolica, round(avg(geracao_solar_mwmed), 0) AS solar
    FROM read_parquet('lake/ons/balanco-energia-subsistema/**/*.parquet', hive_partitioning = true, union_by_name = true)
    WHERE ano = 2026 AND sigla_subsistema = 'SIN'
""").show()
```

## Referências

- Conjunto no portal de dados abertos do ONS: https://dados.ons.org.br/dataset/balanco-energia-subsistema
- Dicionário de dados (PDF): https://ons-aws-prod-opendata.s3.amazonaws.com/dataset/balanco_energia_subsistema_ho/DicionarioDados_Balanco_Energia_Subsistema.pdf
- Programa de dados abertos da AWS com o catálogo do ONS: https://registry.opendata.aws/ons-opendata-portal/
