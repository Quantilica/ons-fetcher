---
dataset:
  id: capacidade-geracao
  fonte: ons
  titulo: "Capacidade Instalada de Geração (ONS)"
  resumo: "Cadastro da potência nominal das unidades geradoras das usinas despachadas pelo ONS (modalidades Tipo I, II-A, II-B e II-C), em MW."
  orgao: Operador Nacional do Sistema Elétrico (ONS)
  pagina_oficial: https://dados.ons.org.br/dataset/capacidade-geracao
  licenca: "Creative Commons Atribuição (CC BY), conforme o portal de dados abertos do ONS: https://dados.ons.org.br/dataset/capacidade-geracao"
  periodicidade: "diária (retrato, sem histórico)"
  cobertura: {inicio: 2026-11, fim: em-curso}
  unidade: "uma unidade geradora de uma usina despachada"
  granularidade: {espacial: "unidade geradora (com usina, subsistema e estado)", temporal: "retrato do dia (sem histórico)"}
  formato_bruto: "um arquivo Parquet (ou CSV) único no bucket público S3 do ONS, substituído a cada atualização"
  lake: {estado: convertido, particoes: [], chave: [codigo_equipamento], colunas: 18}
  unidades_de_medida:
    potencia_efetiva_mw: "MW"
  dados_pessoais: nenhum
  eras: []
  revisado_em: 2026-11-15
  versao_fetcher: 0.3.0
---

# Capacidade Instalada de Geração

## Resumo

Cadastro da potência nominal das unidades geradoras das usinas despachadas pelo ONS (modalidades Tipo I, II-A, II-B e II-C), em MW.

## Ficha técnica

<!-- gerado:ficha -->

| Campo | Valor |
|---|---|
| Dataset | `ons/capacidade-geracao` |
| Órgão | Operador Nacional do Sistema Elétrico (ONS) |
| Página oficial | https://dados.ons.org.br/dataset/capacidade-geracao |
| Licença | Creative Commons Atribuição (CC BY), conforme o portal de dados abertos do ONS: https://dados.ons.org.br/dataset/capacidade-geracao |
| Periodicidade | diária (retrato, sem histórico) |
| Cobertura | 2026-11 a em-curso |
| Unidade (uma linha) | uma unidade geradora de uma usina despachada |
| Granularidade | espacial: unidade geradora (com usina, subsistema e estado); temporal: retrato do dia (sem histórico) |
| Formato bruto | um arquivo Parquet (ou CSV) único no bucket público S3 do ONS, substituído a cada atualização |
| Estado no lake | convertido |
| Partições | — |
| Chave | `codigo_equipamento` |
| Colunas | 18 |
| Unidades de medida | `potencia_efetiva_mw`: MW |
| Dados pessoais | nenhum |
| Eras | nenhuma |
| Revisado em | 2026-11-15 |
| Versão do fetcher | 0.3.0 |

## Origem e coleta

