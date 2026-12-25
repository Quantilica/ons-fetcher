---
dataset:
  id: balanco-dessem-detalhe
  fonte: ons
  titulo: "DESSEM - Balanço de Energia Detalhado (ONS)"
  resumo: "Balanço de energia da programação diária do modelo DESSEM, por subsistema e por patamar de meia hora: a demanda, a geração por fonte (hidráulica, PCH, térmica, PCT, eólica, fotovoltaica e MMGD) e o consumo das usinas elevatórias, em MW. Um arquivo por dia."
  orgao: Operador Nacional do Sistema Elétrico (ONS)
  pagina_oficial: https://dados.ons.org.br/dataset/balanco_dessem_detalhe
  licenca: "Creative Commons Atribuição (CC BY), conforme o portal de dados abertos do ONS: https://dados.ons.org.br/dataset/balanco_dessem_detalhe"
  periodicidade: "diária (um arquivo por dia de programação)"
  cobertura: {inicio: "2025-05", fim: em-curso}
  unidade: "a demanda e a geração por fonte de um subsistema num patamar de meia hora de um dia de programação"
  granularidade: {espacial: "subsistema (N, NE, S, SE)", temporal: "patamar de meia hora (48 por dia)"}
  formato_bruto: "arquivos Parquet (ou CSV com ponto e vírgula) no bucket público S3 do ONS, um por dia"
  lake: {estado: convertido, particoes: [ano, mes], chave: [data_programacao, numero_patamar, sigla_subsistema], colunas: 12}
  unidades_de_medida:
    demanda_mw: "MW"
    geracao_hidraulica_mw: "MW"
    geracao_pch_mw: "MW"
    geracao_termica_mw: "MW"
    geracao_pct_mw: "MW"
    geracao_eolica_mw: "MW"
    geracao_fotovoltaica_mw: "MW"
    geracao_mmgd_mw: "MW"
    consumo_elevatoria_mw: "MW"
  dados_pessoais: nenhum
  eras: []
  revisado_em: 2026-12-25
  versao_fetcher: 0.7.0
---

# DESSEM - Balanço de Energia Detalhado

## Resumo

Balanço de energia da programação diária do modelo DESSEM, por subsistema e por patamar de meia hora: a demanda, a geração por fonte (hidráulica, PCH, térmica, PCT, eólica, fotovoltaica e MMGD) e o consumo das usinas elevatórias, em MW. Um arquivo por dia.

## Ficha técnica

<!-- gerado:ficha -->

| Campo | Valor |
|---|---|
| Dataset | `ons/balanco-dessem-detalhe` |
| Órgão | Operador Nacional do Sistema Elétrico (ONS) |
| Página oficial | https://dados.ons.org.br/dataset/balanco_dessem_detalhe |
| Licença | Creative Commons Atribuição (CC BY), conforme o portal de dados abertos do ONS: https://dados.ons.org.br/dataset/balanco_dessem_detalhe |
| Periodicidade | diária (um arquivo por dia de programação) |
| Cobertura | 2025-05 a em-curso |
| Unidade (uma linha) | a demanda e a geração por fonte de um subsistema num patamar de meia hora de um dia de programação |
| Granularidade | espacial: subsistema (N, NE, S, SE); temporal: patamar de meia hora (48 por dia) |
| Formato bruto | arquivos Parquet (ou CSV com ponto e vírgula) no bucket público S3 do ONS, um por dia |
| Estado no lake | convertido |
| Partições | `ano`, `mes` |
| Chave | `data_programacao`, `numero_patamar`, `sigla_subsistema` |
| Colunas | 12 |
| Unidades de medida | `demanda_mw`: MW; `geracao_hidraulica_mw`: MW; `geracao_pch_mw`: MW; `geracao_termica_mw`: MW; `geracao_pct_mw`: MW; `geracao_eolica_mw`: MW; `geracao_fotovoltaica_mw`: MW; `geracao_mmgd_mw`: MW; `consumo_elevatoria_mw`: MW |
| Dados pessoais | nenhum |
| Eras | nenhuma |
| Revisado em | 2026-12-25 |
| Versão do fetcher | 0.7.0 |

## Origem e coleta

