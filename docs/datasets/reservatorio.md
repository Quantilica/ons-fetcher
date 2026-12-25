---
dataset:
  id: reservatorio
  fonte: ons
  titulo: "Reservatórios (ONS)"
  resumo: "Cadastro dos reservatórios do sistema: tipo, usina, bacia, rio, REE, cotas e volumes operativos, produtividade e perda de carga."
  orgao: Operador Nacional do Sistema Elétrico (ONS)
  pagina_oficial: https://dados.ons.org.br/dataset/reservatorio
  licenca: "Creative Commons Atribuição (CC BY), conforme o portal de dados abertos do ONS: https://dados.ons.org.br/dataset/reservatorio"
  periodicidade: "diária (retrato, sem histórico)"
  cobertura: {inicio: 2026-11, fim: em-curso}
  unidade: "um reservatório (ou conjunto reservatório e usina)"
  granularidade: {espacial: "reservatório", temporal: "retrato do dia (sem histórico)"}
  formato_bruto: "um arquivo Parquet (ou CSV) único no bucket público S3 do ONS, substituído a cada atualização"
  lake: {estado: convertido, particoes: [], chave: [nome_reservatorio, nome_usina, codigo_posto_vazao], colunas: 24}
  unidades_de_medida:
    cota_maxima_m: "m"
    cota_minima_m: "m"
    volume_maximo_hm3: "hm3"
    volume_minimo_hm3: "hm3"
    volume_util_total_hm3: "hm3"
    produtibilidade_especifica: "MW por altura de queda (unidade não detalhada pela fonte)"
    produtividade_65_volume_util: "% (descrição oficial)"
    perda_carga: "% ou m, conforme unidade_perda_carga"
    latitude: "graus"
    longitude: "graus"
  dados_pessoais: nenhum
  eras: []
  revisado_em: 2026-11-15
  versao_fetcher: 0.3.0
---

# Reservatórios

## Resumo

Cadastro dos reservatórios do sistema: tipo, usina, bacia, rio, REE, cotas e volumes operativos, produtividade e perda de carga.

## Ficha técnica

<!-- gerado:ficha -->

| Campo | Valor |
|---|---|
| Dataset | `ons/reservatorio` |
| Órgão | Operador Nacional do Sistema Elétrico (ONS) |
| Página oficial | https://dados.ons.org.br/dataset/reservatorio |
| Licença | Creative Commons Atribuição (CC BY), conforme o portal de dados abertos do ONS: https://dados.ons.org.br/dataset/reservatorio |
| Periodicidade | diária (retrato, sem histórico) |
| Cobertura | 2026-11 a em-curso |
| Unidade (uma linha) | um reservatório (ou conjunto reservatório e usina) |
| Granularidade | espacial: reservatório; temporal: retrato do dia (sem histórico) |
| Formato bruto | um arquivo Parquet (ou CSV) único no bucket público S3 do ONS, substituído a cada atualização |
| Estado no lake | convertido |
| Partições | — |
| Chave | `nome_reservatorio`, `nome_usina`, `codigo_posto_vazao` |
| Colunas | 24 |
| Unidades de medida | `cota_maxima_m`: m; `cota_minima_m`: m; `volume_maximo_hm3`: hm3; `volume_minimo_hm3`: hm3; `volume_util_total_hm3`: hm3; `produtibilidade_especifica`: MW por altura de queda (unidade não detalhada pela fonte); `produtividade_65_volume_util`: % (descrição oficial); `perda_carga`: % ou m, conforme unidade_perda_carga; `latitude`: graus; `longitude`: graus; `codigo_reservatorio_planejamento`: código (sem unidade); `codigo_posto_vazao`: código (sem unidade) |
| Dados pessoais | nenhum |
| Eras | nenhuma |
| Revisado em | 2026-11-15 |
| Versão do fetcher | 0.3.0 |

## Origem e coleta

