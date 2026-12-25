---
dataset:
  id: cmo-semi-horario
  fonte: ons
  titulo: "CMO Semi-Horário (ONS)"
  resumo: "Custo Marginal de Operação (CMO) semi-horário por subsistema, estimado pelo modelo DESSEM: a média dos CMOs das barras de cada subsistema, ponderada pelas cargas."
  orgao: Operador Nacional do Sistema Elétrico (ONS)
  pagina_oficial: https://dados.ons.org.br/dataset/cmo-semi-horario
  licenca: "Creative Commons Atribuição (CC BY), conforme o portal de dados abertos do ONS: https://dados.ons.org.br/dataset/cmo-semi-horario"
  periodicidade: "diária (o ONS atualiza duas vezes ao dia)"
  cobertura: {inicio: 2020, fim: em-curso}
  unidade: "o CMO de um subsistema em meia hora"
  granularidade: {espacial: "subsistema (Norte, Nordeste, Sul e Sudeste/Centro-Oeste)", temporal: "semi-horária (30 minutos)"}
  formato_bruto: "arquivos Parquet (ou CSV com ponto e vírgula, quando não há Parquet) no bucket público S3 do ONS, um por ano"
  lake: {estado: convertido, particoes: [ano], chave: [ano, sigla_subsistema, data_hora_referencia], colunas: 4}
  unidades_de_medida:
    valor_custo_marginal_operacao: "R$/MWh"
  dados_pessoais: nenhum
  eras: []
  revisado_em: 2026-11-15
  versao_fetcher: 0.3.0
---

# CMO Semi-Horário

## Resumo

Custo Marginal de Operação (CMO) semi-horário por subsistema, estimado pelo modelo DESSEM: a média dos CMOs das barras de cada subsistema, ponderada pelas cargas.

## Ficha técnica

<!-- gerado:ficha -->

| Campo | Valor |
|---|---|
| Dataset | `ons/cmo-semi-horario` |
| Órgão | Operador Nacional do Sistema Elétrico (ONS) |
| Página oficial | https://dados.ons.org.br/dataset/cmo-semi-horario |
| Licença | Creative Commons Atribuição (CC BY), conforme o portal de dados abertos do ONS: https://dados.ons.org.br/dataset/cmo-semi-horario |
| Periodicidade | diária (o ONS atualiza duas vezes ao dia) |
| Cobertura | 2020 a em-curso |
| Unidade (uma linha) | o CMO de um subsistema em meia hora |
| Granularidade | espacial: subsistema (Norte, Nordeste, Sul e Sudeste/Centro-Oeste); temporal: semi-horária (30 minutos) |
| Formato bruto | arquivos Parquet (ou CSV com ponto e vírgula, quando não há Parquet) no bucket público S3 do ONS, um por ano |
| Estado no lake | convertido |
| Partições | `ano` |
| Chave | `ano`, `sigla_subsistema`, `data_hora_referencia` |
| Colunas | 4 |
| Unidades de medida | `valor_custo_marginal_operacao`: R$/MWh |
| Dados pessoais | nenhum |
| Eras | nenhuma |
| Revisado em | 2026-11-15 |
| Versão do fetcher | 0.3.0 |

## Origem e coleta

