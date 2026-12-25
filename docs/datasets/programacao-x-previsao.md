---
dataset:
  id: programacao-x-previsao
  fonte: ons
  titulo: "Previsão Versus Programado - Eólicas e Solares (ONS)"
  resumo: "Previsão e programação de geração das usinas eólicas e solares por patamar de meia hora, em MW, por usina do PDP. Um arquivo por dia."
  orgao: Operador Nacional do Sistema Elétrico (ONS)
  pagina_oficial: https://dados.ons.org.br/dataset/programacao_x_previsao
  licenca: "Creative Commons Atribuição (CC BY), conforme o portal de dados abertos do ONS: https://dados.ons.org.br/dataset/programacao_x_previsao"
  periodicidade: "diária (um arquivo por dia de programação)"
  cobertura: {inicio: "2024-10", fim: em-curso}
  unidade: "uma usina eólica ou solar, no cadastro do PDP, num patamar de meia hora de um dia de programação"
  granularidade: {espacial: "usina do PDP", temporal: "patamar de meia hora (48 por dia)"}
  formato_bruto: "arquivos Parquet (ou CSV com ponto e vírgula) no bucket público S3 do ONS, um por dia"
  lake: {estado: convertido, particoes: [ano, mes], chave: [data_programacao, numero_patamar, codigo_usina_pdp], colunas: 6}
  unidades_de_medida:
    previsao_mw: "MW"
    programado_mw: "MW"
  dados_pessoais: nenhum
  eras: []
  revisado_em: 2026-12-25
  versao_fetcher: 0.8.0
---

# Previsão Versus Programado - Eólicas e Solares

## Resumo

Previsão e programação de geração das usinas eólicas e solares por patamar de meia hora, em MW, por usina do PDP. Um arquivo por dia.

## Ficha técnica

<!-- gerado:ficha -->

| Campo | Valor |
|---|---|
| Dataset | `ons/programacao-x-previsao` |
| Órgão | Operador Nacional do Sistema Elétrico (ONS) |
| Página oficial | https://dados.ons.org.br/dataset/programacao_x_previsao |
| Licença | Creative Commons Atribuição (CC BY), conforme o portal de dados abertos do ONS: https://dados.ons.org.br/dataset/programacao_x_previsao |
| Periodicidade | diária (um arquivo por dia de programação) |
| Cobertura | 2024-10 a em-curso |
| Unidade (uma linha) | uma usina eólica ou solar, no cadastro do PDP, num patamar de meia hora de um dia de programação |
| Granularidade | espacial: usina do PDP; temporal: patamar de meia hora (48 por dia) |
| Formato bruto | arquivos Parquet (ou CSV com ponto e vírgula) no bucket público S3 do ONS, um por dia |
| Estado no lake | convertido |
| Partições | `ano`, `mes` |
| Chave | `data_programacao`, `numero_patamar`, `codigo_usina_pdp` |
| Colunas | 6 |
| Unidades de medida | `previsao_mw`: MW; `programado_mw`: MW |
| Dados pessoais | nenhum |
| Eras | nenhuma |
| Revisado em | 2026-12-25 |
| Versão do fetcher | 0.8.0 |

## Origem e coleta

