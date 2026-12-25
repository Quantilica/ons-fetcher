---
dataset:
  id: dados-hidrologicos-res
  fonte: ons
  titulo: "Dados Hidráulicos por Reservatório – Base diária (ONS)"
  resumo: "Dados hidráulicos verificados dos reservatórios, em base diária: níveis a montante e a jusante, volume útil e as vazões afluente, turbinada, vertida, defluente, natural e outras."
  orgao: Operador Nacional do Sistema Elétrico (ONS)
  pagina_oficial: https://dados.ons.org.br/dataset/dados-hidrologicos-res
  licenca: "Creative Commons Atribuição (CC BY), conforme o portal de dados abertos do ONS: https://dados.ons.org.br/dataset/dados-hidrologicos-res"
  periodicidade: "diária (o ONS atualiza três vezes ao dia)"
  cobertura: {inicio: 1960, fim: em-curso}
  unidade: "um reservatório em um dia"
  granularidade: {espacial: "reservatório", temporal: "diária"}
  formato_bruto: "arquivos Parquet (ou CSV com ponto e vírgula, quando não há Parquet) no bucket público S3 do ONS, um por ano"
  lake: {estado: convertido, particoes: [ano], chave: [ano, codigo_reservatorio, data_medicao], colunas: 25}
  unidades_de_medida:
    nivel_montante_m: "m"
    nivel_jusante_m: "m"
    percentual_volume_util_consistido: "% (volume útil)"
    vazao_afluente_m3s: "m3/s"
    vazao_turbinada_m3s: "m3/s"
    vazao_vertida_m3s: "m3/s"
    vazao_outras_estruturas_m3s: "m3/s"
    vazao_defluente_m3s: "m3/s"
    vazao_transferida_m3s: "m3/s"
    vazao_natural_m3s: "m3/s"
    vazao_artificial_m3s: "m3/s"
    vazao_incremental_m3s: "m3/s"
    vazao_evaporacao_liquida_m3s: "m3/s"
    vazao_uso_consuntivo_m3s: "m3/s"
    vazao_incremental_bruta_m3s: "m3/s"
    numero_ordem_cascata: "código (sem unidade)"
  dados_pessoais: nenhum
  eras: []
  revisado_em: 2026-11-15
  versao_fetcher: 0.3.0
---

# Dados Hidráulicos por Reservatório – Base diária

## Resumo

Dados hidráulicos verificados dos reservatórios, em base diária: níveis a montante e a jusante, volume útil e as vazões afluente, turbinada, vertida, defluente, natural e outras.

## Ficha técnica

<!-- gerado:ficha -->

| Campo | Valor |
|---|---|
| Dataset | `ons/dados-hidrologicos-res` |
| Órgão | Operador Nacional do Sistema Elétrico (ONS) |
| Página oficial | https://dados.ons.org.br/dataset/dados-hidrologicos-res |
| Licença | Creative Commons Atribuição (CC BY), conforme o portal de dados abertos do ONS: https://dados.ons.org.br/dataset/dados-hidrologicos-res |
| Periodicidade | diária (o ONS atualiza três vezes ao dia) |
| Cobertura | 1960 a em-curso |
| Unidade (uma linha) | um reservatório em um dia |
| Granularidade | espacial: reservatório; temporal: diária |
| Formato bruto | arquivos Parquet (ou CSV com ponto e vírgula, quando não há Parquet) no bucket público S3 do ONS, um por ano |
| Estado no lake | convertido |
| Partições | `ano` |
| Chave | `ano`, `codigo_reservatorio`, `data_medicao` |
| Colunas | 25 |
| Unidades de medida | `nivel_montante_m`: m; `nivel_jusante_m`: m; `percentual_volume_util_consistido`: % (volume útil); `vazao_afluente_m3s`: m3/s; `vazao_turbinada_m3s`: m3/s; `vazao_vertida_m3s`: m3/s; `vazao_outras_estruturas_m3s`: m3/s; `vazao_defluente_m3s`: m3/s; `vazao_transferida_m3s`: m3/s; `vazao_natural_m3s`: m3/s; `vazao_artificial_m3s`: m3/s; `vazao_incremental_m3s`: m3/s; `vazao_evaporacao_liquida_m3s`: m3/s; `vazao_uso_consuntivo_m3s`: m3/s; `vazao_incremental_bruta_m3s`: m3/s; `numero_ordem_cascata`: código (sem unidade); `codigo_usina_otimizacao`: código (sem unidade) |
| Dados pessoais | nenhum |
| Eras | nenhuma |
| Revisado em | 2026-11-15 |
| Versão do fetcher | 0.3.0 |

