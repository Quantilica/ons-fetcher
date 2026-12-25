---
dataset:
  id: carga-mensal
  fonte: ons
  titulo: "Carga de Energia Mensal (ONS)"
  resumo: "Carga de energia por subsistema em base mensal, em MWmed, apurada com os dados de medição para faturamento enviados pela CCEE ao ONS."
  orgao: Operador Nacional do Sistema Elétrico (ONS)
  pagina_oficial: https://dados.ons.org.br/dataset/carga-mensal
  licenca: "Creative Commons Atribuição (CC BY), conforme o portal de dados abertos do ONS: https://dados.ons.org.br/dataset/carga-mensal"
  periodicidade: "mensal (arquivo único, atualizado diariamente)"
  cobertura: {inicio: 2000-01, fim: em-curso}
  unidade: "a carga de um subsistema em um mês"
  granularidade: {espacial: "subsistema (Norte, Nordeste, Sul e Sudeste/Centro-Oeste)", temporal: "mensal"}
  formato_bruto: "um arquivo Parquet (ou CSV) único no bucket público S3 do ONS, substituído a cada atualização"
  lake: {estado: convertido, particoes: [], chave: [sigla_subsistema, data_fim_mes], colunas: 4}
  unidades_de_medida:
    carga_energia_mwmed: "MWmed"
  dados_pessoais: nenhum
  eras: []
  revisado_em: 2026-11-15
  versao_fetcher: 0.3.0
---

# Carga de Energia Mensal

## Resumo

Carga de energia por subsistema em base mensal, em MWmed, apurada com os dados de medição para faturamento enviados pela CCEE ao ONS.

## Ficha técnica

<!-- gerado:ficha -->

| Campo | Valor |
|---|---|
| Dataset | `ons/carga-mensal` |
| Órgão | Operador Nacional do Sistema Elétrico (ONS) |
| Página oficial | https://dados.ons.org.br/dataset/carga-mensal |
| Licença | Creative Commons Atribuição (CC BY), conforme o portal de dados abertos do ONS: https://dados.ons.org.br/dataset/carga-mensal |
| Periodicidade | mensal (arquivo único, atualizado diariamente) |
| Cobertura | 2000-01 a em-curso |
| Unidade (uma linha) | a carga de um subsistema em um mês |
| Granularidade | espacial: subsistema (Norte, Nordeste, Sul e Sudeste/Centro-Oeste); temporal: mensal |
| Formato bruto | um arquivo Parquet (ou CSV) único no bucket público S3 do ONS, substituído a cada atualização |
| Estado no lake | convertido |
| Partições | — |
| Chave | `sigla_subsistema`, `data_fim_mes` |
| Colunas | 4 |
| Unidades de medida | `carga_energia_mwmed`: MWmed |
| Dados pessoais | nenhum |
| Eras | nenhuma |
| Revisado em | 2026-11-15 |
| Versão do fetcher | 0.3.0 |

## Origem e coleta

