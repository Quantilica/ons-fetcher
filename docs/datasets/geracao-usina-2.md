---
dataset:
  id: geracao-usina-2
  fonte: ons
  titulo: "Geração por Usina em Base Horária (ONS)"
  resumo: "Geração verificada de usinas, conjuntos de usinas e grupos de pequenas usinas em base horária, em MWmed."
  orgao: Operador Nacional do Sistema Elétrico (ONS)
  pagina_oficial: https://dados.ons.org.br/dataset/geracao-usina-2
  licenca: "Creative Commons Atribuição (CC BY), conforme o portal de dados abertos do ONS: https://dados.ons.org.br/dataset/geracao-usina-2"
  periodicidade: "diária (o ONS atualiza duas vezes ao dia)"
  cobertura: {inicio: 2000, fim: em-curso}
  unidade: "a geração de uma usina, conjunto ou grupo de usinas em uma hora"
  granularidade: {espacial: "usina ou conjunto de usinas (com subsistema e estado)", temporal: "horária"}
  formato_bruto: "arquivos Parquet (ou CSV com ponto e vírgula, quando não há Parquet) no bucket público S3 do ONS, um por ano e, desde 2022, um por mês"
  lake: {estado: convertido, particoes: [ano, mes], chave: [ano, mes, nome_usina, codigo_ons_usina, data_hora_referencia], colunas: 13}
  unidades_de_medida:
    geracao_mwmed: "MWmed"
  dados_pessoais: nenhum
  eras: []
  revisado_em: 2026-11-15
  versao_fetcher: 0.3.0
---

# Geração por Usina em Base Horária

## Resumo

Geração verificada de usinas, conjuntos de usinas e grupos de pequenas usinas em base horária, em MWmed.

## Ficha técnica

<!-- gerado:ficha -->

| Campo | Valor |
|---|---|
| Dataset | `ons/geracao-usina-2` |
| Órgão | Operador Nacional do Sistema Elétrico (ONS) |
| Página oficial | https://dados.ons.org.br/dataset/geracao-usina-2 |
| Licença | Creative Commons Atribuição (CC BY), conforme o portal de dados abertos do ONS: https://dados.ons.org.br/dataset/geracao-usina-2 |
| Periodicidade | diária (o ONS atualiza duas vezes ao dia) |
| Cobertura | 2000 a em-curso |
| Unidade (uma linha) | a geração de uma usina, conjunto ou grupo de usinas em uma hora |
| Granularidade | espacial: usina ou conjunto de usinas (com subsistema e estado); temporal: horária |
| Formato bruto | arquivos Parquet (ou CSV com ponto e vírgula, quando não há Parquet) no bucket público S3 do ONS, um por ano e, desde 2022, um por mês |
| Estado no lake | convertido |
| Partições | `ano`, `mes` |
| Chave | `ano`, `mes`, `nome_usina`, `codigo_ons_usina`, `data_hora_referencia` |
| Colunas | 13 |
| Unidades de medida | `geracao_mwmed`: MWmed |
| Dados pessoais | nenhum |
| Eras | nenhuma |
| Revisado em | 2026-11-15 |
| Versão do fetcher | 0.3.0 |

## Origem e coleta