- Fonte: Portal de Dados Abertos do ONS (conjunto `cmo-semi-horario`, https://dados.ons.org.br/dataset/cmo-semi-horario). Os arquivos ficam no bucket público S3 do ONS, em `dataset/cmo_tm/`.
- O ONS publica um arquivo por ano com o prefixo `CMO_SEMIHORARIO` (`CMO_SEMIHORARIO_AAAA.parquet`), cada um também em CSV e em XLSX. Listagem do bucket em 2026-11-15: 7 arquivos Parquet e 7 CSV, de 2020 a 2026.
- No bruto, o arquivo fica em `precos/cmo-semi-horario_AAAA@AAAAMMDD.<extensão>`; o carimbo é a data do `Last-Modified` do objeto no bucket e o lake converte a versão mais recente.
- O dicionário de dados do ONS (PDF e JSON) fica no mesmo diretório e o fetcher não o baixa; as descrições da seção Variáveis vêm do JSON do dicionário, conferidas contra os valores observados.

## Conteúdo

- Unidade de análise: o CMO de um subsistema em meia hora.
- 7 arquivos convertidos (todos os publicados), de 2020 a 2026: 70.080 linhas no primeiro e 60.672 no último; 474.240 linhas no total. O arquivo do ano corrente cresce a cada atualização.

## Variáveis

Descrições do dicionário de dados do ONS (JSON publicado com o conjunto), adaptadas ao contrato de colunas. Os nomes do lake seguem o glossário do lake e vêm do contrato (`contratos/<dataset>.columns.toml`); a coluna 'Na fonte' mostra o nome da coluna no arquivo do ONS.

| Coluna no lake | Na fonte | Tipo | Descrição | Unidade / códigos | Período |
|---|---|---|---|---|---|
| `sigla_subsistema` | `id_subsistema` | texto | Sigla do subsistema do Sistema Interligado Nacional (SIN): N (Norte), NE (Nordeste), S (Sul) e SE (Sudeste/Centro-Oeste). Em parte dos arquivos a fonte completa a sigla de uma letra com um espaço no fim (`N `); o lake a grava sem espaços nas pontas (`N`). | — | 2020 a 2026 |
| `nome_subsistema` | `nom_subsistema` | texto | Nome do subsistema do SIN, como o ONS publica. A caixa varia entre arquivos (`NORDESTE`, `Nordeste`); o espaço no fim que a fonte traz em parte deles (`NORDESTE       `) não vai para o lake. | — | 2020 a 2026 |
| `data_hora_referencia` | `din_instante` | data e hora | Instante de referência da medida, em base semi-horária (início de cada meia hora). O ONS não informa fuso: o valor é o horário de Brasília (UTC-3) da fonte, gravado sem fuso e sem conversão. | — | 2020 a 2026 |
| `valor_custo_marginal_operacao` | `val_cmo` | decimal | Custo marginal de operação (CMO), em R$/MWh, na meia hora; pode ser negativo. | R$/MWh | 2020 a 2026 |

## No lake

- Dataset `ons/cmo-semi-horario`, particionado por `ano`; um Parquet por arquivo de origem.
- Os nomes e os tipos das colunas vêm do contrato de colunas do fetcher (`contratos/cmo-semi-horario.columns.toml`), que guarda também o nome de cada coluna no arquivo do ONS (`nome_na_fonte`). O conversor lê o Parquet ou o CSV (`;`, UTF-8 ou ISO-8859-1; o CSV todo como texto) e grava o Parquet tipado, igual em todos os anos: números como `double` (ou `decimal(18,2)` nos preços), datas como `date`, instantes como `timestamp` sem fuso (horário de Brasília) e códigos como texto. Os números que o ONS publica como texto (oito casas decimais, zero como `0E-8`) e o texto vazio nas colunas numéricas (nulo) passam pelo mesmo contrato. Uma coluna nova no arquivo do ONS faz a conversão falhar, com o nome da coluna, até o contrato a declarar.
- Nomes anteriores (lake gerado antes do contrato de colunas; reconstruir a fonte, não reconverter por cima): `id_subsistema` → `sigla_subsistema`; `nom_subsistema` → `nome_subsistema`; `din_instante` → `data_hora_referencia`; `val_cmo` → `valor_custo_marginal_operacao`.
- A partição vem do nome do arquivo (`CMO_SEMIHORARIO_AAAA`) e não é uma coluna do Parquet.
- O texto é gravado sem espaços nas pontas (o bruto preserva o original); o texto que fica vazio depois de aparar vira nulo.

## Cuidados de uso

- **Cada arquivo é a série do período, com o ano corrente em atualização.** O ONS reenvia o arquivo do ano (ou do mês) corrente e avisa que os dados passam por consistência; valores já publicados podem mudar. Reconverta depois de cada atualização antes de fechar um período.
- O conjunto começa em 2020.
- O ONS avisa que os dados passam por consistência recorrente e podem ser atualizados depois de publicados.

## Exemplos

CMO médio por subsistema e mês em 2026, em R$/MWh.

```python
import duckdb

duckdb.sql("""
    SELECT sigla_subsistema, date_trunc('month', data_hora_referencia) AS mes,
           round(avg(valor_custo_marginal_operacao), 2) AS cmo_medio
    FROM read_parquet('lake/ons/cmo-semi-horario/**/*.parquet', hive_partitioning = true, union_by_name = true)
    WHERE ano = 2026
    GROUP BY 1, 2
    ORDER BY 1, 2
""").show()
```

## Referências

- Conjunto no portal de dados abertos do ONS: https://dados.ons.org.br/dataset/cmo-semi-horario
- Dicionário de dados (PDF): https://ons-aws-prod-opendata.s3.amazonaws.com/dataset/cmo_tm/DicionarioDados_Cmo_Semi_Horario.pdf
- Programa de dados abertos da AWS com o catálogo do ONS: https://registry.opendata.aws/ons-opendata-portal/
