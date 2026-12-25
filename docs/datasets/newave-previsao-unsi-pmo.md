---
dataset:
  id: newave-previsao-unsi-pmo
  fonte: ons
  titulo: "NEWAVE - Previsão de Geração das Usinas Não Simuladas Individualmente do PMO (ONS)"
  resumo: "Previsão mensal de geração das usinas não simuladas individualmente (UNSI), por usina, subsistema, tipo de fonte, UF, patamar de carga e mês de referência, em MWmed, usada como insumo do deck do NEWAVE no PMO."
  orgao: Operador Nacional do Sistema Elétrico (ONS)
  pagina_oficial: https://dados.ons.org.br/dataset/newave-previsao-unsi-pmo
  licenca: "Creative Commons Atribuição (CC BY), conforme o portal de dados abertos do ONS: https://dados.ons.org.br/dataset/newave-previsao-unsi-pmo"
  periodicidade: "mensal (uma edição do PMO por mês)"
  cobertura: {inicio: "2025-12", fim: em-curso}
  unidade: "a previsão de geração de uma usina, num patamar de carga e num mês de referência, numa edição do PMO"
  granularidade: {espacial: "usina (ou bloco de usinas), com subsistema e UF", temporal: "mensal (um mês de referência por linha, até 49 meses a frente)"}
  formato_bruto: "arquivos Parquet (ou CSV com ponto e vírgula) no bucket público S3 do ONS, um por edição do PMO"
  lake: {estado: convertido, particoes: [ano, mes], chave: [ano, mes, nome_tipo_fonte, nome_usina, codigo_ceg, nome_patamar, data_mes_referencia], colunas: 9}
  unidades_de_medida:
    geracao_mwmed: "MWmed"
  dados_pessoais: nenhum
  eras: []
  revisado_em: 2026-12-25
  versao_fetcher: 0.8.0
---

# NEWAVE - Previsão de Geração das Usinas Não Simuladas Individualmente do PMO

## Resumo

Previsão mensal de geração das usinas não simuladas individualmente (UNSI), por usina, subsistema, tipo de fonte, UF, patamar de carga e mês de referência, em MWmed, usada como insumo do deck do NEWAVE no PMO.

## Ficha técnica

<!-- gerado:ficha -->

| Campo | Valor |
|---|---|
| Dataset | `ons/newave-previsao-unsi-pmo` |
| Órgão | Operador Nacional do Sistema Elétrico (ONS) |
| Página oficial | https://dados.ons.org.br/dataset/newave-previsao-unsi-pmo |
| Licença | Creative Commons Atribuição (CC BY), conforme o portal de dados abertos do ONS: https://dados.ons.org.br/dataset/newave-previsao-unsi-pmo |
| Periodicidade | mensal (uma edição do PMO por mês) |
| Cobertura | 2025-12 a em-curso |
| Unidade (uma linha) | a previsão de geração de uma usina, num patamar de carga e num mês de referência, numa edição do PMO |
| Granularidade | espacial: usina (ou bloco de usinas), com subsistema e UF; temporal: mensal (um mês de referência por linha, até 49 meses a frente) |
| Formato bruto | arquivos Parquet (ou CSV com ponto e vírgula) no bucket público S3 do ONS, um por edição do PMO |
| Estado no lake | convertido |
| Partições | `ano`, `mes` |
| Chave | `ano`, `mes`, `nome_tipo_fonte`, `nome_usina`, `codigo_ceg`, `nome_patamar`, `data_mes_referencia` |
| Colunas | 9 |
| Unidades de medida | `geracao_mwmed`: MWmed |
| Dados pessoais | nenhum |
| Eras | nenhuma |
| Revisado em | 2026-12-25 |
| Versão do fetcher | 0.8.0 |

## Origem e coleta

