---
dataset:
  id: cvu-usitermica
  fonte: ons
  titulo: "CVU das Usina Térmicas (ONS)"
  resumo: "Custo Variável Unitário (CVU) das usinas térmicas considerado no Programa Mensal da Operação (PMO), usado nos modelos NEWAVE, DECOMP e DESSEM e na programação da operação."
  orgao: Operador Nacional do Sistema Elétrico (ONS)
  pagina_oficial: https://dados.ons.org.br/dataset/cvu-usitermica
  licenca: "Creative Commons Atribuição (CC BY), conforme o portal de dados abertos do ONS: https://dados.ons.org.br/dataset/cvu-usitermica"
  periodicidade: "diária (o ONS atualiza duas vezes ao dia)"
  cobertura: {inicio: 2005, fim: em-curso}
  unidade: "o CVU de uma usina térmica em uma semana operativa (revisão do PMO)"
  granularidade: {espacial: "usina térmica (com subsistema)", temporal: "semanal (por revisão do PMO)"}
  formato_bruto: "arquivos Parquet (ou CSV com ponto e vírgula, quando não há Parquet) no bucket público S3 do ONS, um por ano"
  lake: {estado: convertido, particoes: [ano], chave: [ano, data_inicio_semana_operativa, codigo_usina_planejamento, numero_revisao_pmo], colunas: 11}
  unidades_de_medida:
    valor_custo_variavel_unitario: "R$/MWh"
    ano_referencia_pmo: "ano"
    mes_referencia_pmo: "mês (1 a 12)"
    numero_revisao_pmo: "número da revisão do PMO"
  dados_pessoais: nenhum
  eras: []
  revisado_em: 2026-11-15
  versao_fetcher: 0.3.0
---

# CVU das Usina Térmicas

## Resumo

Custo Variável Unitário (CVU) das usinas térmicas considerado no Programa Mensal da Operação (PMO), usado nos modelos NEWAVE, DECOMP e DESSEM e na programação da operação.

## Ficha técnica

<!-- gerado:ficha -->

| Campo | Valor |
|---|---|
| Dataset | `ons/cvu-usitermica` |
| Órgão | Operador Nacional do Sistema Elétrico (ONS) |
| Página oficial | https://dados.ons.org.br/dataset/cvu-usitermica |
| Licença | Creative Commons Atribuição (CC BY), conforme o portal de dados abertos do ONS: https://dados.ons.org.br/dataset/cvu-usitermica |
| Periodicidade | diária (o ONS atualiza duas vezes ao dia) |
| Cobertura | 2005 a em-curso |
| Unidade (uma linha) | o CVU de uma usina térmica em uma semana operativa (revisão do PMO) |
| Granularidade | espacial: usina térmica (com subsistema); temporal: semanal (por revisão do PMO) |
| Formato bruto | arquivos Parquet (ou CSV com ponto e vírgula, quando não há Parquet) no bucket público S3 do ONS, um por ano |
| Estado no lake | convertido |
| Partições | `ano` |
| Chave | `ano`, `data_inicio_semana_operativa`, `codigo_usina_planejamento`, `numero_revisao_pmo` |
| Colunas | 11 |
| Unidades de medida | `valor_custo_variavel_unitario`: R$/MWh; `ano_referencia_pmo`: ano; `mes_referencia_pmo`: mês (1 a 12); `numero_revisao_pmo`: número da revisão do PMO; `codigo_usina_planejamento`: código (sem unidade) |
| Dados pessoais | nenhum |
| Eras | nenhuma |
| Revisado em | 2026-11-15 |
| Versão do fetcher | 0.3.0 |

## Origem e coleta