- Fonte: Portal de Dados Abertos do ONS (conjunto `balanco_dessem_detalhe`, https://dados.ons.org.br/dataset/balanco_dessem_detalhe). Os arquivos ficam no bucket público S3 do ONS, em `dataset/balanco_dessem_detalhe/`.
- O ONS publica um arquivo por dia, com o prefixo `BALANCO_DESSEM_DETALHE` (`BALANCO_DESSEM_DETALHE_AAAA_MM_DD.parquet`), cada um também em CSV e em XLSX. Listagem do bucket em 2026-12-25: 574 dias, de 2025-05-23 a 2026-12-25; sem arquivo em 2026-01-21, 2026-05-30, 2026-08-09, 2026-09-05, 2026-09-10, 2026-10-06, 2026-12-06 e 2026-12-23 (8 dias).
- A lista de dias vem da listagem do bucket a cada execução: o fetcher não tem primeiro nem último dia no código. A primeira execução baixa o histórico todo (574 arquivos Parquet, 13 MB); as seguintes baixam só os dias que faltam e os que o ONS regravou (o `Last-Modified` do bucket é o critério de frescor, como nos outros conjuntos).
- No bruto, o arquivo fica em `balanco-dessem-detalhe/balanco-dessem-detalhe_AAAA-MM-DD@AAAAMMDD.parquet`; o carimbo é a data do `Last-Modified` do objeto no bucket. Um dia que o ONS regrava com outra data de `Last-Modified` vira versão nova ao lado da anterior, e o lake converte a mais recente. Limitação conhecida: o carimbo tem a resolução de um dia (data em UTC), então uma regravação no mesmo dia (UTC) do `Last-Modified` já baixado não cria versão nova. Se o tamanho é o mesmo, a versão nova não é baixada; se o tamanho é diferente, o arquivo de mesmo nome é regravado no lugar. O conjunto é o próprio grupo e a própria pasta (`sync balanco-dessem-detalhe`); os apelidos `programacao-por-dia` (os cinco diários da programação), `dessem` (os dois balanços) e `programacao-da-operacao` o incluem.
- O dicionário de dados do ONS (PDF e JSON) fica no mesmo diretório e o fetcher não o baixa; as descrições da seção Variáveis vêm do JSON do dicionário, conferidas contra os valores observados.
- Dicionário de dados em PDF: https://ons-aws-prod-opendata.s3.amazonaws.com/dataset/balanco_dessem_detalhe/DicionarioDados_Balanco_Dessem_Detalhe.pdf

## Conteúdo

- Unidade de análise: um subsistema (`N`, `NE`, `S` ou `SE`) num patamar de meia hora (1 a 48) de um dia de programação. A fonte publica a programação do dia no dia anterior na maior parte dos arquivos (o `Last-Modified` do bucket é a véspera em 497 dos 574).
- 574 arquivos convertidos, de 2025-05-23 a 2026-12-25, com 107.981 linhas (192 por dia completo: 4 subsistemas e 48 patamares; de 16 a 192 por arquivo). A fonte não tem arquivo em 8 dias (2026-01-21, 2026-05-30, 2026-08-09, 2026-09-05, 2026-09-10, 2026-10-06, 2026-12-06 e 2026-12-23); o fetcher não os inventa.
- O dia do arquivo é o mesmo `data_programacao` de todas as linhas, em todos os 574. Não há chave repetida (dia, patamar e subsistema) nem valor nulo.

## Variáveis

<!-- gerado:legenda-variaveis -->

Cada linha é uma coluna do Parquet do lake, na ordem do arquivo.

- **Coluna no lake**: o nome gravado no arquivo, já padronizado. **Na fonte**: o cabeçalho com que a fonte publica a coluna; quando há mais de um, a fonte mudou o nome ao longo do tempo e todos levam à mesma coluna do lake.
- **Tipo**: o tipo declarado no contrato de colunas. O valor é convertido na carga e gravado já com esse tipo (`texto`, `inteiro`, `decimal`, `número`, `data`, `data e hora`, `hora` ou `lógico`); `decimal` guarda o valor exato, sem arredondamento de ponto flutuante. As datas e horas são lidas no formato da fonte e gravadas no padrão do lake.
- **Nulos**: o campo vazio e os marcadores de ausência que o contrato declara (as sentinelas) viram nulo. O valor que não converte ao tipo também vira nulo e é contado no rodapé do Parquet; se passa do limite do contrato, a carga falha em vez de gravar dado ruim.
- **Unidade / códigos**: a unidade de medida da coluna ou o significado dos códigos; `—` quando o contrato não informa.
- **Período**: o primeiro e o último período, nas partições do lake, em que a coluna aparece; `—` quando o dataset não tem partição de período.

<!-- /gerado:legenda-variaveis -->

Descrições do dicionário de dados do ONS (JSON publicado com o conjunto), adaptadas ao contrato de colunas. Os nomes do lake seguem o glossário do lake e vêm do contrato (`contratos/<dataset>.columns.toml`); a coluna 'Na fonte' mostra o nome da coluna no arquivo do ONS.

| Coluna no lake | Na fonte | Tipo | Descrição | Unidade / códigos | Período |
|---|---|---|---|---|---|
| `data_programacao` | `din_programacaodia` | data | Dia da programação diária a que o registro se refere (no dicionário do ONS, "Data de Referência da Programação Diária"). É o mesmo dia do nome do arquivo em todos os arquivos conferidos. | — | 2025-05 a 2026-12 |
| `numero_patamar` | `num_patamar` | inteiro | Número do patamar da programação, de 1 a 48: cada dia tem 48 patamares de meia hora. Dedução, que o dicionário do ONS não confirma (diz só "Número do Patamar"): o patamar 1 é o intervalo de 00:00 a 00:30, porque a geração fotovoltaica é zero nos patamares 1 e 48 e tem o pico entre o 23 e o 27, e a demanda tem o mínimo no 9 e o máximo no 40. O detalhe tem 34 dias (6% dos 574) com menos de 48 patamares, de 4 a 46: em 23 deles os patamares presentes vão de 1 até o último, e em 11 há buracos no meio. O `balanco-dessem-geral` tem os 48 em todos os dias. | — | 2025-05 a 2026-12 |
| `sigla_subsistema` | `cod_subsistema` | texto | Sigla do subsistema do Sistema Interligado Nacional (SIN): `N` (Norte), `NE` (Nordeste), `S` (Sul) e `SE` (Sudeste/Centro-Oeste). No dicionário do ONS é o "Código do Subsistema", mas os valores são as siglas. | — | 2025-05 a 2026-12 |
| `demanda_mw` | `val_demanda` | número | Demanda do subsistema no patamar, em MW. É igual à de `balanco-dessem-geral` nas 107.789 linhas que os dois conjuntos têm em comum. | MW | 2025-05 a 2026-12 |
| `geracao_hidraulica_mw` | `val_ger_hidraulica` / `val_geracao_hidraulica` | número | Geração das usinas hidráulicas do subsistema no patamar, em MW (no dicionário do ONS, "Valor da Geração de usina Hidráulica"). O cabeçalho dos arquivos é `val_ger_hidraulica`; o dicionário o chama `val_geracao_hidraulica`. Difere da de `balanco-dessem-geral` em 139 das 107.789 linhas em comum (até 358 MW). | MW | 2025-05 a 2026-12 |
| `geracao_pch_mw` | `val_ger_pch` | número | Geração das pequenas centrais hidrelétricas (PCH) do subsistema no patamar, em MW. | MW | 2025-05 a 2026-12 |
| `geracao_termica_mw` | `val_ger_termica` / `val_geracao_termica` | número | Geração das usinas térmicas do subsistema no patamar, em MW. Difere da de `balanco-dessem-geral` em 31 das linhas em comum (até 27 MW). | MW | 2025-05 a 2026-12 |
| `geracao_pct_mw` | `val_ger_pct` | número | Geração das usinas PCT do subsistema no patamar, em MW. O dicionário do ONS não expande a sigla; nos conjuntos do PMO ela é a pequena central térmica, mas aqui é uma leitura por semelhança, não confirmada pelo dicionário. | MW | 2025-05 a 2026-12 |
| `geracao_eolica_mw` | `val_ger_eolica` | número | Geração das usinas eólicas do subsistema no patamar, em MW. | MW | 2025-05 a 2026-12 |
| `geracao_fotovoltaica_mw` | `val_ger_fotovoltaica` | número | Geração das usinas fotovoltaicas do subsistema no patamar, em MW. Zero à noite. | MW | 2025-05 a 2026-12 |
| `geracao_mmgd_mw` | `val_ger_mmgd` | número | Geração da micro e minigeração distribuída (MMGD) do subsistema no patamar, em MW. | MW | 2025-05 a 2026-12 |
| `consumo_elevatoria_mw` | `val_cons_elevatoria` | número | Consumo das usinas elevatórias (bombeamento) do subsistema no patamar, em MW. Difere do de `balanco-dessem-geral` em 2 das linhas em comum (até 63 MW). | MW | 2025-05 a 2026-12 |

## No lake

- Dataset `ons/balanco-dessem-detalhe`, particionado por `ano`, `mes` (o ano e o mês do dia, do nome do arquivo); um Parquet por dia (`ano=AAAA/mes=M/balanco-dessem-detalhe_AAAA-MM-DD.parquet`), de modo que cada mês tem até 31 arquivos.
- Os nomes e os tipos das colunas vêm do contrato de colunas do fetcher (`contratos/balanco-dessem-detalhe.columns.toml`), que guarda também o nome de cada coluna no arquivo do ONS (`nome_na_fonte`). O conversor lê o Parquet (ou o CSV, `;`, todo como texto) e grava o Parquet tipado, igual em todos os arquivos: medidas como `double`, o dia como `date`, o patamar como `int32` e códigos como texto. Uma coluna nova no arquivo do ONS faz a conversão falhar, com o nome da coluna, até o contrato a declarar.
- Dataset novo: não há nomes anteriores a mapear.
- A partição vem do nome do arquivo (`BALANCO_DESSEM_DETALHE_AAAA_MM_DD`) e não é uma coluna do Parquet; coincide com o ano e o mês de `data_programacao` em todos os arquivos convertidos.
- O dia é uma coluna, não uma partição: com um Parquet por dia, a leitura de um dia só abre um arquivo.
- O texto é gravado sem espaços nas pontas (o bruto preserva o original); o texto que fica vazio depois de aparar vira nulo.

## Cuidados de uso

- **34 dos 574 dias (6%) têm menos de 48 patamares**, de 4 a 46 (23 vão do patamar 1 até o último presente e 11 têm buracos no meio; o mais antigo é 2025-07-19 e o mais recente, 2026-05-16). O `balanco-dessem-geral` tem os 48 patamares em todos os dias; para um total do dia, prefira-o ou confira a contagem de patamares.
- O detalhe e o `balanco-dessem-geral` não fecham em tudo: a demanda é igual nas 107.789 linhas em comum, mas a geração hidráulica difere em 139 (até 358 MW), a térmica em 31 (até 27 MW) e o consumo das elevatórias em 2 (até 63 MW). Quem tem a razão não consta na fonte.
- O cabeçalho dos arquivos (`val_ger_hidraulica`, `val_ger_termica`) difere do dicionário do ONS (`val_geracao_hidraulica`, `val_geracao_termica`); o contrato aceita os dois e o lake usa um nome só.
- O patamar é de meia hora e o patamar 1 começa à meia-noite: é dedução (o dicionário diz só "Número do Patamar"), apoiada na geração fotovoltaica, que é zero nos patamares 1 e 48 e tem o pico entre o 23 e o 27, e na demanda, mínima no patamar 9 e máxima no 40.
- A unidade é MW, como diz o dicionário; que seja a potência média da meia hora (o que o `programacao-diaria` chama de MWmed) é dedução, não consta na fonte.
- `geracao_pct_mw` vem de usinas "PCT", sigla que o dicionário não expande; nos conjuntos do PMO ela é a pequena central térmica, mas aqui é leitura por semelhança.
- `sigla_subsistema` é `'N'`, `'NE'`, `'S'` ou `'SE'`, neste conjunto e no `balanco-dessem-geral`. Na `programacao-diaria` (`sigla_subsistema`) e na `programacao-fluxo-controlado` (`sigla_submercado`) a fonte completa a sigla com espaços à direita (`'N '`, `'S '`) e o lake a grava sem eles, de modo que as siglas cruzam por igualdade.

## Exemplos

Demanda média e pico de geração fotovoltaica por subsistema em dezembro de 2026.

```python
import duckdb

duckdb.sql("""
SELECT sigla_subsistema, round(avg(demanda_mw)) AS demanda_media_mw, round(max(geracao_fotovoltaica_mw)) AS pico_fotovoltaica_mw
FROM read_parquet('lake/ons/balanco-dessem-detalhe/**/*.parquet', hive_partitioning = true, union_by_name = true)
WHERE ano = 2026 AND mes = 12
GROUP BY 1 ORDER BY 1
""").show()
```

## Referências

- Conjunto no portal de dados abertos do ONS: https://dados.ons.org.br/dataset/balanco_dessem_detalhe
- Dicionário de dados (PDF): https://ons-aws-prod-opendata.s3.amazonaws.com/dataset/balanco_dessem_detalhe/DicionarioDados_Balanco_Dessem_Detalhe.pdf
- Programa de dados abertos da AWS com o catálogo do ONS: https://registry.opendata.aws/ons-opendata-portal/