- Fonte: Portal de Dados Abertos do ONS (conjunto `newave-previsao-unsi-pmo`, https://dados.ons.org.br/dataset/newave-previsao-unsi-pmo). Os arquivos ficam no bucket público S3 do ONS, em `dataset/newave_previsao_unsi_pmo/`.
- O ONS publica um arquivo por edição do PMO, de 2025-12 a 2026-12, com o prefixo `NEWAVE_PREVISAO_UNSI_PMO` (`NEWAVE_PREVISAO_UNSI_PMO_AAAA_MM.parquet`), cada um também em CSV (50 a 64 MB) e em XLSX. Listagem do bucket em 2026-12-25: 13 arquivos Parquet, 13 CSV e 13 XLSX.
- O fetcher baixa o Parquet (2 a 2,4 MB por arquivo), o melhor formato; o CSV só entra se não houver Parquet.
- No bruto, o arquivo fica em `newave-previsao-unsi-pmo/newave-previsao-unsi-pmo_AAAA-MM@AAAAMMDD.parquet`; o carimbo é a data do `Last-Modified` do objeto no bucket e o lake converte a versão mais recente. O conjunto é o próprio grupo e a própria pasta (`sync newave-previsao-unsi-pmo`); o apelido `pmo` baixa todos os conjuntos do PMO e do NEWAVE.
- O dicionário de dados do ONS (PDF e JSON) fica no mesmo diretório e o fetcher não o baixa; as descrições da seção Variáveis vêm do JSON do dicionário, conferidas contra os valores observados.
- Dicionário de dados em PDF: https://ons-aws-prod-opendata.s3.amazonaws.com/dataset/newave_previsao_unsi_pmo/DicionarioDados_NEWAVE_PrevisaoUNSIPMO.pdf

## Conteúdo

- Unidade de análise: a previsão de geração de uma usina (ou bloco de usinas) num patamar de carga e num mês de referência, numa edição do PMO.
- 13 arquivos convertidos, de 2025-12 a 2026-12: entre 602.265 e 767.947 linhas por arquivo e 8.725.296 linhas no total. Os meses de referência vão de 2025-12-01 a 2030-12-01.
- Os quatro patamares de carga: `0_Medio` (média do mês), `1_Pesado`, `2_Media` e `3_Leve`.

## Variáveis

<!-- gerado:legenda-variaveis -->

Cada linha é uma coluna do Parquet do lake, na ordem do arquivo.

- **Coluna no lake**: o nome gravado no arquivo, já padronizado. **Na fonte**: o cabeçalho com que a fonte publica a coluna.
- **Tipo**: o tipo declarado no contrato de colunas. O valor é convertido na carga e gravado já com esse tipo (`texto`, `inteiro`, `decimal`, `número`, `data`, `data e hora`, `hora` ou `lógico`); `decimal` guarda o valor exato, sem arredondamento de ponto flutuante. As datas e horas são lidas no formato da fonte e gravadas no padrão do lake.
- **Nulos**: o campo vazio e os marcadores de ausência que o contrato declara (as sentinelas) viram nulo. O valor que não converte ao tipo também vira nulo e é contado no rodapé do Parquet; se passa do limite do contrato, a carga falha em vez de gravar dado ruim.
- **Unidade / códigos**: a unidade de medida da coluna ou o significado dos códigos; `—` quando o contrato não informa.
- **Período**: o primeiro e o último período, nas partições do lake, em que a coluna aparece; `—` quando o dataset não tem partição de período.

<!-- /gerado:legenda-variaveis -->

Descrições do dicionário de dados do ONS (JSON publicado com o conjunto), adaptadas ao contrato de colunas. Os nomes do lake seguem o glossário do lake e vêm do contrato (`contratos/<dataset>.columns.toml`); a coluna 'Na fonte' mostra o nome da coluna no arquivo do ONS.

| Coluna no lake | Na fonte | Tipo | Descrição | Unidade / códigos | Período |
|---|---|---|---|---|---|
| `codigo_pmo` | `cod_pmo` | texto | Código da edição do Programa Mensal da Operação (PMO) a que o arquivo se refere, no formato `AAAA-MM`. É o mesmo mês do nome do arquivo. | — | 2025-12 a 2026-12 |
| `nome_tipo_fonte` | `tip_fonte` | texto | Tipo da fonte das usinas não simuladas individualmente: `EOL`, `PCH`, `UFV`, `PCT` e as respectivas parcelas de micro e minigeração distribuída (`EOL MMGD`, `PCH MMGD`, `PCT MMGD`, `UFV MMGD`). | — | 2025-12 a 2026-12 |
| `sigla_subsistema` | `sgl_subsistema` | texto | Sigla do subsistema da usina no modelo NEWAVE: `N` (Norte), `NE` (Nordeste), `S` (Sul) e `SE/CO` (Sudeste/Centro-Oeste, que as demais séries do ONS chamam `SE`). | — | 2025-12 a 2026-12 |
| `nome_usina` | `nom_usina` | texto | Nome da usina (ou do bloco de usinas), como o ONS publica; a caixa varia entre registros. | — | 2025-12 a 2026-12 |
| `codigo_ceg` | `cod_ceg` | texto | Código do Empreendimento de Geração (CEG) da ANEEL (`EOL.CV.MA.033686-6.01`). Os blocos de micro e minigeração distribuída trazem um código convencional (`MMGD.PCT.AL.999998-D.VV`) e uma usina eólica traz `99999`. | — | 2025-12 a 2026-12 |
| `sigla_uf` | `sgl_uf` | texto | Sigla da unidade da federação da usina. | — | 2025-12 a 2026-12 |
| `nome_patamar` | `nom_patamar` | texto | Patamar de carga do NEWAVE, com o número na frente: `0_Medio` (média do mês), `1_Pesado`, `2_Media` e `3_Leve`. | — | 2025-12 a 2026-12 |
| `data_mes_referencia` | `dat_referencia` | data | Mês de referência da previsão (primeiro dia do mês). | — | 2025-12 a 2026-12 |
| `geracao_mwmed` | `val_geracaomwmed` | número | Previsão mensal de geração da usina no patamar de carga, em MWmed. Nulo em parte das linhas, só de usinas eólicas (`EOL`) nos arquivos coletados. | MWmed | 2025-12 a 2026-12 |

## No lake

- Dataset `ons/newave-previsao-unsi-pmo`, particionado por `ano`, `mes` (o ano e o mês da edição do PMO, do nome do arquivo); um Parquet por arquivo de origem.
- Os nomes e os tipos das colunas vêm do contrato de colunas do fetcher (`contratos/newave-previsao-unsi-pmo.columns.toml`), que guarda também o nome de cada coluna no arquivo do ONS (`nome_na_fonte`). O conversor lê o Parquet (ou o CSV, `;`, todo como texto) e grava o Parquet tipado, igual em todos os arquivos: números como `double`, datas como `date` e códigos como texto. Uma coluna nova no arquivo do ONS faz a conversão falhar, com o nome da coluna, até o contrato a declarar.
- Dataset novo: não há nomes anteriores a mapear.
- A partição vem do nome do arquivo (`NEWAVE_PREVISAO_UNSI_PMO_AAAA_MM`) e não é uma coluna do Parquet; coincide com `codigo_pmo`.
- O texto é gravado sem espaços nas pontas (o bruto preserva o original); o texto que fica vazio depois de aparar vira nulo.

## Cuidados de uso

- **A fonte repete linhas.** Cada arquivo tem de 2.240 a 5.040 linhas repetidas na combinação usina, patamar e mês; o lake as preserva. Descarte-as (`DISTINCT`) antes de somar.
- `geracao_mwmed` é nulo em parte das linhas de usinas eólicas (`EOL`) (61.164 linhas nos 13 arquivos); o lake grava nulo, sem inventar zero.
- `sigla_subsistema` usa `SE/CO` para o Sudeste/Centro-Oeste, e as demais séries do ONS usam `SE`.
- `codigo_ceg` nem sempre é um CEG da ANEEL: os blocos de micro e minigeração distribuída trazem um código convencional (`MMGD.PCT.AL.999998-D.VV`) e uma usina eólica traz `99999`.
- Os patamares levam o número na frente e a grafia varia entre conjuntos do NEWAVE (`0_Medio` aqui; `0_Média` nos resultados).

## Exemplos

Previsão de geração (patamar médio, soma das linhas da fonte) para janeiro de 2027 na edição 2026-12 do PMO, por tipo de fonte.

```python
import duckdb

duckdb.sql("""
SELECT nome_tipo_fonte, round(sum(geracao_mwmed)) AS geracao_mwmed
FROM read_parquet('lake/ons/newave-previsao-unsi-pmo/**/*.parquet', hive_partitioning = true, union_by_name = true)
WHERE ano = 2026 AND mes = 12 AND nome_patamar = '0_Medio' AND data_mes_referencia = DATE '2027-01-01'
GROUP BY 1 ORDER BY 2 DESC
""").show()
```

## Referências

- Conjunto no portal de dados abertos do ONS: https://dados.ons.org.br/dataset/newave-previsao-unsi-pmo
- Dicionário de dados (PDF): https://ons-aws-prod-opendata.s3.amazonaws.com/dataset/newave_previsao_unsi_pmo/DicionarioDados_NEWAVE_PrevisaoUNSIPMO.pdf
- Programa de dados abertos da AWS com o catálogo do ONS: https://registry.opendata.aws/ons-opendata-portal/