- Fonte: Portal de Dados Abertos do ONS (conjunto `geracao-usina-2`, https://dados.ons.org.br/dataset/geracao-usina-2). Os arquivos ficam no bucket público S3 do ONS, em `dataset/geracao_usina_2_ho/`.
- O ONS publica um arquivo por ano (2000 a 2021) e por mês (desde 2022) com o prefixo `GERACAO_USINA-2` (`GERACAO_USINA-2_AAAA.parquet`; mensais `..._AAAA_MM`), cada um também em CSV e em XLSX. Listagem do bucket em 2026-11-15: 81 arquivos Parquet e 81 CSV, de 2000 a 2026.
- No bruto, o arquivo fica em `geracao/geracao-usina-2_AAAA[_MM]@AAAAMMDD.<extensão>`; o carimbo é a data do `Last-Modified` do objeto no bucket e o lake converte a versão mais recente.
- O dicionário de dados do ONS (PDF e JSON) fica no mesmo diretório e o fetcher não o baixa; as descrições da seção Variáveis vêm do JSON do dicionário, conferidas contra os valores observados.
- **Conferência por amostra.** Os arquivos deste conjunto são grandes; esta página foi conferida em 6 arquivos (de 81 Parquet publicados), escolhidos para cobrir os extremos e as quebras de formato.

## Conteúdo

- Unidade de análise: a geração de uma usina, conjunto ou grupo de usinas em uma hora.
- 6 arquivos convertidos (amostra), de 2000 a 2026-10: 993.556 linhas no primeiro e 537.384 no último; 9.422.737 linhas no total. O arquivo do ano corrente cresce a cada atualização.

## Variáveis

Descrições do dicionário de dados do ONS (JSON publicado com o conjunto), adaptadas ao contrato de colunas. Os nomes do lake seguem o glossário do lake e vêm do contrato (`contratos/<dataset>.columns.toml`); a coluna 'Na fonte' mostra o nome da coluna no arquivo do ONS.

| Coluna no lake | Na fonte | Tipo | Descrição | Unidade / códigos | Período |
|---|---|---|---|---|---|
| `data_hora_referencia` | `din_instante` | data e hora | Instante de referência da geração, em base horária. O ONS não informa fuso: o valor é o horário de Brasília (UTC-3) da fonte, gravado sem fuso e sem conversão. | — | 2022-01 a 2026-10 |
| `sigla_subsistema` | `id_subsistema` | texto | Sigla do subsistema do Sistema Interligado Nacional (SIN): N (Norte), NE (Nordeste), S (Sul) e SE (Sudeste/Centro-Oeste). Em parte dos arquivos a fonte completa a sigla de uma letra com um espaço no fim (`N `); o lake a grava sem espaços nas pontas (`N`). | — | 2022-01 a 2026-10 |
| `nome_subsistema` | `nom_subsistema` | texto | Nome do subsistema do SIN, como o ONS publica. A caixa varia entre arquivos (`NORDESTE`, `Nordeste`); o espaço no fim que a fonte traz em parte deles (`NORDESTE       `) não vai para o lake. | — | 2022-01 a 2026-10 |
| `sigla_uf` | `id_estado` | texto | Sigla da unidade da federação onde está a usina; `I` marca as usinas internacionais. | — | 2022-01 a 2026-10 |
| `nome_uf` | `nom_estado` | texto | Nome da unidade da federação, como o ONS publica (maiúsculas sem acento); as usinas internacionais trazem `z - INTERNACIONAL`. | — | 2022-01 a 2026-10 |
| `nome_modalidade_operacao` | `cod_modalidadeoperacao` | texto | Modalidade de operação da usina (`TIPO I`, `TIPO II-A`, `Pequenas Usinas (Tipo III)`...), como o ONS publica; nulo quando vazio. O nome na fonte é `cod_modalidadeoperacao`, mas os valores são rótulos. | — | 2022-01 a 2026-10 |
| `nome_tipo_usina` | `nom_tipousina` | texto | Tipo da usina (hidroelétrica, térmica, eolioelétrica, fotovoltaica, nuclear, bombeamento). | — | 2022-01 a 2026-10 |
| `nome_tipo_combustivel` | `nom_tipocombustivel` | texto | Tipo de combustível da usina. | — | 2022-01 a 2026-10 |
| `nome_usina` | `nom_usina` | texto | Nome da usina; as pequenas usinas aparecem agrupadas (`Pequenas Centrais Hidroelétricas da ...`). | — | 2022-01 a 2026-10 |
| `codigo_ons_usina` | `id_ons` | texto | Identificador da usina no ONS; nulo para registros agrupados. | — | 2022-01 a 2026-10 |
| `codigo_ceg` | `ceg` | texto | Código Único do Empreendimento de Geração (CEG), da ANEEL; `-` quando o registro não tem CEG (usinas agrupadas). | — | 2022-01 a 2026-10 |
| `geracao_mwmed` | `val_geracao` | número | Geração de energia da usina na hora (ou no mês, em `periodicidade` anual), em MWmed. | MWmed | 2022-01 a 2026-10 |
| `periodicidade` | `periodicidade` | texto | Periodicidade do arquivo de origem: `mensal` (um arquivo por mês) ou `anual`. Coluna que o conversor acrescenta; não vem do ONS. | — | 2022-01 a 2026-10 |

## No lake

- Dataset `ons/geracao-usina-2`, particionado por `ano`, `mes`; um Parquet por arquivo de origem.
- Os nomes e os tipos das colunas vêm do contrato de colunas do fetcher (`contratos/geracao-usina-2.columns.toml`), que guarda também o nome de cada coluna no arquivo do ONS (`nome_na_fonte`). O conversor lê o Parquet ou o CSV (`;`, UTF-8 ou ISO-8859-1; o CSV todo como texto) e grava o Parquet tipado, igual em todos os anos: números como `double` (ou `decimal(18,2)` nos preços), datas como `date`, instantes como `timestamp` sem fuso (horário de Brasília) e códigos como texto. Os números que o ONS publica como texto (oito casas decimais, zero como `0E-8`) e o texto vazio nas colunas numéricas (nulo) passam pelo mesmo contrato. Uma coluna nova no arquivo do ONS faz a conversão falhar, com o nome da coluna, até o contrato a declarar.
- Nomes anteriores (lake gerado antes do contrato de colunas; reconstruir a fonte, não reconverter por cima): `din_instante` → `data_hora_referencia`; `id_subsistema` → `sigla_subsistema`; `nom_subsistema` → `nome_subsistema`; `id_estado` → `sigla_uf`; `nom_estado` → `nome_uf`; `cod_modalidadeoperacao` → `nome_modalidade_operacao`; `nom_tipousina` → `nome_tipo_usina`; `nom_tipocombustivel` → `nome_tipo_combustivel`; `nom_usina` → `nome_usina`; `id_ons` → `codigo_ons_usina`; `ceg` → `codigo_ceg`; `val_geracao` → `geracao_mwmed`.
- A partição vem do nome do arquivo (`GERACAO_USINA-2_AAAA`; `_AAAA_MM` nos mensais, com `mes = 0` nos anuais) e não é uma coluna do Parquet.
- A coluna `periodicidade` (`anual` ou `mensal`) é acrescentada pelo conversor.
- O texto é gravado sem espaços nas pontas (o bruto preserva o original); o texto que fica vazio depois de aparar vira nulo.

## Cuidados de uso

- **Cada arquivo é a série do período, com o ano corrente em atualização.** O ONS reenvia o arquivo do ano (ou do mês) corrente e avisa que os dados passam por consistência; valores já publicados podem mudar. Reconverta depois de cada atualização antes de fechar um período.
- **Granularidade mista:** de 2000 a 2021 o ONS publica um arquivo por ano; desde 2022, um por mês. O lake guarda as duas em `ano` e `mes`, com `mes = 0` para os arquivos anuais, e a coluna `periodicidade` (`anual` ou `mensal`).
- Os conjuntos de usinas (Tipo II-C) vêm de ajustamentos operativos; os grupos de pequenas usinas (Tipo III) não têm relacionamento com o ONS e os valores são previsões de geração. Essas linhas não têm `codigo_ons_usina`: em 2026-10 são 87.048 linhas de 537.384 sem `codigo_ons_usina`; use `nome_usina` junto na chave.
- Volume: um mês de 2026 tem mais de 500 mil linhas; filtre por `ano` e `mes` antes de agregar.

## Exemplos

Geração média por tipo de usina em 2026-10, em MWmed.

```python
import duckdb

duckdb.sql("""
    SELECT nome_tipo_usina, round(sum(geracao_mwmed) / count(DISTINCT data_hora_referencia), 0) AS geracao_media_mwmed
    FROM read_parquet('lake/ons/geracao-usina-2/**/*.parquet', hive_partitioning = true, union_by_name = true)
    WHERE ano = 2026 AND mes = 10
    GROUP BY 1
    ORDER BY 2 DESC
""").show()
```

## Referências

- Conjunto no portal de dados abertos do ONS: https://dados.ons.org.br/dataset/geracao-usina-2
- Dicionário de dados (PDF): https://ons-aws-prod-opendata.s3.amazonaws.com/dataset/geracao_usina_2_ho/DicionarioDados_GeracaoPorUsina.pdf
- Programa de dados abertos da AWS com o catálogo do ONS: https://registry.opendata.aws/ons-opendata-portal/
