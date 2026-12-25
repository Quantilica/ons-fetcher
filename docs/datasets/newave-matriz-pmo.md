---
dataset:
  id: newave-matriz-pmo
  fonte: ons
  titulo: "NEWAVE - Matriz de Energia Elétrica do PMO (ONS)"
  resumo: "Potência instalada das usinas representadas no modelo NEWAVE em cada edição do Programa Mensal da Operação (PMO), em movimentos de capacidade ao longo do cronograma, por usina, unidade geradora, subsistema, tipo, combustível, UF e CEG."
  orgao: Operador Nacional do Sistema Elétrico (ONS)
  pagina_oficial: https://dados.ons.org.br/dataset/newave-matriz-pmo
  licenca: "Creative Commons Atribuição (CC BY), conforme o portal de dados abertos do ONS: https://dados.ons.org.br/dataset/newave-matriz-pmo"
  periodicidade: "mensal (uma edição do PMO por mês)"
  cobertura: {inicio: "2025-12", fim: em-curso}
  unidade: "um movimento de capacidade de uma usina ou unidade geradora, numa data do cronograma de uma edição do PMO"
  granularidade: {espacial: "usina e unidade geradora, com subsistema, UF e CEG", temporal: "mensal (uma edição por mês) com cronograma por data"}
  formato_bruto: "arquivos Parquet (ou CSV com ponto e vírgula) no bucket público S3 do ONS, um por edição do PMO"
  lake: {estado: convertido, particoes: [ano, mes], chave: [ano, mes, nome_usina, codigo_unidade_geradora, data_cronograma, nome_tipo_simulacao], colunas: 11}
  unidades_de_medida:
    potencia_mw: "MW"
  dados_pessoais: nenhum
  eras: []
  revisado_em: 2026-12-25
  versao_fetcher: 0.7.0
---

# NEWAVE - Matriz de Energia Elétrica do PMO

## Resumo

Potência instalada das usinas representadas no modelo NEWAVE em cada edição do Programa Mensal da Operação (PMO), em movimentos de capacidade ao longo do cronograma, por usina, unidade geradora, subsistema, tipo, combustível, UF e CEG.

## Ficha técnica

<!-- gerado:ficha -->

| Campo | Valor |
|---|---|
| Dataset | `ons/newave-matriz-pmo` |
| Órgão | Operador Nacional do Sistema Elétrico (ONS) |
| Página oficial | https://dados.ons.org.br/dataset/newave-matriz-pmo |
| Licença | Creative Commons Atribuição (CC BY), conforme o portal de dados abertos do ONS: https://dados.ons.org.br/dataset/newave-matriz-pmo |
| Periodicidade | mensal (uma edição do PMO por mês) |
| Cobertura | 2025-12 a em-curso |
| Unidade (uma linha) | um movimento de capacidade de uma usina ou unidade geradora, numa data do cronograma de uma edição do PMO |
| Granularidade | espacial: usina e unidade geradora, com subsistema, UF e CEG; temporal: mensal (uma edição por mês) com cronograma por data |
| Formato bruto | arquivos Parquet (ou CSV com ponto e vírgula) no bucket público S3 do ONS, um por edição do PMO |
| Estado no lake | convertido |
| Partições | `ano`, `mes` |
| Chave | `ano`, `mes`, `nome_usina`, `codigo_unidade_geradora`, `data_cronograma`, `nome_tipo_simulacao` |
| Colunas | 11 |
| Unidades de medida | `potencia_mw`: MW |
| Dados pessoais | nenhum |
| Eras | nenhuma |
| Revisado em | 2026-12-25 |
| Versão do fetcher | 0.7.0 |

## Origem e coleta