- Fonte: Portal de Dados Abertos do ONS (conjunto `carga-mensal`, https://dados.ons.org.br/dataset/carga-mensal). Os arquivos ficam no bucket público S3 do ONS, em `dataset/carga_energia_me/`.
- O ONS publica um arquivo único (`CARGA_MENSAL.parquet`, e as mesmas tabelas em CSV e XLSX) com a série mensal inteira, desde 2000-01, e o reenvia a cada atualização.
- No bruto, o arquivo fica em `carga/carga-mensal_AAAA@AAAAMMDD.<extensão>`; o carimbo é a data do `Last-Modified` do objeto no bucket e o lake converte a versão mais recente.
- O dicionário de dados do ONS (PDF e JSON) fica no mesmo diretório e o fetcher não o baixa; as descrições da seção Variáveis vêm do JSON do dicionário, conferidas contra os valores observados.

## Conteúdo

- Unidade de análise: a carga de um subsistema em um mês.
- Um único arquivo com 1.292 linhas em 2026-11-15: a série mensal de 2000-01 a 2026-11 para os quatro subsistemas.

## Variáveis

Descrições do dicionário de dados do ONS (JSON publicado com o conjunto), adaptadas ao contrato de colunas. Os nomes do lake seguem o glossário do lake e vêm do contrato (`contratos/<dataset>.columns.toml`); a coluna 'Na fonte' mostra o nome da coluna no arquivo do ONS.

| Coluna no lake | Na fonte | Tipo | Descrição | Unidade / códigos | Período |
|---|---|---|---|---|---|
| `sigla_subsistema` | `id_subsistema` | texto | Sigla do subsistema do Sistema Interligado Nacional (SIN): N (Norte), NE (Nordeste), S (Sul) e SE (Sudeste/Centro-Oeste). Em parte dos arquivos a fonte completa a sigla de uma letra com um espaço no fim (`N `); o lake a grava sem espaços nas pontas (`N`). | — | — |
| `nome_subsistema` | `nom_subsistema` | texto | Nome do subsistema do SIN, como o ONS publica. A caixa varia entre arquivos (`NORDESTE`, `Nordeste`); o espaço no fim que a fonte traz em parte deles (`NORDESTE       `) não vai para o lake. | — | — |
| `data_fim_mes` | `din_instante` | data | Último dia do mês de referência da carga (a fonte publica o fim do mês). | — | — |
| `carga_energia_mwmed` | `val_cargaenergiamwmed` | número | Carga de energia do subsistema no mês, em MWmed (megawatt médio). | MWmed | — |

## No lake

- Dataset `ons/carga-mensal`, sem partição (arquivo único); um Parquet por arquivo de origem.
- Os nomes e os tipos das colunas vêm do contrato de colunas do fetcher (`contratos/carga-mensal.columns.toml`), que guarda também o nome de cada coluna no arquivo do ONS (`nome_na_fonte`). O conversor lê o Parquet ou o CSV (`;`, UTF-8 ou ISO-8859-1; o CSV todo como texto) e grava o Parquet tipado, igual em todos os anos: números como `double` (ou `decimal(18,2)` nos preços), datas como `date`, instantes como `timestamp` sem fuso (horário de Brasília) e códigos como texto. Os números que o ONS publica como texto (oito casas decimais, zero como `0E-8`) e o texto vazio nas colunas numéricas (nulo) passam pelo mesmo contrato. Uma coluna nova no arquivo do ONS faz a conversão falhar, com o nome da coluna, até o contrato a declarar.
- Nomes anteriores (lake gerado antes do contrato de colunas; reconstruir a fonte, não reconverter por cima): `id_subsistema` → `sigla_subsistema`; `nom_subsistema` → `nome_subsistema`; `din_instante` → `data_fim_mes`; `val_cargaenergiamwmed` → `carga_energia_mwmed`.
- O texto é gravado sem espaços nas pontas (o bruto preserva o original); o texto que fica vazio depois de aparar vira nulo.

## Cuidados de uso

- **A definição de carga mudou.** Até 2014-12, é a carga atendida por usinas despachadas ou programadas pelo ONS; de 2015-01 a 2021-02, soma as não despachadas; desde 2023-04-29, soma a micro e minigeração distribuída (MMGD) estimada (descrição oficial do conjunto).
- O código do subsistema vem com espaço à direita em parte das linhas do bruto (`'N '`, `'S '`); o lake grava `'N'` e `'S'`, e a coluna junta direto com a de outras tabelas.
- **Os dois últimos meses vêm zerados.** Em 2026-11-15, as linhas de 2026-10-31 e de 2026-11-30 trazem carga zero (o ONS grava `0E-8`) para os quatro subsistemas: o mês ainda não foi apurado. Descarte meses com carga zero antes de analisar.
- O arquivo traz um único Parquet sem histórico por ano: o ONS republica a série inteira a cada atualização, e o lake guarda só a última versão.
- **Espaços nas pontas do texto.** O bruto traz valores preenchidos com espaços em: `sigla_subsistema` (646 linhas). O lake os grava sem espaços nas pontas; não é preciso aplicar `trim`.

## Exemplos

Carga mensal do SIN (soma dos subsistemas) dos últimos 12 meses publicados, em MWmed.

```python
import duckdb

duckdb.sql("""
    SELECT data_fim_mes, round(sum(carga_energia_mwmed), 0) AS carga_mwmed
    FROM read_parquet('lake/ons/carga-mensal/**/*.parquet', hive_partitioning = true, union_by_name = true)
    GROUP BY 1
    HAVING sum(carga_energia_mwmed) > 0
    ORDER BY 1 DESC
    LIMIT 12
""").show()
```

## Referências

- Conjunto no portal de dados abertos do ONS: https://dados.ons.org.br/dataset/carga-mensal
- Dicionário de dados (PDF): https://ons-aws-prod-opendata.s3.amazonaws.com/dataset/carga_energia_me/DicionarioDados_Carga_Energia_Mensal.pdf
- Programa de dados abertos da AWS com o catálogo do ONS: https://registry.opendata.aws/ons-opendata-portal/
