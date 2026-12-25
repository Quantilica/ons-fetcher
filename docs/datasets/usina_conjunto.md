---
dataset:
  id: usina_conjunto
  fonte: ons
  titulo: "Dados do Relacionamento Entre Conjuntos e Usinas (ONS)"
  resumo: "Relacionamento entre usinas Tipo II-C e os conjuntos de usinas de que fazem parte, com as datas de início e fim do vínculo."
  orgao: Operador Nacional do Sistema Elétrico (ONS)
  pagina_oficial: https://dados.ons.org.br/dataset/usina_conjunto
  licenca: "Creative Commons Atribuição (CC BY), conforme o portal de dados abertos do ONS: https://dados.ons.org.br/dataset/usina_conjunto"
  periodicidade: "diária (retrato, com histórico de vínculos)"
  cobertura: {inicio: 2026-11, fim: em-curso}
  unidade: "o vínculo entre uma usina e um conjunto de usinas, com o início e o fim do relacionamento"
  granularidade: {espacial: "usina e conjunto de usinas", temporal: "histórico de vínculos (retrato do dia)"}
  formato_bruto: "um arquivo Parquet (ou CSV) único no bucket público S3 do ONS, substituído a cada atualização"
  lake: {estado: convertido, particoes: [], chave: [codigo_ons_usina, data_inicio_relacionamento], colunas: 14}
  unidades_de_medida:
  dados_pessoais: nenhum
  eras: []
  revisado_em: 2026-11-15
  versao_fetcher: 0.3.0
---

# Dados do Relacionamento Entre Conjuntos e Usinas

## Resumo

Relacionamento entre usinas Tipo II-C e os conjuntos de usinas de que fazem parte, com as datas de início e fim do vínculo.

## Ficha técnica

<!-- gerado:ficha -->

| Campo | Valor |
|---|---|
| Dataset | `ons/usina_conjunto` |
| Órgão | Operador Nacional do Sistema Elétrico (ONS) |
| Página oficial | https://dados.ons.org.br/dataset/usina_conjunto |
| Licença | Creative Commons Atribuição (CC BY), conforme o portal de dados abertos do ONS: https://dados.ons.org.br/dataset/usina_conjunto |
| Periodicidade | diária (retrato, com histórico de vínculos) |
| Cobertura | 2026-11 a em-curso |
| Unidade (uma linha) | o vínculo entre uma usina e um conjunto de usinas, com o início e o fim do relacionamento |
| Granularidade | espacial: usina e conjunto de usinas; temporal: histórico de vínculos (retrato do dia) |
| Formato bruto | um arquivo Parquet (ou CSV) único no bucket público S3 do ONS, substituído a cada atualização |
| Estado no lake | convertido |
| Partições | — |
| Chave | `codigo_ons_usina`, `data_inicio_relacionamento` |
| Colunas | 14 |
| Unidades de medida | `codigo_conjunto_usina`: código (sem unidade) |
| Dados pessoais | nenhum |
| Eras | nenhuma |
| Revisado em | 2026-11-15 |
| Versão do fetcher | 0.3.0 |

## Origem e coleta