- Fonte: Portal de Dados Abertos do ONS (conjunto `cvu-usitermica`, https://dados.ons.org.br/dataset/cvu-usitermica). Os arquivos ficam no bucket público S3 do ONS, em `dataset/cvu_usitermica_se/`.
- O ONS publica um arquivo por ano com o prefixo `CVU_USINA_TERMICA` (`CVU_USINA_TERMICA_AAAA.parquet`), cada um também em CSV e em XLSX. Listagem do bucket em 2026-11-15: 22 arquivos Parquet e 22 CSV, de 2005 a 2026.
- No bruto, o arquivo fica em `precos/cvu-usitermica_AAAA@AAAAMMDD.<extensão>`; o carimbo é a data do `Last-Modified` do objeto no bucket e o lake converte a versão mais recente.
- O dicionário de dados do ONS (PDF e JSON) fica no mesmo diretório e o fetcher não o baixa; as descrições da seção Variáveis vêm do JSON do dicionário, conferidas contra os valores observados.

## Conteúdo

- Unidade de análise: o CVU de uma usina térmica em uma semana operativa (revisão do PMO).
- 22 arquivos convertidos (todos os publicados), de 2005 a 2026: 3.085 linhas no primeiro e 4.776 no último; 107.395 linhas no total. O arquivo do ano corrente cresce a cada atualização.

## Variáveis

Descrições do dicionário de dados do ONS (JSON publicado com o conjunto), adaptadas ao contrato de colunas. Os nomes do lake seguem o glossário do lake e vêm do contrato (`contratos/<dataset>.columns.toml`); a coluna 'Na fonte' mostra o nome da coluna no arquivo do ONS.

| Coluna no lake | Na fonte | Tipo | Descrição | Unidade / códigos | Período |
|---|---|---|---|---|---|
| `data_inicio_semana_operativa` | `dat_iniciosemana` | data | Data de início da semana operativa. | — | 2005 a 2026 |
| `data_fim_semana_operativa` | `dat_fimsemana` | data | Data de fim da semana operativa. | — | 2005 a 2026 |
| `ano_referencia_pmo` | `ano_referencia` | inteiro | Ano de referência do Programa Mensal de Operação (PMO). | ano | 2005 a 2026 |
| `mes_referencia_pmo` | `mes_referencia` | inteiro | Mês de referência do PMO. | mês (1 a 12) | 2005 a 2026 |
| `numero_revisao_pmo` | `num_revisao` | inteiro | Número da revisão do PMO (0 é a versão inicial). | número da revisão | 2005 a 2026 |
| `nome_semana_operativa` | `nom_semanaoperativa` | texto | Nome do estudo da semana operativa (por exemplo, `PMO Abril 2005`). | — | 2005 a 2026 |
| `codigo_usina_planejamento` | `cod_usinaplanejamento` | texto | Código da usina nos modelos de planejamento e programação da operação; texto, não número. | — | 2005 a 2026 |
| `sigla_subsistema` | `id_subsistema` | texto | Sigla do subsistema do Sistema Interligado Nacional (SIN): N (Norte), NE (Nordeste), S (Sul) e SE (Sudeste/Centro-Oeste). Em parte dos arquivos a fonte completa a sigla de uma letra com um espaço no fim (`N `); o lake a grava sem espaços nas pontas (`N`). | — | 2005 a 2026 |
| `nome_subsistema` | `nom_subsistema` | texto | Nome do subsistema do SIN, como o ONS publica. A caixa varia entre arquivos (`NORDESTE`, `Nordeste`); o espaço no fim que a fonte traz em parte deles (`NORDESTE       `) não vai para o lake. | — | 2005 a 2026 |
| `nome_usina` | `nom_usina` | texto | Nome da usina termelétrica, como o ONS publica (abreviado). | — | 2005 a 2026 |
| `valor_custo_variavel_unitario` | `val_cvu` | decimal | Custo variável unitário (CVU) da usina na semana, em R$/MWh. | R$/MWh | 2005 a 2026 |

## No lake

- Dataset `ons/cvu-usitermica`, particionado por `ano`; um Parquet por arquivo de origem.
- Os nomes e os tipos das colunas vêm do contrato de colunas do fetcher (`contratos/cvu-usitermica.columns.toml`), que guarda também o nome de cada coluna no arquivo do ONS (`nome_na_fonte`). O conversor lê o Parquet ou o CSV (`;`, UTF-8 ou ISO-8859-1; o CSV todo como texto) e grava o Parquet tipado, igual em todos os anos: números como `double` (ou `decimal(18,2)` nos preços), datas como `date`, instantes como `timestamp` sem fuso (horário de Brasília) e códigos como texto. Os números que o ONS publica como texto (oito casas decimais, zero como `0E-8`) e o texto vazio nas colunas numéricas (nulo) passam pelo mesmo contrato. Uma coluna nova no arquivo do ONS faz a conversão falhar, com o nome da coluna, até o contrato a declarar.
- Nomes anteriores (lake gerado antes do contrato de colunas; reconstruir a fonte, não reconverter por cima): `dat_iniciosemana` → `data_inicio_semana_operativa`; `dat_fimsemana` → `data_fim_semana_operativa`; `ano_referencia` → `ano_referencia_pmo`; `mes_referencia` → `mes_referencia_pmo`; `num_revisao` → `numero_revisao_pmo`; `nom_semanaoperativa` → `nome_semana_operativa`; `cod_usinaplanejamento` → `codigo_usina_planejamento`; `id_subsistema` → `sigla_subsistema`; `nom_subsistema` → `nome_subsistema`; `nom_usina` → `nome_usina`; `val_cvu` → `valor_custo_variavel_unitario`.
- A partição vem do nome do arquivo (`CVU_USINA_TERMICA_AAAA`) e não é uma coluna do Parquet.
- O texto é gravado sem espaços nas pontas (o bruto preserva o original); o texto que fica vazio depois de aparar vira nulo.

## Cuidados de uso

- **Cada arquivo é a série do período, com o ano corrente em atualização.** O ONS reenvia o arquivo do ano (ou do mês) corrente e avisa que os dados passam por consistência; valores já publicados podem mudar. Reconverta depois de cada atualização antes de fechar um período.
- Em 2026 há 45 linhas repetidas mesmo com a revisão na chave; o ONS avisa que os dados passam por consistência recorrente e podem ser atualizados depois de publicados.
- Cada revisão do PMO republica o CVU da semana; para o valor vigente, use a maior `numero_revisao_pmo` da semana.

## Exemplos

CVU mais alto por usina na última semana publicada, em R$/MWh.

```python
import duckdb

duckdb.sql("""
    SELECT nome_usina, sigla_subsistema, valor_custo_variavel_unitario
    FROM read_parquet('lake/ons/cvu-usitermica/**/*.parquet', hive_partitioning = true, union_by_name = true)
    WHERE ano = 2026 AND data_inicio_semana_operativa = (SELECT max(data_inicio_semana_operativa) FROM read_parquet('lake/ons/cvu-usitermica/**/*.parquet', hive_partitioning = true, union_by_name = true) WHERE ano = 2026)
    QUALIFY numero_revisao_pmo = max(numero_revisao_pmo) OVER (PARTITION BY data_inicio_semana_operativa)
    ORDER BY valor_custo_variavel_unitario DESC
    LIMIT 10
""").show()
```

## Referências

- Conjunto no portal de dados abertos do ONS: https://dados.ons.org.br/dataset/cvu-usitermica
- Dicionário de dados (PDF): https://ons-aws-prod-opendata.s3.amazonaws.com/dataset/cvu_usitermica_se/DicionarioDados_CVU_UsinaTermica.pdf
- Programa de dados abertos da AWS com o catálogo do ONS: https://registry.opendata.aws/ons-opendata-portal/
