---
dataset:
  id: cmo-semanal
  fonte: ons
  titulo: "CMO Semanal (ONS)"
  resumo: "Custo Marginal de Operação (CMO) semanal por subsistema e patamar de carga, estimado pelo modelo Decomp: o custo de atender a mais uma unidade de carga no SIN."
  orgao: Operador Nacional do Sistema Elétrico (ONS)
  pagina_oficial: https://dados.ons.org.br/dataset/cmo-semanal
  licenca: "Creative Commons Atribuição (CC BY), conforme o portal de dados abertos do ONS: https://dados.ons.org.br/dataset/cmo-semanal"
  periodicidade: "diária (o ONS atualiza duas vezes ao dia)"
  cobertura: {inicio: 2005, fim: em-curso}
  unidade: "o CMO de um subsistema em uma semana operativa"
  granularidade: {espacial: "subsistema (Norte, Nordeste, Sul e Sudeste/Centro-Oeste)", temporal: "semanal"}
  formato_bruto: "arquivos Parquet (ou CSV com ponto e vírgula, quando não há Parquet) no bucket público S3 do ONS, um por ano"
  lake: {estado: convertido, particoes: [ano], chave: [ano, sigla_subsistema, data_referencia_semana_operativa], colunas: 7}
  unidades_de_medida:
    valor_custo_marginal_operacao_medio_semanal: "R$/MWh"
    valor_custo_marginal_operacao_patamar_leve: "R$/MWh"
    valor_custo_marginal_operacao_patamar_medio: "R$/MWh"
    valor_custo_marginal_operacao_patamar_pesado: "R$/MWh"
  dados_pessoais: nenhum
  eras: []
  revisado_em: 2026-12-25
  versao_fetcher: 0.8.0
---

# CMO Semanal

## Resumo

Custo Marginal de Operação (CMO) semanal por subsistema e patamar de carga, estimado pelo modelo Decomp: o custo de atender a mais uma unidade de carga no SIN.

## Ficha técnica

<!-- gerado:ficha -->

| Campo | Valor |
|---|---|
| Dataset | `ons/cmo-semanal` |
| Órgão | Operador Nacional do Sistema Elétrico (ONS) |
| Página oficial | https://dados.ons.org.br/dataset/cmo-semanal |
| Licença | Creative Commons Atribuição (CC BY), conforme o portal de dados abertos do ONS: https://dados.ons.org.br/dataset/cmo-semanal |
| Periodicidade | diária (o ONS atualiza duas vezes ao dia) |
| Cobertura | 2005 a em-curso |
| Unidade (uma linha) | o CMO de um subsistema em uma semana operativa |
| Granularidade | espacial: subsistema (Norte, Nordeste, Sul e Sudeste/Centro-Oeste); temporal: semanal |
| Formato bruto | arquivos Parquet (ou CSV com ponto e vírgula, quando não há Parquet) no bucket público S3 do ONS, um por ano |
| Estado no lake | convertido |
| Partições | `ano` |
| Chave | `ano`, `sigla_subsistema`, `data_referencia_semana_operativa` |
| Colunas | 7 |
| Unidades de medida | `valor_custo_marginal_operacao_medio_semanal`: R$/MWh; `valor_custo_marginal_operacao_patamar_leve`: R$/MWh; `valor_custo_marginal_operacao_patamar_medio`: R$/MWh; `valor_custo_marginal_operacao_patamar_pesado`: R$/MWh |
| Dados pessoais | nenhum |
| Eras | nenhuma |
| Revisado em | 2026-12-25 |
| Versão do fetcher | 0.8.0 |

## Origem e coleta