## Origem e coleta

- Fonte: Portal de Dados Abertos do ONS (conjunto `dados-hidrologicos-res`, https://dados.ons.org.br/dataset/dados-hidrologicos-res). Os arquivos ficam no bucket público S3 do ONS, em `dataset/dados_hidrologicos_di/`.
- O ONS publica um arquivo por ano com o prefixo `DADOS_HIDROLOGICOS_RES` (`DADOS_HIDROLOGICOS_RES_AAAA.parquet`), cada um também em CSV e em XLSX. Listagem do bucket em 2026-11-15: 62 arquivos Parquet e 62 CSV, de 1960 a 2026.
- No bruto, o arquivo fica em `hidrologia/dados-hidrologicos-res_AAAA@AAAAMMDD.<extensão>`; o carimbo é a data do `Last-Modified` do objeto no bucket e o lake converte a versão mais recente.
- O dicionário de dados do ONS (PDF e JSON) fica no mesmo diretório e o fetcher não o baixa; as descrições da seção Variáveis vêm do JSON do dicionário, conferidas contra os valores observados.

## Conteúdo

- Unidade de análise: um reservatório em um dia.
- 62 arquivos convertidos (todos os publicados), de 1960 a 2026: 40.779 linhas no primeiro e 55.601 no último; 3.531.997 linhas no total. O arquivo do ano corrente cresce a cada atualização.

## Variáveis

Descrições do dicionário de dados do ONS (JSON publicado com o conjunto), adaptadas ao contrato de colunas. Os nomes do lake seguem o glossário do lake e vêm do contrato (`contratos/<dataset>.columns.toml`); a coluna 'Na fonte' mostra o nome da coluna no arquivo do ONS.

| Coluna no lake | Na fonte | Tipo | Descrição | Unidade / códigos | Período |
|---|---|---|---|---|---|
| `sigla_subsistema` | `id_subsistema` | texto | Sigla do subsistema do Sistema Interligado Nacional (SIN): N (Norte), NE (Nordeste), S (Sul) e SE (Sudeste/Centro-Oeste). Em parte dos arquivos a fonte completa a sigla de uma letra com um espaço no fim (`N `); o lake a grava sem espaços nas pontas (`N`). | — | 1960 a 2026 |
| `nome_subsistema` | `nom_subsistema` | texto | Nome do subsistema do SIN, como o ONS publica. A caixa varia entre arquivos (`NORDESTE`, `Nordeste`); o espaço no fim que a fonte traz em parte deles (`NORDESTE       `) não vai para o lake. | — | 1960 a 2026 |
| `tipo_reservatorio` | `tip_reservatorio` | texto | Tipo do reservatório, em código de três letras do ONS (por exemplo, `RES` e `FIO`). | — | 1960 a 2026 |
| `nome_bacia` | `nom_bacia` | texto | Nome da bacia em que o reservatório está localizado; a fonte o completa com espaços à direita e o lake o grava sem eles. | — | 1960 a 2026 |
| `nome_ree` | `nom_ree` | texto | Nome do reservatório equivalente de energia (REE) do reservatório; nulo quando o reservatório não pertence a um REE. | — | 1960 a 2026 |
| `codigo_reservatorio` | `id_reservatorio` | texto | Código do reservatório no ONS (por exemplo, `TOUHSA`). | — | 1960 a 2026 |
| `nome_reservatorio` | `nom_reservatorio` | texto | Nome do reservatório. | — | 1960 a 2026 |
| `numero_ordem_cascata` | `num_ordemcs` | inteiro | Ordem do reservatório na cascata. | posição na cascata | 1960 a 2026 |
| `codigo_usina_otimizacao` | `cod_usina` | texto | Código da usina nos modelos de otimização; texto, não número. | — | 1960 a 2026 |
| `data_medicao` | `din_instante` | data | Dia da medida. | — | 1960 a 2026 |
| `nivel_montante_m` | `val_nivelmontante` | número | Nível a montante do reservatório, em metros. | m | 1960 a 2026 |
| `nivel_jusante_m` | `val_niveljusante` | número | Nível a jusante do reservatório, em metros. | m | 1960 a 2026 |
| `percentual_volume_util_consistido` | `val_volumeutilcon` | número | Volume útil consistido do reservatório, em percentual do volume útil; a fonte publica valores fora de 0 a 100 (de -6088 a 11100 na série inteira). | % do volume útil | 1960 a 2026 |
| `vazao_afluente_m3s` | `val_vazaoafluente` | número | Vazão afluente, em metros cúbicos por segundo (m³/s). | m³/s | 1960 a 2026 |
| `vazao_turbinada_m3s` | `val_vazaoturbinada` | número | Vazão turbinada, em metros cúbicos por segundo (m³/s). | m³/s | 1960 a 2026 |
| `vazao_vertida_m3s` | `val_vazaovertida` | número | Vazão vertida, em metros cúbicos por segundo (m³/s). | m³/s | 1960 a 2026 |
| `vazao_outras_estruturas_m3s` | `val_vazaooutrasestruturas` | número | Vazão por outras estruturas, em metros cúbicos por segundo (m³/s). | m³/s | 1960 a 2026 |
| `vazao_defluente_m3s` | `val_vazaodefluente` | número | Vazão defluente, em metros cúbicos por segundo (m³/s). | m³/s | 1960 a 2026 |
| `vazao_transferida_m3s` | `val_vazaotransferida` | número | Vazão transferida, em metros cúbicos por segundo (m³/s). | m³/s | 1960 a 2026 |
| `vazao_natural_m3s` | `val_vazaonatural` | número | Vazão natural, em metros cúbicos por segundo (m³/s). | m³/s | 1960 a 2026 |
| `vazao_artificial_m3s` | `val_vazaoartificial` | número | Vazão artificial, em metros cúbicos por segundo (m³/s). | m³/s | 1960 a 2026 |
| `vazao_incremental_m3s` | `val_vazaoincremental` | número | Vazão incremental, em metros cúbicos por segundo (m³/s). | m³/s | 1960 a 2026 |
| `vazao_evaporacao_liquida_m3s` | `val_vazaoevaporacaoliquida` | número | Vazão de evaporação líquida, em metros cúbicos por segundo (m³/s). | m³/s | 1960 a 2026 |
| `vazao_uso_consuntivo_m3s` | `val_vazaousoconsuntivo` | número | Vazão de uso consuntivo, em metros cúbicos por segundo (m³/s). | m³/s | 1960 a 2026 |
| `vazao_incremental_bruta_m3s` | `val_vazaoincrementalbruta` | número | Vazão incremental bruta, em metros cúbicos por segundo (m³/s). | m³/s | 1960 a 2026 |

## No lake

- Dataset `ons/dados-hidrologicos-res`, particionado por `ano`; um Parquet por arquivo de origem.
- Os nomes e os tipos das colunas vêm do contrato de colunas do fetcher (`contratos/dados-hidrologicos-res.columns.toml`), que guarda também o nome de cada coluna no arquivo do ONS (`nome_na_fonte`). O conversor lê o Parquet ou o CSV (`;`, UTF-8 ou ISO-8859-1; o CSV todo como texto) e grava o Parquet tipado, igual em todos os anos: números como `double` (ou `decimal(18,2)` nos preços), datas como `date`, instantes como `timestamp` sem fuso (horário de Brasília) e códigos como texto. Os números que o ONS publica como texto (oito casas decimais, zero como `0E-8`) e o texto vazio nas colunas numéricas (nulo) passam pelo mesmo contrato. Uma coluna nova no arquivo do ONS faz a conversão falhar, com o nome da coluna, até o contrato a declarar.
- Nomes anteriores (lake gerado antes do contrato de colunas; reconstruir a fonte, não reconverter por cima): `id_subsistema` → `sigla_subsistema`; `nom_subsistema` → `nome_subsistema`; `tip_reservatorio` → `tipo_reservatorio`; `nom_bacia` → `nome_bacia`; `nom_ree` → `nome_ree`; `id_reservatorio` → `codigo_reservatorio`; `nom_reservatorio` → `nome_reservatorio`; `num_ordemcs` → `numero_ordem_cascata`; `cod_usina` → `codigo_usina_otimizacao`; `din_instante` → `data_medicao`; `val_nivelmontante` → `nivel_montante_m`; `val_niveljusante` → `nivel_jusante_m`; `val_volumeutilcon` → `percentual_volume_util_consistido`; `val_vazaoafluente` → `vazao_afluente_m3s`; `val_vazaoturbinada` → `vazao_turbinada_m3s`; `val_vazaovertida` → `vazao_vertida_m3s`; `val_vazaooutrasestruturas` → `vazao_outras_estruturas_m3s`; `val_vazaodefluente` → `vazao_defluente_m3s`; `val_vazaotransferida` → `vazao_transferida_m3s`; `val_vazaonatural` → `vazao_natural_m3s`; `val_vazaoartificial` → `vazao_artificial_m3s`; `val_vazaoincremental` → `vazao_incremental_m3s`; `val_vazaoevaporacaoliquida` → `vazao_evaporacao_liquida_m3s`; `val_vazaousoconsuntivo` → `vazao_uso_consuntivo_m3s`; `val_vazaoincrementalbruta` → `vazao_incremental_bruta_m3s`.
- A partição vem do nome do arquivo (`DADOS_HIDROLOGICOS_RES_AAAA`) e não é uma coluna do Parquet.
- O texto é gravado sem espaços nas pontas (o bruto preserva o original); o texto que fica vazio depois de aparar vira nulo.

## Cuidados de uso

- **Cada arquivo é a série do período, com o ano corrente em atualização.** O ONS reenvia o arquivo do ano (ou do mês) corrente e avisa que os dados passam por consistência; valores já publicados podem mudar. Reconverta depois de cada atualização antes de fechar um período.
- O ONS atualiza este conjunto três vezes ao dia (9h15, 14h15 e 17h) e avisa que os dados passam por consistência recorrente.
- Em 2025 há duas repetições de `codigo_reservatorio` e `data_medicao` (reservatórios `PPPRNP` e `AMSAPI`, 2025-01-01) com `codigo_usina_otimizacao` diferentes.
- **Espaços nas pontas do texto.** O bruto traz valores preenchidos com espaços em: `sigla_subsistema` (914.873 linhas); `nome_bacia` (3.507.984 linhas); `nome_ree` (665.664 linhas). O lake os grava sem espaços nas pontas; não é preciso aplicar `trim`.

## Exemplos

Vazão turbinada média por reservatório em 2026, em m3/s, dos dez maiores.

```python
import duckdb

duckdb.sql("""
    SELECT nome_reservatorio, round(avg(vazao_turbinada_m3s), 1) AS turbinada_media_m3s
    FROM read_parquet('lake/ons/dados-hidrologicos-res/**/*.parquet', hive_partitioning = true, union_by_name = true)
    WHERE ano = 2026
    GROUP BY 1
    ORDER BY 2 DESC
    LIMIT 10
""").show()
```

## Referências

- Conjunto no portal de dados abertos do ONS: https://dados.ons.org.br/dataset/dados-hidrologicos-res
- Dicionário de dados (PDF): https://ons-aws-prod-opendata.s3.amazonaws.com/dataset/dados_hidrologicos_di/DicionarioDados_DadosHidrologicosDiarios.pdf
- Programa de dados abertos da AWS com o catálogo do ONS: https://registry.opendata.aws/ons-opendata-portal/