- Fonte: Portal de Dados Abertos do ONS (conjunto `usina_conjunto`, https://dados.ons.org.br/dataset/usina_conjunto). Os arquivos ficam no bucket público S3 do ONS, em `dataset/usina_conjunto/`.
- O ONS publica um arquivo único (`USINA_CONJUNTO.parquet`, e as mesmas tabelas em CSV e XLSX) e o atualiza todo dia, sem guardar histórico.
- No bruto, o arquivo fica em `cadastros/usina_conjunto_AAAA@AAAAMMDD.<extensão>`; o carimbo é a data do `Last-Modified` do objeto no bucket e o lake converte a versão mais recente.
- O dicionário de dados do ONS (PDF e JSON) fica no mesmo diretório e o fetcher não o baixa; as descrições da seção Variáveis vêm do JSON do dicionário, conferidas contra os valores observados.

## Conteúdo

- Unidade de análise: o vínculo entre uma usina e um conjunto de usinas, com o início e o fim do relacionamento.
- Uma única carga com 2.457 linhas em 2026-11-15 (retrato do dia; sem histórico).

## Variáveis

Descrições do dicionário de dados do ONS (JSON publicado com o conjunto), adaptadas ao contrato de colunas. Os nomes do lake seguem o glossário do lake e vêm do contrato (`contratos/<dataset>.columns.toml`); a coluna 'Na fonte' mostra o nome da coluna no arquivo do ONS.

| Coluna no lake | Na fonte | Tipo | Descrição | Unidade / códigos | Período |
|---|---|---|---|---|---|
| `sigla_subsistema` | `id_subsistema` | texto | Sigla do subsistema do Sistema Interligado Nacional (SIN): N (Norte), NE (Nordeste), S (Sul) e SE (Sudeste/Centro-Oeste). Em parte dos arquivos a fonte completa a sigla de uma letra com um espaço no fim (`N `); o lake a grava sem espaços nas pontas (`N`). | — | — |
| `nome_subsistema` | `nom_subsistema` | texto | Nome do subsistema do SIN, como o ONS publica. A caixa varia entre arquivos (`NORDESTE`, `Nordeste`); o espaço no fim que a fonte traz em parte deles (`NORDESTE       `) não vai para o lake. | — | — |
| `sigla_uf` | `estad_id` | texto | Sigla da unidade da federação da subestação coletora do conjunto de usinas. | — | — |
| `nome_uf` | `nom_estado` | texto | Nome da unidade da federação, como o ONS publica. | — | — |
| `sigla_tipo_usina` | `id_tipousina` | texto | Sigla do tipo da usina (`UEE`, `UFV`, `UTE`, `UHE`...). | — | — |
| `nome_tipo_usina` | `nom_tipousina` | texto | Nome do tipo da usina (`Eolielétrica`, `Térmica`...). | — | — |
| `codigo_conjunto_usina` | `id_conjuntousina` | texto | Código ONS do conjunto de usinas; texto, não número; nulo quando a usina não pertence a conjunto. | — | — |
| `codigo_ons_conjunto` | `id_ons_conjunto` | texto | Identificador do conjunto de usinas no ONS; nulo quando a usina não pertence a conjunto. | — | — |
| `codigo_ons_usina` | `id_ons_usina` | texto | Identificador da usina no ONS. | — | — |
| `nome_conjunto` | `nom_conjunto` | texto | Nome do conjunto de usinas; nulo quando a usina não pertence a conjunto. | — | — |
| `nome_usina` | `nom_usina` | texto | Nome da usina. | — | — |
| `codigo_ceg` | `ceg` | texto | Código Único do Empreendimento de Geração (CEG), da ANEEL. | — | — |
| `data_inicio_relacionamento` | `dat_iniciorelacionamento` | data | Data de início do relacionamento da usina com o conjunto; sem conjunto, é a data de entrada em operação da usina. | — | — |
| `data_fim_relacionamento` | `dat_fimrelacionamento` | data | Data de fim do relacionamento da usina com o conjunto; nula enquanto o relacionamento vale. | — | — |

## No lake

- Dataset `ons/usina_conjunto`, sem partição (arquivo único); um Parquet por arquivo de origem.
- Os nomes e os tipos das colunas vêm do contrato de colunas do fetcher (`contratos/usina_conjunto.columns.toml`), que guarda também o nome de cada coluna no arquivo do ONS (`nome_na_fonte`). O conversor lê o Parquet ou o CSV (`;`, UTF-8 ou ISO-8859-1; o CSV todo como texto) e grava o Parquet tipado, igual em todos os anos: números como `double` (ou `decimal(18,2)` nos preços), datas como `date`, instantes como `timestamp` sem fuso (horário de Brasília) e códigos como texto. Os números que o ONS publica como texto (oito casas decimais, zero como `0E-8`) e o texto vazio nas colunas numéricas (nulo) passam pelo mesmo contrato. Uma coluna nova no arquivo do ONS faz a conversão falhar, com o nome da coluna, até o contrato a declarar.
- Nomes anteriores (lake gerado antes do contrato de colunas; reconstruir a fonte, não reconverter por cima): `id_subsistema` → `sigla_subsistema`; `nom_subsistema` → `nome_subsistema`; `estad_id` → `sigla_uf`; `nom_estado` → `nome_uf`; `id_tipousina` → `sigla_tipo_usina`; `nom_tipousina` → `nome_tipo_usina`; `id_conjuntousina` → `codigo_conjunto_usina`; `id_ons_conjunto` → `codigo_ons_conjunto`; `id_ons_usina` → `codigo_ons_usina`; `nom_conjunto` → `nome_conjunto`; `nom_usina` → `nome_usina`; `ceg` → `codigo_ceg`; `dat_iniciorelacionamento` → `data_inicio_relacionamento`; `dat_fimrelacionamento` → `data_fim_relacionamento`.
- O texto é gravado sem espaços nas pontas (o bruto preserva o original); o texto que fica vazio depois de aparar vira nulo.

## Cuidados de uso

- **Retrato do dia.** O ONS lê os dados das origens e atualiza o arquivo todo dia; o lake guarda só a versão mais recente, que traz 2.457 vínculos com datas de início de 1924-03-01 a 2026-10-29. `data_fim_relacionamento` nula (2.041 linhas) indica vínculo vigente.
- `codigo_ons_conjunto` e `nome_conjunto` são nulos (298 linhas) nas usinas sem conjunto, conforme o dicionário oficial.
- As colunas de datas (`data_inicio_relacionamento`, `data_fim_relacionamento`) são `date` (o ONS publica `AAAA-MM-DD`); o identificador `codigo_ons_usina` vem com espaços à direita em 222 linhas do bruto, e o lake o grava sem eles.
- O nome da coluna do estado é `sigla_uf` (como no dicionário oficial).
- **Espaços nas pontas do texto.** O bruto traz valores preenchidos com espaços em: `codigo_ons_usina` (222 linhas). O lake os grava sem espaços nas pontas; não é preciso aplicar `trim`.

## Exemplos

Quantidade de usinas por conjunto com vínculo vigente.

```python
import duckdb

duckdb.sql("""
    SELECT nome_conjunto, count(*) AS usinas
    FROM read_parquet('lake/ons/usina_conjunto/**/*.parquet', hive_partitioning = true, union_by_name = true)
    WHERE data_fim_relacionamento IS NULL AND nome_conjunto IS NOT NULL
    GROUP BY 1
    ORDER BY 2 DESC
    LIMIT 10
""").show()
```

## Referências

- Conjunto no portal de dados abertos do ONS: https://dados.ons.org.br/dataset/usina_conjunto
- Dicionário de dados (PDF): https://ons-aws-prod-opendata.s3.amazonaws.com/dataset/usina_conjunto/DicionarioDados_Usina_Conjunto.pdf
- Programa de dados abertos da AWS com o catálogo do ONS: https://registry.opendata.aws/ons-opendata-portal/