- Fonte: Portal de Dados Abertos do ONS (conjunto `cmo-semanal`, https://dados.ons.org.br/dataset/cmo-semanal). Os arquivos ficam no bucket público S3 do ONS, em `dataset/cmo_se/`.
- O ONS publica um arquivo por ano com o prefixo `CMO_SEMANAL` (`CMO_SEMANAL_AAAA.parquet`), cada um também em CSV e em XLSX. Listagem do bucket em 2026-11-15: 22 arquivos Parquet e 22 CSV, de 2005 a 2026.
- No bruto, o arquivo fica em `precos/cmo-semanal_AAAA@AAAAMMDD.<extensão>`; o carimbo é a data do `Last-Modified` do objeto no bucket e o lake converte a versão mais recente.
- O dicionário de dados do ONS (PDF e JSON) fica no mesmo diretório e o fetcher não o baixa; as descrições da seção Variáveis vêm do JSON do dicionário, conferidas contra os valores observados.

## Conteúdo

- Unidade de análise: o CMO de um subsistema em uma semana operativa.
- 22 arquivos convertidos (todos os publicados), de 2005 a 2026: 208 linhas no primeiro e 188 no último; 4.568 linhas no total. O arquivo do ano corrente cresce a cada atualização.

## Variáveis

Descrições do dicionário de dados do ONS (JSON publicado com o conjunto), adaptadas ao contrato de colunas. Os nomes do lake seguem o glossário do lake e vêm do contrato (`contratos/<dataset>.columns.toml`); a coluna 'Na fonte' mostra o nome da coluna no arquivo do ONS.

| Coluna no lake | Na fonte | Tipo | Descrição | Unidade / códigos | Período |
|---|---|---|---|---|---|
| `sigla_subsistema` | `id_subsistema` | texto | Sigla do subsistema do Sistema Interligado Nacional (SIN): N (Norte), NE (Nordeste), S (Sul) e SE (Sudeste/Centro-Oeste). Em parte dos arquivos a fonte completa a sigla de uma letra com um espaço no fim (`N `); o lake a grava sem espaços nas pontas (`N`). | — | 2005 a 2026 |
| `nome_subsistema` | `nom_subsistema` | texto | Nome do subsistema do SIN, como o ONS publica. A caixa varia entre arquivos (`NORDESTE`, `Nordeste`); o espaço no fim que a fonte traz em parte deles (`NORDESTE       `) não vai para o lake. | — | 2005 a 2026 |
| `data_referencia_semana_operativa` | `din_instante` | data | Data de referência da semana operativa do PMO; os valores caem sempre numa sexta-feira. | — | 2005 a 2026 |
| `valor_custo_marginal_operacao_medio_semanal` | `val_cmomediasemanal` | decimal | Custo marginal de operação (CMO), em R$/MWh, médio da semana. | R$/MWh | 2005 a 2026 |
| `valor_custo_marginal_operacao_patamar_leve` | `val_cmoleve` | decimal | Custo marginal de operação (CMO), em R$/MWh, no patamar de carga leve. | R$/MWh | 2005 a 2026 |
| `valor_custo_marginal_operacao_patamar_medio` | `val_cmomedia` | decimal | Custo marginal de operação (CMO), em R$/MWh, no patamar de carga média. | R$/MWh | 2005 a 2026 |
| `valor_custo_marginal_operacao_patamar_pesado` | `val_cmopesada` | decimal | Custo marginal de operação (CMO), em R$/MWh, no patamar de carga pesada. | R$/MWh | 2005 a 2026 |

## No lake

- Dataset `ons/cmo-semanal`, particionado por `ano`; um Parquet por arquivo de origem.
- Os nomes e os tipos das colunas vêm do contrato de colunas do fetcher (`contratos/cmo-semanal.columns.toml`), que guarda também o nome de cada coluna no arquivo do ONS (`nome_na_fonte`). O conversor lê o Parquet ou o CSV (`;`, UTF-8 ou ISO-8859-1; o CSV todo como texto) e grava o Parquet tipado, igual em todos os anos: números como `double` (ou `decimal(18,2)` nos preços), datas como `date`, instantes como `timestamp` sem fuso (horário de Brasília) e códigos como texto. Os números que o ONS publica como texto (oito casas decimais, zero como `0E-8`) e o texto vazio nas colunas numéricas (nulo) passam pelo mesmo contrato. Uma coluna nova no arquivo do ONS faz a conversão falhar, com o nome da coluna, até o contrato a declarar.
- Nomes anteriores (lake gerado antes do contrato de colunas; reconstruir a fonte, não reconverter por cima): `id_subsistema` → `sigla_subsistema`; `nom_subsistema` → `nome_subsistema`; `din_instante` → `data_referencia_semana_operativa`; `val_cmomediasemanal` → `valor_custo_marginal_operacao_medio_semanal`; `val_cmoleve` → `valor_custo_marginal_operacao_patamar_leve`; `val_cmomedia` → `valor_custo_marginal_operacao_patamar_medio`; `val_cmopesada` → `valor_custo_marginal_operacao_patamar_pesado`.
- A partição vem do nome do arquivo (`CMO_SEMANAL_AAAA`) e não é uma coluna do Parquet.
- O texto é gravado sem espaços nas pontas (o bruto preserva o original); o texto que fica vazio depois de aparar vira nulo.

## Cuidados de uso

- **Cada arquivo é a série do período, com o ano corrente em atualização.** O ONS reenvia o arquivo do ano (ou do mês) corrente e avisa que os dados passam por consistência; valores já publicados podem mudar. Reconverta depois de cada atualização antes de fechar um período.
- A descrição oficial de `valor_custo_marginal_operacao_medio_semanal` diz 'R$/MW'; as demais colunas dizem 'R$/MWh'. O valor é um preço por unidade de energia: trate todas como R$/MWh.
- O ONS avisa que os dados passam por consistência recorrente e podem ser atualizados depois de publicados.

## Exemplos

CMO médio semanal por subsistema em 2026, por mês, em R$/MWh.

```python
import duckdb

duckdb.sql("""
    SELECT sigla_subsistema, date_trunc('month', data_referencia_semana_operativa) AS mes,
           round(avg(valor_custo_marginal_operacao_medio_semanal), 2) AS cmo_medio
    FROM read_parquet('lake/ons/cmo-semanal/**/*.parquet', hive_partitioning = true, union_by_name = true)
    WHERE ano = 2026
    GROUP BY 1, 2
    ORDER BY 1, 2
""").show()
```

## Referências

- Conjunto no portal de dados abertos do ONS: https://dados.ons.org.br/dataset/cmo-semanal
- Dicionário de dados (PDF): https://ons-aws-prod-opendata.s3.amazonaws.com/dataset/cmo_se/DicionarioDados_Cmo_Semanal.pdf
- Programa de dados abertos da AWS com o catálogo do ONS: https://registry.opendata.aws/ons-opendata-portal/