- Fonte: Portal de Dados Abertos do ONS (conjunto `newave-matriz-pmo`, https://dados.ons.org.br/dataset/newave-matriz-pmo). Os arquivos ficam no bucket público S3 do ONS, em `dataset/newave_matriz_pmo/`.
- O ONS publica um arquivo por edição do PMO, de 2025-12 a 2026-12, com o prefixo `NEWAVE_MATRIZ_PMO` (`NEWAVE_MATRIZ_PMO_AAAA_MM.parquet`), cada um também em CSV e em XLSX. Listagem do bucket em 2026-12-25: 13 arquivos Parquet, 13 CSV e 13 XLSX.
- No bruto, o arquivo fica em `newave-matriz-pmo/newave-matriz-pmo_AAAA-MM@AAAAMMDD.parquet`; o carimbo é a data do `Last-Modified` do objeto no bucket e o lake converte a versão mais recente. O conjunto é o próprio grupo e a própria pasta (`sync newave-matriz-pmo`); o apelido `pmo` baixa todos os conjuntos do PMO e do NEWAVE.
- O dicionário de dados do ONS (PDF e JSON) fica no mesmo diretório e o fetcher não o baixa; as descrições da seção Variáveis vêm do JSON do dicionário, conferidas contra os valores observados.
- Dicionário de dados em PDF: https://ons-aws-prod-opendata.s3.amazonaws.com/dataset/newave_matriz_pmo/DicionarioDados_NEWAVE_MatrizPMO.pdf

## Conteúdo

- Unidade de análise: um movimento de capacidade de uma usina ou unidade geradora numa data do cronograma. Valor positivo é entrada de usina ou de unidade geradora; valor negativo é suspensão, repotenciação etc. (dicionário do ONS).
- 13 arquivos convertidos, de 2025-12 a 2026-12: entre 7.673 e 8.450 linhas por arquivo e 103.330 linhas no total. O cronograma vai de 2025-11-30 a 2030-12-31.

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
| `sigla_subsistema` | `sgl_subsistema` | texto | Sigla do subsistema da usina no modelo NEWAVE: `N` (Norte), `NE` (Nordeste), `S` (Sul) e `SE/CO` (Sudeste/Centro-Oeste, que as demais séries do ONS chamam `SE`). Um registro de 2025-12 traz o texto `Corrigir CEG` no lugar da sigla, como o ONS publicou. | — | 2025-12 a 2026-12 |
| `nome_usina` | `nom_usina` | texto | Nome da usina, como o ONS publica (a caixa varia: `Delta 3 Viii`, `DELTA 3 VIII`). | — | 2025-12 a 2026-12 |
| `codigo_unidade_geradora` | `cod_unidadegeradora` | texto | Número da unidade geradora (UG) da usina, guardado como texto. A usina que o modelo representa sem separar as unidades traz 1. | — | 2025-12 a 2026-12 |
| `potencia_mw` | `val_potenciamw` | número | Movimento de potência instalada, em MW: valor positivo é a entrada de usina ou de unidade geradora; valor negativo é suspensão, repotenciação etc. O cronograma vai de 2025-11-30 a 2030-12-31 nos arquivos coletados. | MW | 2025-12 a 2026-12 |
| `data_cronograma` | `dat_cronograma` | data | Data do cronograma em que o movimento de potência vale (entrada em operação, retirada ou alteração). | — | 2025-12 a 2026-12 |
| `nome_combustivel` | `nom_combustivel` | texto | Tipo de combustível ou fonte primária da usina, como o ONS publica (`Agua`, `Carvao`, `Eólica`, `Fotovoltaica`, `Geração Distribuída`...). A grafia varia entre registros (`Água` e `Agua`; `Bagaço de Cana`, `Bagaço De Cana` e `Bagaço de cana`) e o lake não a unifica. Nulo em parte das usinas. | — | 2025-12 a 2026-12 |
| `sigla_tipo_usina` | `tip_usina` | texto | Tipo da usina: `UHE`, `UTE`, `UTN` (nuclear), `PCH`, `EOL` (eólica), `UFV` (solar fotovoltaica), `PCT` (pequena central térmica) e `MMGD` (micro e minigeração distribuída). | — | 2025-12 a 2026-12 |
| `codigo_ceg` | `cod_ceg` | texto | Código do Empreendimento de Geração (CEG) da ANEEL (`UHE.PH.GO.028756-3.01`). Os blocos de micro e minigeração distribuída trazem um código convencional (`MMGD.FF.UF.999998-D.VV`) e algumas usinas do modelo, o número ou o nome da usina em vez do CEG. | — | 2025-12 a 2026-12 |
| `sigla_uf` | `sgl_uf` | texto | Sigla da unidade da federação da usina. Nulo em parte das usinas. | — | 2025-12 a 2026-12 |
| `nome_tipo_simulacao` | `tip_simulacao` | texto | Tipo de simulação da usina no NEWAVE: `Simuladas` (individualizadas no modelo) ou `Não Simuladas` (previstas fora do modelo, caso de eólicas, solares e MMGD). | — | 2025-12 a 2026-12 |

## No lake

- Dataset `ons/newave-matriz-pmo`, particionado por `ano`, `mes` (o ano e o mês da edição do PMO, do nome do arquivo); um Parquet por arquivo de origem.
- Os nomes e os tipos das colunas vêm do contrato de colunas do fetcher (`contratos/newave-matriz-pmo.columns.toml`), que guarda também o nome de cada coluna no arquivo do ONS (`nome_na_fonte`). O conversor lê o Parquet (ou o CSV, `;`, todo como texto) e grava o Parquet tipado, igual em todos os arquivos: números como `double`, datas como `date` e códigos como texto. Uma coluna nova no arquivo do ONS faz a conversão falhar, com o nome da coluna, até o contrato a declarar.
- Dataset novo: não há nomes anteriores a mapear.
- A partição vem do nome do arquivo (`NEWAVE_MATRIZ_PMO_AAAA_MM`) e não é uma coluna do Parquet; coincide com `codigo_pmo`.
- O texto é gravado sem espaços nas pontas (o bruto preserva o original); o texto que fica vazio depois de aparar vira nulo.

## Cuidados de uso

- **Não há chave única.** Em cada arquivo, de 280 a 351 linhas repetem a combinação usina, unidade geradora, data e tipo de simulação (as repetições são da fonte e o lake as preserva). Some `potencia_mw` por data só depois de decidir como tratá-las.
- `sigla_subsistema` usa `SE/CO` para o Sudeste/Centro-Oeste, e as demais séries do ONS usam `SE`. Um registro de 2025-12 traz `Corrigir CEG` no lugar da sigla.
- `codigo_ceg` nem sempre é um CEG da ANEEL: os blocos de micro e minigeração distribuída (`MMGD`) trazem um código convencional (`MMGD.FF.UF.999998-D.VV`) e algumas usinas do modelo trazem o número ou o nome da usina. Em 39 linhas do bruto o CEG de uma usina de Rondônia termina com um espaço sem quebra (U+00A0, `UHE.PH.RO.027448-8.01`); o lake o grava sem ele.
- `nome_combustivel` e `nome_usina` mudam de grafia entre registros (`Água` e `Agua`; `Bagaço de Cana`, `Bagaço De Cana` e `Bagaço de cana`) e o lake não os unifica. `nome_combustivel` e `sigla_uf` são nulos em parte das usinas.
- O lake não acumula os movimentos em potência instalada: `potencia_mw` é o movimento de cada linha, como o ONS publica.

## Exemplos

Movimentos de entrada de capacidade (potência positiva) da edição 2026-12 do PMO, por tipo de usina.

```python
import duckdb

duckdb.sql("""
SELECT sigla_tipo_usina, count(*) AS movimentos, round(sum(potencia_mw)) AS mw
FROM read_parquet('lake/ons/newave-matriz-pmo/**/*.parquet', hive_partitioning = true, union_by_name = true)
WHERE ano = 2026 AND mes = 12 AND potencia_mw > 0
GROUP BY 1 ORDER BY 3 DESC
""").show()
```

## Referências

- Conjunto no portal de dados abertos do ONS: https://dados.ons.org.br/dataset/newave-matriz-pmo
- Dicionário de dados (PDF): https://ons-aws-prod-opendata.s3.amazonaws.com/dataset/newave_matriz_pmo/DicionarioDados_NEWAVE_MatrizPMO.pdf
- Programa de dados abertos da AWS com o catálogo do ONS: https://registry.opendata.aws/ons-opendata-portal/