- Fonte: Portal de Dados Abertos do ONS (conjunto `capacidade-geracao`, https://dados.ons.org.br/dataset/capacidade-geracao). Os arquivos ficam no bucket público S3 do ONS, em `dataset/capacidade-geracao/`.
- O ONS publica um arquivo único (`CAPACIDADE_GERACAO.parquet`, e as mesmas tabelas em CSV e XLSX) e o atualiza todo dia, sem guardar histórico.
- No bruto, o arquivo fica em `cadastros/capacidade-geracao_AAAA@AAAAMMDD.<extensão>`; o carimbo é a data do `Last-Modified` do objeto no bucket e o lake converte a versão mais recente.
- O dicionário de dados do ONS (PDF e JSON) fica no mesmo diretório e o fetcher não o baixa; as descrições da seção Variáveis vêm do JSON do dicionário, conferidas contra os valores observados.

## Conteúdo

- Unidade de análise: uma unidade geradora de uma usina despachada.
- Uma única carga com 5.837 linhas em 2026-11-15 (retrato do dia; sem histórico).

## Variáveis

Descrições do dicionário de dados do ONS (JSON publicado com o conjunto), adaptadas ao contrato de colunas. Os nomes do lake seguem o glossário do lake e vêm do contrato (`contratos/<dataset>.columns.toml`); a coluna 'Na fonte' mostra o nome da coluna no arquivo do ONS.

| Coluna no lake | Na fonte | Tipo | Descrição | Unidade / códigos | Período |
|---|---|---|---|---|---|
| `sigla_subsistema` | `id_subsistema` | texto | Sigla do subsistema do Sistema Interligado Nacional (SIN): N (Norte), NE (Nordeste), S (Sul) e SE (Sudeste/Centro-Oeste). Em parte dos arquivos a fonte completa a sigla de uma letra com um espaço no fim (`N `); o lake a grava sem espaços nas pontas (`N`). | — | — |
| `nome_subsistema` | `nom_subsistema` | texto | Nome do subsistema do SIN, como o ONS publica. A caixa varia entre arquivos (`NORDESTE`, `Nordeste`); o espaço no fim que a fonte traz em parte deles (`NORDESTE       `) não vai para o lake. | — | — |
| `sigla_uf` | `id_estado` | texto | Sigla da unidade da federação onde está a usina. | — | — |
| `nome_uf` | `nom_estado` | texto | Nome da unidade da federação, como o ONS publica. | — | — |
| `nome_modalidade_operacao` | `nom_modalidadeoperacao` | texto | Modalidade de operação da usina (`TIPO I`, `TIPO II-A`...). | — | — |
| `nome_agente_proprietario` | `nom_agenteproprietario` | texto | Agente proprietário da usina. | — | — |
| `nome_agente_operador` | `nom_agenteoperador` | texto | Agente operador da usina. | — | — |
| `nome_tipo_usina` | `nom_tipousina` | texto | Tipo da usina (eolielétrica, fotovoltaica, hidroelétrica, nuclear ou térmica). | — | — |
| `nome_usina` | `nom_usina` | texto | Nome da usina. | — | — |
| `codigo_ceg` | `ceg` | texto | Código Único do Empreendimento de Geração (CEG), da ANEEL. | — | — |
| `nome_unidade_geradora` | `nom_unidadegeradora` | texto | Nome da unidade geradora, em texto de largura fixa (41 caracteres) como o ONS publica. | — | — |
| `codigo_equipamento` | `cod_equipamento` | texto | Código do equipamento (unidade geradora), em texto de largura fixa (20 caracteres). | — | — |
| `codigo_operacional_unidade_geradora` | `num_unidadegeradora` | texto | Código operacional da unidade geradora, alfanumérico (`01`, `R12`, `XXXX`), em texto de largura fixa (6 caracteres). | — | — |
| `nome_combustivel` | `nom_combustivel` | texto | Combustível da unidade geradora. | — | — |
| `data_liberacao_comissionamento` | `dat_entradateste` | data | Data da liberação para entrada em comissionamento; nula quando a fonte não informa. | — | — |
| `data_liberacao_operacao_comercial` | `dat_entradaoperacao` | data | Data da liberação para entrada em operação comercial. | — | — |
| `data_desativacao` | `dat_desativacao` | data | Data de desativação da unidade geradora; nula enquanto a unidade está ativa. | — | — |
| `potencia_efetiva_mw` | `val_potenciaefetiva` | número | Potência nominal da unidade geradora, conforme documento normativo da ANEEL, em MW. | MW | — |

Colunas do dicionário oficial que o arquivo não traz: `id_ons`.

## No lake

- Dataset `ons/capacidade-geracao`, sem partição (arquivo único); um Parquet por arquivo de origem.
- Os nomes e os tipos das colunas vêm do contrato de colunas do fetcher (`contratos/capacidade-geracao.columns.toml`), que guarda também o nome de cada coluna no arquivo do ONS (`nome_na_fonte`). O conversor lê o Parquet ou o CSV (`;`, UTF-8 ou ISO-8859-1; o CSV todo como texto) e grava o Parquet tipado, igual em todos os anos: números como `double` (ou `decimal(18,2)` nos preços), datas como `date`, instantes como `timestamp` sem fuso (horário de Brasília) e códigos como texto. Os números que o ONS publica como texto (oito casas decimais, zero como `0E-8`) e o texto vazio nas colunas numéricas (nulo) passam pelo mesmo contrato. Uma coluna nova no arquivo do ONS faz a conversão falhar, com o nome da coluna, até o contrato a declarar.
- Nomes anteriores (lake gerado antes do contrato de colunas; reconstruir a fonte, não reconverter por cima): `id_subsistema` → `sigla_subsistema`; `nom_subsistema` → `nome_subsistema`; `id_estado` → `sigla_uf`; `nom_estado` → `nome_uf`; `nom_modalidadeoperacao` → `nome_modalidade_operacao`; `nom_agenteproprietario` → `nome_agente_proprietario`; `nom_agenteoperador` → `nome_agente_operador`; `nom_tipousina` → `nome_tipo_usina`; `nom_usina` → `nome_usina`; `ceg` → `codigo_ceg`; `nom_unidadegeradora` → `nome_unidade_geradora`; `cod_equipamento` → `codigo_equipamento`; `num_unidadegeradora` → `codigo_operacional_unidade_geradora`; `nom_combustivel` → `nome_combustivel`; `dat_entradateste` → `data_liberacao_comissionamento`; `dat_entradaoperacao` → `data_liberacao_operacao_comercial`; `dat_desativacao` → `data_desativacao`; `val_potenciaefetiva` → `potencia_efetiva_mw`.
- O texto é gravado sem espaços nas pontas (o bruto preserva o original); o texto que fica vazio depois de aparar vira nulo.

## Cuidados de uso

- **Sem histórico.** O ONS lê os dados das origens e atualiza o arquivo todo dia; o lake guarda só o retrato mais recente. Para uma série, guarde as versões do bruto.
- `data_desativacao` nula significa unidade ativa (4.736 das 5.837 unidades em 2026-11).
- O dicionário oficial lista `id_ons` (identificador da usina), mas o arquivo do ONS não traz essa coluna.
- **Espaços nas pontas do texto.** O bruto traz valores preenchidos com espaços em: `nome_subsistema` (5.837 linhas); `codigo_equipamento` (5.837 linhas); `codigo_operacional_unidade_geradora` (5.837 linhas). O lake os grava sem espaços nas pontas; não é preciso aplicar `trim`.

## Exemplos

Potência efetiva ativa por tipo de usina e subsistema, em MW.

```python
import duckdb

duckdb.sql("""
    SELECT nome_tipo_usina, sigla_subsistema, round(sum(potencia_efetiva_mw), 0) AS mw
    FROM read_parquet('lake/ons/capacidade-geracao/**/*.parquet', hive_partitioning = true, union_by_name = true)
    WHERE data_desativacao IS NULL
    GROUP BY 1, 2
    ORDER BY 3 DESC
    LIMIT 10
""").show()
```

## Referências

- Conjunto no portal de dados abertos do ONS: https://dados.ons.org.br/dataset/capacidade-geracao
- Dicionário de dados (PDF): https://ons-aws-prod-opendata.s3.amazonaws.com/dataset/capacidade-geracao/DicionarioDados_Capacidade_Instalada_Geracao.pdf
- Programa de dados abertos da AWS com o catálogo do ONS: https://registry.opendata.aws/ons-opendata-portal/
