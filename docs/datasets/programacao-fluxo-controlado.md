---
dataset:
  id: programacao-fluxo-controlado
  fonte: ons
  titulo: "Programados dos Elementos de Fluxo Controlado (ONS)"
  resumo: "Carga programada, em MW e por patamar de meia hora, dos elementos de fluxo controlado da rede (elos de corrente contínua, back-to-back, defasadores e interligações internacionais), um registro por terminal. Um arquivo por dia."
  orgao: Operador Nacional do Sistema Elétrico (ONS)
  pagina_oficial: https://dados.ons.org.br/dataset/programacao_fluxo_controlado
  licenca: "Creative Commons Atribuição (CC BY), conforme o portal de dados abertos do ONS: https://dados.ons.org.br/dataset/programacao_fluxo_controlado"
  periodicidade: "diária (um arquivo por dia de programação)"
  cobertura: {inicio: "2024-10", fim: em-curso}
  unidade: "um terminal de elemento de fluxo controlado num patamar de meia hora de um dia de programação"
  granularidade: {espacial: "elemento de fluxo controlado e terminal, com o submercado do terminal", temporal: "patamar de meia hora (48 por dia)"}
  formato_bruto: "arquivos Parquet (ou CSV com ponto e vírgula) no bucket público S3 do ONS, um por dia"
  lake: {estado: convertido, particoes: [ano, mes], chave: [data_programacao, numero_patamar, nome_elemento_fluxo_controlado], colunas: 7}
  unidades_de_medida:
    carga_mw: "MW"
    tipo_terminal: "terminal 1 ou 2"
  dados_pessoais: nenhum
  eras: []
  revisado_em: 2026-12-25
  versao_fetcher: 0.8.0
---

# Programados dos Elementos de Fluxo Controlado

## Resumo

Carga programada, em MW e por patamar de meia hora, dos elementos de fluxo controlado da rede (elos de corrente contínua, back-to-back, defasadores e interligações internacionais), um registro por terminal. Um arquivo por dia.

## Ficha técnica

<!-- gerado:ficha -->

| Campo | Valor |
|---|---|
| Dataset | `ons/programacao-fluxo-controlado` |
| Órgão | Operador Nacional do Sistema Elétrico (ONS) |
| Página oficial | https://dados.ons.org.br/dataset/programacao_fluxo_controlado |
| Licença | Creative Commons Atribuição (CC BY), conforme o portal de dados abertos do ONS: https://dados.ons.org.br/dataset/programacao_fluxo_controlado |
| Periodicidade | diária (um arquivo por dia de programação) |
| Cobertura | 2024-10 a em-curso |
| Unidade (uma linha) | um terminal de elemento de fluxo controlado num patamar de meia hora de um dia de programação |
| Granularidade | espacial: elemento de fluxo controlado e terminal, com o submercado do terminal; temporal: patamar de meia hora (48 por dia) |
| Formato bruto | arquivos Parquet (ou CSV com ponto e vírgula) no bucket público S3 do ONS, um por dia |
| Estado no lake | convertido |
| Partições | `ano`, `mes` |
| Chave | `data_programacao`, `numero_patamar`, `nome_elemento_fluxo_controlado` |
| Colunas | 7 |
| Unidades de medida | `carga_mw`: MW; `tipo_terminal`: terminal 1 ou 2 |
| Dados pessoais | nenhum |
| Eras | nenhuma |
| Revisado em | 2026-12-25 |
| Versão do fetcher | 0.8.0 |

## Origem e coleta

