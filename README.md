# ons-fetcher

[![CI](https://github.com/Quantilica/ons-fetcher/actions/workflows/test.yml/badge.svg)](https://github.com/Quantilica/ons-fetcher/actions/workflows/test.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](https://opensource.org/licenses/MIT)

Coletor e conversor Lake Hive para dados abertos de **Operador Nacional do Sistema Elétrico** (`ons`), parte do ecossistema [Quantilica](https://quantilica.com).

## Instalação

### Via CLI Quantilica (recomendado)

```bash
quantilica install ons
```

Para instalar com suporte à conversão Parquet Lake:

```bash
quantilica install ons --extra analysis
```

### Como biblioteca Python

```bash
uv add ons-fetcher --index https://index.quantilica.com/simple/
```

Com o extra de análise analítica:

```bash
uv add 'ons-fetcher[analysis]' --index https://index.quantilica.com/simple/
```

## Uso via CLI

```bash
# Listar os arquivos dos conjuntos R1 (os que baixam hoje)
quantilica ons list

# Catálogo completo (R1 + listados) e descoberta de novidades na fonte
quantilica ons catalogo programacao
quantilica ons discover

# Verificar novos arquivos e frescor
quantilica ons check

# Sincronizar arquivos para o diretório local bruto
quantilica ons sync -o /data/ons

# Converter acervo bruto para o Universal Hive Parquet Lake
quantilica ons convert -i /data/ons --lake /data/lake
```

## Parquet tipado e contrato de colunas

O Parquet do lake é **tipado** e tem nomes descritivos em português (`din_instante` → `data_hora_referencia`, `val_cargaenergiamwmed` → `carga_energia_mwmed`, `nom_subsistema` → `nome_subsistema`, `id_estado` → `sigla_uf`). Medidas viram `double` com a unidade no nome (`_mwmed`, `_mwmes`, `_m3s`, `_hm3`), os preços do CMO e do CVU viram `decimal(18,2)`, datas viram `date`, instantes viram `timestamp` sem fuso (o ONS publica o horário de Brasília, sem fuso) e os códigos (`cod_*`, `ceg`, identificadores do ONS) ficam como texto, com os zeros à esquerda que a fonte tiver. O tipo é o mesmo em todos os anos, inclusive nos Parquet antigos que trazem números como texto (oito casas decimais, zero como `0E-8`) e nos CSV.

Cada dataset tem um contrato de colunas, um arquivo `contratos/<dataset_id>.columns.toml` empacotado com o fetcher. Ele é a fonte única de nomes e tipos: diz o nome da coluna no lake, o nome na fonte, o tipo, o formato da data, as sentinelas que viram nulo e a descrição e a unidade que alimentam a documentação. O conversor o lê por `ons_fetcher.lake.contrato(dataset_id)`; o rodapé do arquivo registra `quantilica.schema_version`, `quantilica.contract.version` e a contagem de valores que viraram nulo por falha de conversão (`quantilica.cast_nulls`).

- Uma coluna nova no arquivo do ONS **faz a conversão do arquivo falhar**, com o nome da coluna na mensagem: declare-a no contrato (e suba `contract_version`) antes de reconverter.
- Um valor que não converte para o tipo derruba o arquivo quando passa de 0,1% das linhas; abaixo disso vira nulo e é contado no rodapé.
- Mudar o contrato (versão ou conteúdo) faz o próximo `convert` reconverter os arquivos, sem `--force`.
- O Parquet com mais de 5 milhões de linhas (um arquivo de `newave-resultados-pmo` tem 35 milhões) é lido e gravado em fluxo, sem carregar o arquivo inteiro; o resultado é o mesmo.
- Os textos de largura fixa do ONS (`NORDESTE       `, `N `) são espelhados como vêm, com os espaços; aplique `trim` ao juntar.

## Cobertura do catálogo

O CKAN do ONS publica 93 pacotes (2026-12-25). O catálogo cobre os 93: 92 pacotes em
93 conjuntos (os resultados do NEWAVE são um pacote com dois conjuntos), em 8 grupos
temáticos e no PMO, mais 1 link externo excluído.

| Grupo | Conjuntos | R1 (baixa) | Listado |
|---|---:|---:|---:|
| carga | 8 | 3 | 5 |
| hidrologia | 17 | 9 | 8 |
| geracao | 13 | 2 | 11 |
| precos | 4 | 3 | 1 |
| intercambio | 6 | 3 | 3 |
| cadastros | 9 | 3 | 6 |
| programacao | 7 | 0 | 7 |
| indicadores | 23 | 0 | 23 |
| PMO e NEWAVE (6 grupos, um por conjunto) | 6 | 5 | 1 |

`list` e `sync` operam só no tier R1; os demais ficam listados (`catalogo`) com
download previsto para releases futuras. Os conjuntos do PMO e do NEWAVE nascem na
gramática do identificador: cada um é o seu grupo, a sua pasta no bruto e o seu dataset
no lake (`newave-matriz-pmo`, `newave-previsao-unsi-pmo`, `newave-resultados-pmo`,
`newave-resultados-media-pmo`, `previsao-carga-global-pmo`); o apelido `pmo` baixa
todos e `newave` baixa os quatro do NEWAVE. O sexto,
`estudos-gt-novomodelo-ct-pmo-pld`, são dois ZIPs de 36,5 GB com os decks e as saídas
do modelo (não é tabela) e fica só listado: o `sync` não o baixa.

## Documentação dos dados

O que cada dataset contém, de onde vem, como chega ao lake e os cuidados de uso: [docs/README.md](docs/README.md).

## Licença

Distribuído sob licença MIT. Consulte [LICENSE](LICENSE) para mais detalhes.