- Fonte: Portal de Dados Abertos do ONS (conjunto `reservatorio`, https://dados.ons.org.br/dataset/reservatorio). Os arquivos ficam no bucket público S3 do ONS, em `dataset/reservatorio/`.
- O ONS publica um arquivo único (`RESERVATORIOS.parquet`, e as mesmas tabelas em CSV e XLSX) e o atualiza todo dia, sem guardar histórico.
- No bruto, o arquivo fica em `cadastros/reservatorio_AAAA@AAAAMMDD.<extensão>`; o carimbo é a data do `Last-Modified` do objeto no bucket e o lake converte a versão mais recente.
- O dicionário de dados do ONS (PDF e JSON) fica no mesmo diretório e o fetcher não o baixa; as descrições da seção Variáveis vêm do JSON do dicionário, conferidas contra os valores observados.

## Conteúdo

- Unidade de análise: um reservatório (ou conjunto reservatório e usina).
- Uma única carga com 162 linhas em 2026-11-15 (retrato do dia; sem histórico).

## Variáveis

Descrições do dicionário de dados do ONS (JSON publicado com o conjunto), adaptadas ao contrato de colunas. Os nomes do lake seguem o glossário do lake e vêm do contrato (`contratos/<dataset>.columns.toml`); a coluna 'Na fonte' mostra o nome da coluna no arquivo do ONS.

| Coluna no lake | Na fonte | Tipo | Descrição | Unidade / códigos | Período |
|---|---|---|---|---|---|
| `nome_reservatorio` | `nom_reservatorio` | texto | Nome do reservatório. | — | — |
| `tipo_reservatorio` | `tip_reservatorio` | texto | Tipo do reservatório (`RESERVATÓRIO COM USINA`, `FIO DAGUA`...), em maiúsculas. | — | — |
| `codigo_reservatorio_planejamento` | `cod_resplanejamento` | texto | Código do reservatório nos modelos de planejamento; texto, não número. | — | — |
| `codigo_posto_vazao` | `cod_posto` | texto | Código do posto de vazão da usina; texto, não número. | — | — |
| `nome_usina` | `nom_usina` | texto | Nome da usina. | — | — |
| `codigo_ceg` | `ceg` | texto | Código Único do Empreendimento de Geração (CEG), da ANEEL. | — | — |
| `sigla_subsistema` | `id_subsistema` | texto | Sigla do subsistema do Sistema Interligado Nacional (SIN): N (Norte), NE (Nordeste), S (Sul) e SE (Sudeste/Centro-Oeste). Em parte dos arquivos a fonte completa a sigla de uma letra com um espaço no fim (`N `); o lake a grava sem espaços nas pontas (`N`). | — | — |
| `nome_subsistema` | `nom_subsistema` | texto | Nome do subsistema do SIN, como o ONS publica. A caixa varia entre arquivos (`NORDESTE`, `Nordeste`); o espaço no fim que a fonte traz em parte deles (`NORDESTE       `) não vai para o lake. | — | — |
| `nome_bacia` | `nom_bacia` | texto | Nome da bacia hidro-energética. | — | — |
| `nome_rio` | `nom_rio` | texto | Nome do rio. | — | — |
| `nome_ree` | `nom_ree` | texto | Nome do reservatório equivalente de energia (REE). | — | — |
| `data_entrada_operacao` | `dat_entrada` | data | Data de entrada em operação. | — | — |
| `cota_maxima_m` | `val_cotamaxima` | número | Cota máxima para operação normal, em metros. | m | — |
| `cota_minima_m` | `val_cotaminima` | número | Cota mínima para operação normal, em metros. | m | — |
| `volume_maximo_hm3` | `val_volmax` | número | Volume máximo (no nível máximo operativo), em hectômetros cúbicos. | hm³ | — |
| `volume_minimo_hm3` | `val_volmin` | número | Volume mínimo (no nível mínimo operativo), em hectômetros cúbicos. | hm³ | — |
| `volume_util_total_hm3` | `val_volutiltot` | número | Volume útil total (entre os níveis máximo e mínimo de operação), em hectômetros cúbicos. | hm³ | — |
| `produtibilidade_especifica` | `val_produtibilidadeespecifica` | número | Produtibilidade específica: quantos MW se ganham pela altura da queda. | MW por altura de queda (unidade não detalhada pela fonte) | — |
| `produtividade_65_volume_util` | `val_produtividade65volutil` | número | Produtividade a 65% do volume útil, em % segundo o dicionário do ONS. | % (descrição oficial) | — |
| `unidade_perda_carga` | `val_tipoperda` | texto | Unidade da perda de carga de `perda_carga`: `%` (percentual) ou `m` (metros). | — | — |
| `perda_carga` | `val_perda` | número | Valor da perda de carga, o mesmo usado pelo programa Newave. | % ou m, conforme unidade_perda_carga | — |
| `latitude` | `val_latitude` | número | Latitude do reservatório, em graus decimais. | graus | — |
| `longitude` | `val_longitude` | número | Longitude do reservatório, em graus decimais. | graus | — |
| `codigo_reservatorio` | `res_id` | texto | Código do reservatório no ONS, o mesmo de `codigo_reservatorio` em `dados-hidrologicos-res`; coluna sem descrição no dicionário do ONS, reconhecida pelos valores. | — | — |

Colunas do dicionário oficial que o arquivo não traz: `id_reservatorio`.

## No lake

- Dataset `ons/reservatorio`, sem partição (arquivo único); um Parquet por arquivo de origem.
- Os nomes e os tipos das colunas vêm do contrato de colunas do fetcher (`contratos/reservatorio.columns.toml`), que guarda também o nome de cada coluna no arquivo do ONS (`nome_na_fonte`). O conversor lê o Parquet ou o CSV (`;`, UTF-8 ou ISO-8859-1; o CSV todo como texto) e grava o Parquet tipado, igual em todos os anos: números como `double` (ou `decimal(18,2)` nos preços), datas como `date`, instantes como `timestamp` sem fuso (horário de Brasília) e códigos como texto. Os números que o ONS publica como texto (oito casas decimais, zero como `0E-8`) e o texto vazio nas colunas numéricas (nulo) passam pelo mesmo contrato. Uma coluna nova no arquivo do ONS faz a conversão falhar, com o nome da coluna, até o contrato a declarar.
- Nomes anteriores (lake gerado antes do contrato de colunas; reconstruir a fonte, não reconverter por cima): `nom_reservatorio` → `nome_reservatorio`; `tip_reservatorio` → `tipo_reservatorio`; `cod_resplanejamento` → `codigo_reservatorio_planejamento`; `cod_posto` → `codigo_posto_vazao`; `nom_usina` → `nome_usina`; `ceg` → `codigo_ceg`; `id_subsistema` → `sigla_subsistema`; `nom_subsistema` → `nome_subsistema`; `nom_bacia` → `nome_bacia`; `nom_rio` → `nome_rio`; `nom_ree` → `nome_ree`; `dat_entrada` → `data_entrada_operacao`; `val_cotamaxima` → `cota_maxima_m`; `val_cotaminima` → `cota_minima_m`; `val_volmax` → `volume_maximo_hm3`; `val_volmin` → `volume_minimo_hm3`; `val_volutiltot` → `volume_util_total_hm3`; `val_produtibilidadeespecifica` → `produtibilidade_especifica`; `val_produtividade65volutil` → `produtividade_65_volume_util`; `val_tipoperda` → `unidade_perda_carga`; `val_perda` → `perda_carga`; `val_latitude` → `latitude`; `val_longitude` → `longitude`; `res_id` → `codigo_reservatorio`.
- O texto é gravado sem espaços nas pontas (o bruto preserva o original); o texto que fica vazio depois de aparar vira nulo.

## Cuidados de uso

- **Sem histórico.** O ONS lê os dados das origens e atualiza o arquivo todo dia; o lake guarda só o retrato mais recente.
- As colunas de cotas e volumes (`cota_maxima_m`, `cota_minima_m`, `volume_maximo_hm3`, `volume_minimo_hm3`, `volume_util_total_hm3`) vêm como texto com três casas decimais na origem; o contrato os converte para `double`. A unidade dos volumes é hm3 e a das cotas, metros (descrição oficial).
- `unidade_perda_carga` indica se `perda_carga` está em porcentagem ou em metros (`m` ou `%`; nulo em parte dos reservatórios).
- `codigo_reservatorio_planejamento` se repete em 3 códigos (`ITAIPU`, `P. AFONSO 1,2,3` e `HENRY BORDEN` têm mais de uma linha); use o nome do reservatório, a usina e o posto de vazão.
- **Espaços nas pontas do texto.** O bruto traz valores preenchidos com espaços em: `codigo_reservatorio` (19 linhas). O lake os grava sem espaços nas pontas; não é preciso aplicar `trim`.

## Exemplos

Reservatórios com maior volume útil total, em hm3.

```python
import duckdb

duckdb.sql("""
    SELECT nome_reservatorio, nome_usina, volume_util_total_hm3 AS volume_util_hm3
    FROM read_parquet('lake/ons/reservatorio/**/*.parquet', hive_partitioning = true, union_by_name = true)
    ORDER BY 3 DESC NULLS LAST
    LIMIT 10
""").show()
```

## Referências

- Conjunto no portal de dados abertos do ONS: https://dados.ons.org.br/dataset/reservatorio
- Dicionário de dados (PDF): https://ons-aws-prod-opendata.s3.amazonaws.com/dataset/reservatorio/DicionarioDados_Reservatorio.pdf
- Programa de dados abertos da AWS com o catálogo do ONS: https://registry.opendata.aws/ons-opendata-portal/