- Fonte: Portal de Dados Abertos do ONS (conjunto `programacao_fluxo_controlado`, https://dados.ons.org.br/dataset/programacao_fluxo_controlado). Os arquivos ficam no bucket público S3 do ONS, em `dataset/programacao_fluxo_controlado/`.
- O ONS publica um arquivo por dia, com o prefixo `PROGRAMACAO_FLUXO_CONTROLADO` (`PROGRAMACAO_FLUXO_CONTROLADO_AAAA_MM_DD.parquet`), cada um também em CSV e em XLSX. Listagem do bucket em 2026-12-25: 814 dias, de 2024-10-01 a 2026-12-25; sem arquivo em 2025-03-26 e 2026-03-04 (2 dias).
- A lista de dias vem da listagem do bucket a cada execução: o fetcher não tem primeiro nem último dia no código. A primeira execução baixa o histórico todo (814 arquivos Parquet, 9,8 MB); as seguintes baixam só os dias que faltam e os que o ONS regravou (o `Last-Modified` do bucket é o critério de frescor, como nos outros conjuntos).
- No bruto, o arquivo fica em `programacao-fluxo-controlado/programacao-fluxo-controlado_AAAA-MM-DD@AAAAMMDD.parquet`; o carimbo é a data do `Last-Modified` do objeto no bucket. Um dia que o ONS regrava com outra data de `Last-Modified` vira versão nova ao lado da anterior, e o lake converte a mais recente. Limitação conhecida: o carimbo tem a resolução de um dia (data em UTC), então uma regravação no mesmo dia (UTC) do `Last-Modified` já baixado não cria versão nova. Se o tamanho é o mesmo, a versão nova não é baixada; se o tamanho é diferente, o arquivo de mesmo nome é regravado no lugar. O conjunto é o próprio grupo e a própria pasta (`sync programacao-fluxo-controlado`); os apelidos `programacao-por-dia` (os cinco diários da programação), `dessem` (os dois balanços) e `programacao-da-operacao` o incluem.
- O dicionário de dados do ONS (PDF e JSON) fica no mesmo diretório e o fetcher não o baixa; as descrições da seção Variáveis vêm do JSON do dicionário, conferidas contra os valores observados.
- Dicionário de dados em PDF: https://ons-aws-prod-opendata.s3.amazonaws.com/dataset/programacao_fluxo_controlado/DicionarioDados_Programacao_Fluxo_Controlado.pdf

## Conteúdo

- Unidade de análise: um terminal de um elemento de fluxo controlado num patamar de meia hora (1 a 48) de um dia de programação.
- 814 arquivos convertidos, de 2024-10-01 a 2026-12-25, com 1.559.232 linhas: 1.920 por dia (40 elementos e 48 patamares) desde 2024-11-08 e 1.824 (38 elementos) antes. A fonte não tem arquivo em 2025-03-26 e 2026-03-04.
- O dia do arquivo é o mesmo `data_programacao` de todas as linhas, em todos os 814, e todos os dias têm os 48 patamares. Não há chave repetida (dia, patamar e elemento) nem valor nulo.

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
| `data_programacao` | `din_programacaodia` | data | Dia da programação diária a que o registro se refere (no dicionário do ONS, "Data de Referência da Programação Diária"). É o mesmo dia do nome do arquivo em todos os arquivos conferidos. | — | 2024-10 a 2026-12 |
| `numero_patamar` | `num_patamar` | inteiro | Número do patamar da programação, de 1 a 48: cada dia tem 48 patamares de meia hora. Dedução, que o dicionário do ONS não confirma (diz só "Número do Patamar"): o patamar 1 é o intervalo de 00:00 a 00:30, porque a geração fotovoltaica do balanço é zero nos patamares 1 e 48 e tem o pico entre o 23 e o 27, e a demanda tem o mínimo no 9 e o máximo no 40. | — | 2024-10 a 2026-12 |
| `nome_elemento_fluxo_controlado` | `nom_elementofluxocontrolado` | texto | Nome do elemento de fluxo controlado, como o ONS publica (`Polo 1 FOZ-IBI - T1`, `BtB 1 CPV - T2`): uma interligação (elo de corrente contínua, back-to-back, defasador, interconexão internacional) e o seu terminal (`- T1` ou `- T2`). São 40 elementos desde 2024-11-08 e 38 antes. | — | 2024-10 a 2026-12 |
| `descricao_elemento_fluxo_controlado` | `dsc_elementofluxocontrolado` | texto | Descrição do elemento de fluxo controlado (`Polo 1 Foz Iguaçu - Ibiuna`, `Back to Back 1 C. Porto Velho`), a mesma para os dois terminais da interligação. | — | 2024-10 a 2026-12 |
| `tipo_terminal` | `tip_terminal` | inteiro | Tipo de terminal do elemento no dicionário do ONS: 1 ou 2. Nos arquivos conferidos coincide em todas as linhas com o sufixo `- T1` ou `- T2` do nome, de modo que é o terminal da interligação (leitura por coincidência, não definida pelo dicionário). | — | 2024-10 a 2026-12 |
| `sigla_submercado` | `cod_submercado` | texto | Submercado do terminal: `SE`, `S`, `N` e `RR`, que a fonte completa com espaços à direita até três posições (`SE `, `N  `); o lake os grava sem espaços nas pontas (`SE`, `N`). No dicionário do ONS é o "Código do Submercado da Usina". `RR` aparece só na interligação Boa Vista/Santa Elena; a leitura como Roraima é dedução do nome do elemento. | — | 2024-10 a 2026-12 |
| `carga_mw` | `val_carga` | número | Valor da carga do terminal no patamar, em MW (no dicionário do ONS, "Valor da Carga"). Tem sinal: em 35% das linhas é negativo e, nos elos de dois terminais, `- T1` e `- T2` têm o mesmo módulo e sinais opostos. O que cada sinal quer dizer (entrada ou saída de energia no submercado do terminal) não consta no dicionário e fica sem dedução aqui. | MW | 2024-10 a 2026-12 |

## No lake

- Dataset `ons/programacao-fluxo-controlado`, particionado por `ano`, `mes` (o ano e o mês do dia, do nome do arquivo); um Parquet por dia (`ano=AAAA/mes=M/programacao-fluxo-controlado_AAAA-MM-DD.parquet`), de modo que cada mês tem até 31 arquivos.
- Os nomes e os tipos das colunas vêm do contrato de colunas do fetcher (`contratos/programacao-fluxo-controlado.columns.toml`), que guarda também o nome de cada coluna no arquivo do ONS (`nome_na_fonte`). O conversor lê o Parquet (ou o CSV, `;`, todo como texto) e grava o Parquet tipado, igual em todos os arquivos: medidas como `double`, o dia como `date`, o patamar como `int32` e códigos como texto. Uma coluna nova no arquivo do ONS faz a conversão falhar, com o nome da coluna, até o contrato a declarar.
- Dataset novo: não há nomes anteriores a mapear.
- A partição vem do nome do arquivo (`PROGRAMACAO_FLUXO_CONTROLADO_AAAA_MM_DD`) e não é uma coluna do Parquet; coincide com o ano e o mês de `data_programacao` em todos os arquivos convertidos.
- O dia é uma coluna, não uma partição: com um Parquet por dia, a leitura de um dia só abre um arquivo.
- O texto é gravado sem espaços nas pontas (o bruto preserva o original); o texto que fica vazio depois de aparar vira nulo.

## Cuidados de uso

- `carga_mw` tem sinal (35% das linhas são negativas, de -2.993 a 2.993 MW). Nos elos de dois terminais, `- T1` e `- T2` têm o mesmo módulo e sinais opostos na amostra conferida (2026-12-24, patamar 1). O que cada sinal quer dizer (entrada ou saída de energia no submercado do terminal) não consta no dicionário do ONS e fica sem dedução aqui.
- `tipo_terminal` (1 ou 2) coincide, em todas as 1.559.232 linhas, com o sufixo `- T1` ou `- T2` do nome do elemento. É coincidência dos dados, não definição do dicionário.
- **`sigla_submercado` cruza por igualdade com a sigla dos balanços do DESSEM, com uma exceção.** A fonte completa a sigla até três posições com espaços à direita (`'SE '`, `'S  '`, `'N  '`, `'RR '`, em todos os 814 arquivos); o lake grava o texto sem espaços nas pontas e o bruto preserva o original. Os valores no lake são `'SE'`, `'S'`, `'N'` e `'RR'`: `SE`, `S` e `N` casam com a `sigla_subsistema` dos balanços (`balanco-dessem-detalhe`, `balanco-dessem-geral`) e da `programacao-diaria`; `NE` não aparece neste conjunto, e `RR` só existe aqui (interligação Boa Vista/Santa Elena; a leitura como Roraima é dedução do nome do elemento) e não tem par nos balanços. A coluna não é chave de cruzamento no contrato. Os terminais de um mesmo elo podem estar em submercados diferentes (`Polo 1 XNG-EST`: `N` e `SE`).
- Em 2024-11-08 entram dois elementos (38 passam a 40); antes disso eles não existem no arquivo, e o lake não os preenche.
- Alguns elementos (`CF MELO`, `CF RIVERA`, `IMP PARAGUAI`...) têm só o terminal 1.
- O patamar é de meia hora e o patamar 1 começa à meia-noite (dedução; ver o `balanco-dessem-detalhe`).

## Exemplos

Carga média por elemento (terminal 1) em dezembro de 2026.

```python
import duckdb

duckdb.sql("""
SELECT nome_elemento_fluxo_controlado, round(avg(carga_mw)) AS carga_media_mw
FROM read_parquet('lake/ons/programacao-fluxo-controlado/**/*.parquet', hive_partitioning = true, union_by_name = true)
WHERE ano = 2026 AND mes = 12 AND tipo_terminal = 1
GROUP BY 1 ORDER BY 2
""").show()
```

## Referências

- Conjunto no portal de dados abertos do ONS: https://dados.ons.org.br/dataset/programacao_fluxo_controlado
- Dicionário de dados (PDF): https://ons-aws-prod-opendata.s3.amazonaws.com/dataset/programacao_fluxo_controlado/DicionarioDados_Programacao_Fluxo_Controlado.pdf
- Programa de dados abertos da AWS com o catálogo do ONS: https://registry.opendata.aws/ons-opendata-portal/
