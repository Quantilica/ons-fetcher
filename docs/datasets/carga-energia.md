---
dataset:
  id: carga-energia
  fonte: ons
  titulo: "Carga de Energia Diária (ONS)"
  resumo: "Carga de energia por subsistema em base diária, em MWmed: quanto o Sistema Interligado Nacional (SIN) consumiu por dia em cada subsistema."
  orgao: Operador Nacional do Sistema Elétrico (ONS)
  pagina_oficial: https://dados.ons.org.br/dataset/carga-energia
  licenca: "Creative Commons Atribuição (CC BY), conforme o portal de dados abertos do ONS: https://dados.ons.org.br/dataset/carga-energia"
  periodicidade: "diária (o ONS atualiza duas vezes ao dia)"
  cobertura: {inicio: 2000, fim: em-curso}
  unidade: "a carga de um subsistema em um dia"
  granularidade: {espacial: "subsistema (Norte, Nordeste, Sul e Sudeste/Centro-Oeste)", temporal: "diária"}
  formato_bruto: "arquivos Parquet (ou CSV com ponto e vírgula, quando não há Parquet) no bucket público S3 do ONS, um por ano"
  lake: {estado: convertido, particoes: [ano], chave: [ano, sigla_subsistema, data_hora_referencia], colunas: 4}
  unidades_de_medida:
    carga_energia_mwmed: "MWmed"
  dados_pessoais: nenhum
  eras: []
  revisado_em: 2026-12-25
  versao_fetcher: 0.8.0
---

# Carga de Energia Diária

## Resumo

Carga de energia por subsistema em base diária, em MWmed: quanto o Sistema Interligado Nacional (SIN) consumiu por dia em cada subsistema.

## Ficha técnica

<!-- gerado:ficha -->

| Campo | Valor |
|---|---|
| Dataset | `ons/carga-energia` |
| Órgão | Operador Nacional do Sistema Elétrico (ONS) |
| Página oficial | https://dados.ons.org.br/dataset/carga-energia |
| Licença | Creative Commons Atribuição (CC BY), conforme o portal de dados abertos do ONS: https://dados.ons.org.br/dataset/carga-energia |
| Periodicidade | diária (o ONS atualiza duas vezes ao dia) |
| Cobertura | 2000 a em-curso |
| Unidade (uma linha) | a carga de um subsistema em um dia |
| Granularidade | espacial: subsistema (Norte, Nordeste, Sul e Sudeste/Centro-Oeste); temporal: diária |
| Formato bruto | arquivos Parquet (ou CSV com ponto e vírgula, quando não há Parquet) no bucket público S3 do ONS, um por ano |
| Estado no lake | convertido |
| Partições | `ano` |
| Chave | `ano`, `sigla_subsistema`, `data_hora_referencia` |
| Colunas | 4 |
| Unidades de medida | `carga_energia_mwmed`: MWmed |
| Dados pessoais | nenhum |
| Eras | nenhuma |
| Revisado em | 2026-12-25 |
| Versão do fetcher | 0.8.0 |

## Origem e coleta