- Fonte: Portal de Dados Abertos do ONS (conjunto `programacao_x_previsao`, https://dados.ons.org.br/dataset/programacao_x_previsao). Os arquivos ficam no bucket público S3 do ONS, em `dataset/programacao_x_previsao/`.
- O ONS publica um arquivo por dia, com o prefixo `PROGRAMACAO_X_PREVISAO` (`PROGRAMACAO_X_PREVISAO_AAAA_MM_DD.parquet`), cada um também em CSV e em XLSX. Listagem do bucket em 2026-12-25: 814 dias, de 2024-10-01 a 2026-12-25; sem arquivo em 2025-02-14 e 2025-03-26 (2 dias).
- A lista de dias vem da listagem do bucket a cada execução: o fetcher não tem primeiro nem último dia no código. A primeira execução baixa o histórico todo (814 arquivos Parquet, 114 MB); as seguintes baixam só os dias que faltam e os que o ONS regravou (o `Last-Modified` do bucket é o critério de frescor, como nos outros conjuntos).
- No bruto, o arquivo fica em `programacao-x-previsao/programacao-x-previsao_AAAA-MM-DD@AAAAMMDD.parquet`; o carimbo é a data do `Last-Modified` do objeto no bucket. Um dia que o ONS regrava com outra data de `Last-Modified` vira versão nova ao lado da anterior, e o lake converte a mais recente. Limitação conhecida: o carimbo tem a resolução de um dia (data em UTC), então uma regravação no mesmo dia (UTC) do `Last-Modified` já baixado não cria versão nova. Se o tamanho é o mesmo, a versão nova não é baixada; se o tamanho é diferente, o arquivo de mesmo nome é regravado no lugar. O conjunto é o próprio grupo e a própria pasta (`sync programacao-x-previsao`); os apelidos `programacao-por-dia` (os cinco diários da programação), `dessem` (os dois balanços) e `programacao-da-operacao` o incluem.
- O dicionário de dados do ONS (PDF e JSON) fica no mesmo diretório e o fetcher não o baixa; as descrições da seção Variáveis vêm do JSON do dicionário, conferidas contra os valores observados.
- Dicionário de dados em PDF: https://ons-aws-prod-opendata.s3.amazonaws.com/dataset/programacao_x_previsao/DicionarioDados_Programado_x_Previsao_EolicaSolar.pdf

## Conteúdo

- Unidade de análise: uma usina do PDP num patamar de meia hora (1 a 48) de um dia de programação.
- 814 arquivos convertidos, de 2024-10-01 a 2026-12-25, com 21.506.448 linhas (de 23.904 a 30.912 por arquivo). São 714 códigos de usina no total e de 498 a 644 por dia. A fonte não tem arquivo em 2025-02-14 e 2025-03-26.
- O dia do arquivo é o mesmo `data_programacao` de todas as linhas, em todos os 814, e todos os dias têm os 48 patamares. Não há chave repetida (dia, patamar e usina) nem valor nulo.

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
| `data_programacao` | `dat_programacao` | data | Dia da programação diária a que o registro se refere (no dicionário do ONS, "Data de Referência da Programação Diária"). É o mesmo dia do nome do arquivo em todos os arquivos conferidos. | — | 2024-10 a 2026-12 |
| `numero_patamar` | `num_patamar` | inteiro | Número do patamar da programação, de 1 a 48: cada dia tem 48 patamares de meia hora. Dedução, que o dicionário do ONS não confirma (diz só "Número do Patamar"): o patamar 1 é o intervalo de 00:00 a 00:30, porque a geração fotovoltaica do balanço é zero nos patamares 1 e 48 e tem o pico entre o 23 e o 27, e a demanda tem o mínimo no 9 e o máximo no 40. | — | 2024-10 a 2026-12 |
| `codigo_usina_pdp` | `cod_usinapdp` | texto | Código da usina no PDP (no dicionário do ONS, "Código da Usina no PDP"; o ONS não expande a sigla), que a fonte completa com espaços à direita até 12 posições (`RFMNR       `); o lake o grava sem espaços nas pontas (`RFMNR`). Com o dia e o patamar, identifica a linha (nenhuma repetição nos arquivos conferidos). | — | 2024-10 a 2026-12 |
| `nome_usina_pdp` | `nom_usinapdp` | texto | Nome da usina no PDP, como o ONS publica (`CJ MONTE DO RONCA`), que a fonte completa com espaços à direita até 30 posições; o lake o grava sem espaços nas pontas. O nome de um mesmo código muda entre arquivos em 38 dos 714 códigos. | — | 2024-10 a 2026-12 |
| `previsao_mw` | `val_previsao` | número | Valor previsto de geração da usina eólica ou solar no patamar, em MW (no dicionário do ONS, "Valor Previsto em MW"). | MW | 2024-10 a 2026-12 |
| `programado_mw` | `val_programado` | número | Valor programado de geração da usina eólica ou solar no patamar, em MW (no dicionário do ONS, "Valor Programado em MW"). É menor que a previsão em 8,5% das linhas e maior em 7.272 delas (0,03%). | MW | 2024-10 a 2026-12 |

## No lake

- Dataset `ons/programacao-x-previsao`, particionado por `ano`, `mes` (o ano e o mês do dia, do nome do arquivo); um Parquet por dia (`ano=AAAA/mes=M/programacao-x-previsao_AAAA-MM-DD.parquet`), de modo que cada mês tem até 31 arquivos.
- Os nomes e os tipos das colunas vêm do contrato de colunas do fetcher (`contratos/programacao-x-previsao.columns.toml`), que guarda também o nome de cada coluna no arquivo do ONS (`nome_na_fonte`). O conversor lê o Parquet (ou o CSV, `;`, todo como texto) e grava o Parquet tipado, igual em todos os arquivos: medidas como `double`, o dia como `date`, o patamar como `int32` e códigos como texto. Uma coluna nova no arquivo do ONS faz a conversão falhar, com o nome da coluna, até o contrato a declarar.
- Dataset novo: não há nomes anteriores a mapear.
- A partição vem do nome do arquivo (`PROGRAMACAO_X_PREVISAO_AAAA_MM_DD`) e não é uma coluna do Parquet; coincide com o ano e o mês de `data_programacao` em todos os arquivos convertidos.
- O dia é uma coluna, não uma partição: com um Parquet por dia, a leitura de um dia só abre um arquivo.
- O texto é gravado sem espaços nas pontas (o bruto preserva o original); o texto que fica vazio depois de aparar vira nulo.

## Cuidados de uso

- `codigo_usina_pdp` e `nome_usina_pdp` vêm com espaços à direita no bruto (12 e 30 posições); o lake os grava sem eles (`'RFMNR'`). O PDP não é expandido pelo dicionário.
- O programado é menor que a previsão em 8,5% das linhas e maior em 7.272 (0,03%). Que a diferença seja corte de geração (restrição) é dedução, não consta na fonte.
- 38 dos 714 códigos mudam de nome entre arquivos; junte por `codigo_usina_pdp`.
- O arquivo de 2025-05-31 foi republicado pelo ONS em 2025-06-04 em outra forma (o dia como inteiro `20250531`, o patamar como inteiro de 64 bits e as medidas como número); o contrato lê as duas formas e o Parquet do lake sai igual.
- O patamar é de meia hora e o patamar 1 começa à meia-noite (dedução; ver o `balanco-dessem-detalhe`).

## Exemplos

Razão entre o programado e o previsto, por mês.

```python
import duckdb

duckdb.sql("""
SELECT ano, mes, round(sum(programado_mw) / sum(previsao_mw), 4) AS programado_sobre_previsao
FROM read_parquet('lake/ons/programacao-x-previsao/**/*.parquet', hive_partitioning = true, union_by_name = true)
WHERE previsao_mw > 0
GROUP BY 1, 2 ORDER BY 1, 2
""").show()
```

## Referências

- Conjunto no portal de dados abertos do ONS: https://dados.ons.org.br/dataset/programacao_x_previsao
- Dicionário de dados (PDF): https://ons-aws-prod-opendata.s3.amazonaws.com/dataset/programacao_x_previsao/DicionarioDados_Programado_x_Previsao_EolicaSolar.pdf
- Programa de dados abertos da AWS com o catálogo do ONS: https://registry.opendata.aws/ons-opendata-portal/