- Fonte: Portal de Dados Abertos do ONS (conjunto `carga-energia`, https://dados.ons.org.br/dataset/carga-energia). Os arquivos ficam no bucket público S3 do ONS, em `dataset/carga_energia_di/`.
- O ONS publica um arquivo por ano com o prefixo `CARGA_ENERGIA` (`CARGA_ENERGIA_AAAA.parquet`), cada um também em CSV e em XLSX. Listagem do bucket em 2026-11-15: 27 arquivos Parquet e 27 CSV, de 2000 a 2026.
- No bruto, o arquivo fica em `carga/carga-energia_AAAA@AAAAMMDD.<extensão>`; o carimbo é a data do `Last-Modified` do objeto no bucket e o lake converte a versão mais recente.
- O dicionário de dados do ONS (PDF e JSON) fica no mesmo diretório e o fetcher não o baixa; as descrições da seção Variáveis vêm do JSON do dicionário, conferidas contra os valores observados.

## Conteúdo

- Unidade de análise: a carga de um subsistema em um dia.
- 27 arquivos convertidos (todos os publicados), de 2000 a 2026: 1.464 linhas no primeiro e 1.268 no último; 39.257 linhas no total. O arquivo do ano corrente cresce a cada atualização.

## Variáveis

Descrições do dicionário de dados do ONS (JSON publicado com o conjunto), adaptadas ao contrato de colunas. Os nomes do lake seguem o glossário do lake e vêm do contrato (`contratos/<dataset>.columns.toml`); a coluna 'Na fonte' mostra o nome da coluna no arquivo do ONS.

| Coluna no lake | Na fonte | Tipo | Descrição | Unidade / códigos | Período |
|---|---|---|---|---|---|
| `sigla_subsistema` | `id_subsistema` | texto | Sigla do subsistema do Sistema Interligado Nacional (SIN): N (Norte), NE (Nordeste), S (Sul) e SE (Sudeste/Centro-Oeste). Em parte dos arquivos a fonte completa a sigla de uma letra com um espaço no fim (`N `); o lake a grava sem espaços nas pontas (`N`). | — | 2000 a 2026 |
| `nome_subsistema` | `nom_subsistema` | texto | Nome do subsistema do SIN, como o ONS publica. A caixa varia entre arquivos (`NORDESTE`, `Nordeste`); o espaço no fim que a fonte traz em parte deles (`NORDESTE       `) não vai para o lake. | — | 2000 a 2026 |
| `data_hora_referencia` | `din_instante` | data e hora | Dia de referência da carga, à meia-noite (00:00:00). Um registro de 2013 traz 00:00:01, que o contrato preserva em vez de truncar. O ONS não informa fuso: o valor é o horário de Brasília (UTC-3) da fonte, gravado sem fuso e sem conversão. | — | 2000 a 2026 |
| `carga_energia_mwmed` | `val_cargaenergiamwmed` | número | Carga de energia do subsistema no dia, em MWmed (megawatt médio). A definição de carga mudou em 2021-03 e em 2023-04-29 (ver a página do dataset). | MWmed | 2000 a 2026 |

## No lake

- Dataset `ons/carga-energia`, particionado por `ano`; um Parquet por arquivo de origem.
- Os nomes e os tipos das colunas vêm do contrato de colunas do fetcher (`contratos/carga-energia.columns.toml`), que guarda também o nome de cada coluna no arquivo do ONS (`nome_na_fonte`). O conversor lê o Parquet ou o CSV (`;`, UTF-8 ou ISO-8859-1; o CSV todo como texto) e grava o Parquet tipado, igual em todos os anos: números como `double` (ou `decimal(18,2)` nos preços), datas como `date`, instantes como `timestamp` sem fuso (horário de Brasília) e códigos como texto. Os números que o ONS publica como texto (oito casas decimais, zero como `0E-8`) e o texto vazio nas colunas numéricas (nulo) passam pelo mesmo contrato. Uma coluna nova no arquivo do ONS faz a conversão falhar, com o nome da coluna, até o contrato a declarar.
- Nomes anteriores (lake gerado antes do contrato de colunas; reconstruir a fonte, não reconverter por cima): `id_subsistema` → `sigla_subsistema`; `nom_subsistema` → `nome_subsistema`; `din_instante` → `data_hora_referencia`; `val_cargaenergiamwmed` → `carga_energia_mwmed`.
- A partição vem do nome do arquivo (`CARGA_ENERGIA_AAAA`) e não é uma coluna do Parquet.
- O texto é gravado sem espaços nas pontas (o bruto preserva o original); o texto que fica vazio depois de aparar vira nulo.

## Cuidados de uso

- **Cada arquivo é a série do período, com o ano corrente em atualização.** O ONS reenvia o arquivo do ano (ou do mês) corrente e avisa que os dados passam por consistência; valores já publicados podem mudar. Reconverta depois de cada atualização antes de fechar um período.
- **A definição de carga mudou três vezes.** Até 2021-02, a carga é a atendida por usinas despachadas ou programadas pelo ONS; de 2021-03 a 2023-04, soma a previsão de geração das usinas não despachadas; desde 2023-04-29, soma também a micro e minigeração distribuída (MMGD) estimada. Séries que atravessam essas datas não são comparáveis sem ajuste (descrição oficial do conjunto).
- **Um instante com 1 segundo.** Um registro do Sul em 2013-02-02 traz `00:00:01` (e carga nula); o contrato mantém o instante em vez de truncá-lo, por isso a coluna é `data_hora_referencia` (`timestamp`) e não uma data. Os demais valores são dias à meia-noite.

## Exemplos

Carga média diária do SIN (soma dos subsistemas) em 2026, por mês, em MWmed.

```python
import duckdb

duckdb.sql("""
    SELECT date_trunc('month', data_hora_referencia) AS mes, round(avg(dia), 0) AS carga_media_mwmed
    FROM (
      SELECT data_hora_referencia, sum(carga_energia_mwmed) AS dia
      FROM read_parquet('lake/ons/carga-energia/**/*.parquet', hive_partitioning = true, union_by_name = true)
      WHERE ano = 2026
      GROUP BY 1
    )
    GROUP BY 1
    ORDER BY 1
""").show()
```

## Referências

- Conjunto no portal de dados abertos do ONS: https://dados.ons.org.br/dataset/carga-energia
- Dicionário de dados (PDF): https://ons-aws-prod-opendata.s3.amazonaws.com/dataset/carga_energia_di/DicionarioDados_Carga_Energia_Diaria.pdf
- Programa de dados abertos da AWS com o catálogo do ONS: https://registry.opendata.aws/ons-opendata-portal/
