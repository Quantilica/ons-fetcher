---
dataset:
  id: fator-capacidade-2
  fonte: ons
  titulo: "Fator de Capacidade de Geração Eólica e Solar (ONS)"
  resumo: "Fator de capacidade de usinas e conjuntos eólicos e solares despachados pelo ONS, em base horária: a razão entre a geração e a capacidade instalada."
  orgao: Operador Nacional do Sistema Elétrico (ONS)
  pagina_oficial: https://dados.ons.org.br/dataset/fator-capacidade-2
  licenca: "Creative Commons Atribuição (CC BY), conforme o portal de dados abertos do ONS: https://dados.ons.org.br/dataset/fator-capacidade-2"
  periodicidade: "diária (o ONS atualiza duas vezes ao dia)"
  cobertura: {inicio: 2009, fim: em-curso}
  unidade: "o fator de capacidade de uma usina ou conjunto eólico ou solar em uma hora"
  granularidade: {espacial: "usina ou conjunto, com ponto de conexão e coordenadas", temporal: "horária"}
  formato_bruto: "arquivos Parquet (ou CSV com ponto e vírgula, quando não há Parquet) no bucket público S3 do ONS, um por ano e, desde 2022, um por mês"
  lake: {estado: convertido, particoes: [ano, mes], chave: [ano, mes, nome_usina_conjunto, codigo_ons_usina_conjunto, data_hora_referencia], colunas: 22}
  unidades_de_medida:
    latitude_subestacao_coletora: "graus"
    longitude_subestacao_coletora: "graus"
    latitude_ponto_conexao: "graus"
    longitude_ponto_conexao: "graus"
    geracao_programada_mwmed: "MWmed"
    geracao_verificada_mwmed: "MWmed"
    capacidade_instalada_mw: "MW"
    fator_capacidade: "razão geração/capacidade"
  dados_pessoais: nenhum
  eras: []
  revisado_em: 2026-11-15
  versao_fetcher: 0.3.0
---

# Fator de Capacidade de Geração Eólica e Solar

## Resumo

Fator de capacidade de usinas e conjuntos eólicos e solares despachados pelo ONS, em base horária: a razão entre a geração e a capacidade instalada.

## Ficha técnica

<!-- gerado:ficha -->

| Campo | Valor |
|---|---|
| Dataset | `ons/fator-capacidade-2` |
| Órgão | Operador Nacional do Sistema Elétrico (ONS) |
| Página oficial | https://dados.ons.org.br/dataset/fator-capacidade-2 |
| Licença | Creative Commons Atribuição (CC BY), conforme o portal de dados abertos do ONS: https://dados.ons.org.br/dataset/fator-capacidade-2 |
| Periodicidade | diária (o ONS atualiza duas vezes ao dia) |
| Cobertura | 2009 a em-curso |
| Unidade (uma linha) | o fator de capacidade de uma usina ou conjunto eólico ou solar em uma hora |
| Granularidade | espacial: usina ou conjunto, com ponto de conexão e coordenadas; temporal: horária |
| Formato bruto | arquivos Parquet (ou CSV com ponto e vírgula, quando não há Parquet) no bucket público S3 do ONS, um por ano e, desde 2022, um por mês |
| Estado no lake | convertido |
| Partições | `ano`, `mes` |
| Chave | `ano`, `mes`, `nome_usina_conjunto`, `codigo_ons_usina_conjunto`, `data_hora_referencia` |
| Colunas | 22 |
| Unidades de medida | `latitude_subestacao_coletora`: graus; `longitude_subestacao_coletora`: graus; `latitude_ponto_conexao`: graus; `longitude_ponto_conexao`: graus; `geracao_programada_mwmed`: MWmed; `geracao_verificada_mwmed`: MWmed; `capacidade_instalada_mw`: MW; `fator_capacidade`: razão geração/capacidade |
| Dados pessoais | nenhum |
| Eras | nenhuma |
| Revisado em | 2026-11-15 |
| Versão do fetcher | 0.3.0 |

## Origem e coleta

- Fonte: Portal de Dados Abertos do ONS (conjunto `fator-capacidade-2`, https://dados.ons.org.br/dataset/fator-capacidade-2). Os arquivos ficam no bucket público S3 do ONS, em `dataset/fator_capacidade_2_di/`.
- O ONS publica um arquivo por ano (2000 a 2021) e por mês (desde 2022) com o prefixo `FATOR_CAPACIDADE-2` (`FATOR_CAPACIDADE-2_AAAA.parquet`; mensais `..._AAAA_MM`), cada um também em CSV e em XLSX. Listagem do bucket em 2026-11-15: 72 arquivos Parquet e 72 CSV, de 2009 a 2026.
- No bruto, o arquivo fica em `geracao/fator-capacidade-2_AAAA[_MM]@AAAAMMDD.<extensão>`; o carimbo é a data do `Last-Modified` do objeto no bucket e o lake converte a versão mais recente.
- O dicionário de dados do ONS (PDF e JSON) fica no mesmo diretório e o fetcher não o baixa; as descrições da seção Variáveis vêm do JSON do dicionário, conferidas contra os valores observados.
- **Conferência por amostra.** Os arquivos deste conjunto são grandes; esta página foi conferida em 5 arquivos (de 72 Parquet publicados), escolhidos para cobrir os extremos e as quebras de formato.

## Conteúdo

- Unidade de análise: o fator de capacidade de uma usina ou conjunto eólico ou solar em uma hora.
- 5 arquivos convertidos (amostra), de 2009 a 2026-10: 6.958 linhas no primeiro e 175.560 no último; 1.764.382 linhas no total. O arquivo do ano corrente cresce a cada atualização.

## Variáveis

Descrições do dicionário de dados do ONS (JSON publicado com o conjunto), adaptadas ao contrato de colunas. Os nomes do lake seguem o glossário do lake e vêm do contrato (`contratos/<dataset>.columns.toml`); a coluna 'Na fonte' mostra o nome da coluna no arquivo do ONS.

| Coluna no lake | Na fonte | Tipo | Descrição | Unidade / códigos | Período |
|---|---|---|---|---|---|
| `sigla_subsistema` | `id_subsistema` | texto | Sigla do subsistema do Sistema Interligado Nacional (SIN): N (Norte), NE (Nordeste), S (Sul) e SE (Sudeste/Centro-Oeste). Em parte dos arquivos a fonte completa a sigla de uma letra com um espaço no fim (`N `); o lake a grava sem espaços nas pontas (`N`). | — | 2022-01 a 2026-10 |
| `nome_subsistema` | `nom_subsistema` | texto | Nome do subsistema do SIN, como o ONS publica. A caixa varia entre arquivos (`NORDESTE`, `Nordeste`); o espaço no fim que a fonte traz em parte deles (`NORDESTE       `) não vai para o lake. | — | 2022-01 a 2026-10 |
| `sigla_uf` | `id_estado` | texto | Sigla da unidade da federação da usina ou conjunto. | — | 2022-01 a 2026-10 |
| `nome_uf` | `nom_estado` | texto | Nome da unidade da federação, como o ONS publica (a caixa varia entre arquivos). | — | 2022-01 a 2026-10 |
| `codigo_ponto_conexao` | `cod_pontoconexao` | texto | Código do ponto de conexão da usina ou conjunto. | — | 2022-01 a 2026-10 |
| `nome_ponto_conexao` | `nom_pontoconexao` | texto | Nome do ponto de conexão da usina ou conjunto. | — | 2022-01 a 2026-10 |
| `nome_localizacao` | `nom_localizacao` | texto | Localização da usina ou conjunto (`Litoral` ou `Interior`); só existe para usinas do Nordeste e é nulo nas demais. | — | 2022-01 a 2026-10 |
| `latitude_subestacao_coletora` | `val_latitudesecoletora` | número | Latitude da subestação coletora da usina ou conjunto, em graus decimais. | graus | 2022-01 a 2026-10 |
| `longitude_subestacao_coletora` | `val_longitudesecoletora` | número | Longitude da subestação coletora da usina ou conjunto, em graus decimais. | graus | 2022-01 a 2026-10 |
| `latitude_ponto_conexao` | `val_latitudepontoconexao` | número | Latitude do ponto de conexão, em graus decimais. | graus | 2022-01 a 2026-10 |
| `longitude_ponto_conexao` | `val_longitudepontoconexao` | número | Longitude do ponto de conexão, em graus decimais. | graus | 2022-01 a 2026-10 |
| `nome_modalidade_operacao` | `nom_modalidadeoperacao` | texto | Modalidade de operação (`Tipo I`, `Tipo II-B`, `Conjunto de Usinas`...), como o ONS publica. | — | 2022-01 a 2026-10 |
| `nome_tipo_usina` | `nom_tipousina` | texto | Tipo da usina (`Eólica` ou `Solar`). | — | 2022-01 a 2026-10 |
| `nome_usina_conjunto` | `nom_usina_conjunto` | texto | Nome da usina ou do conjunto de usinas. | — | 2022-01 a 2026-10 |
| `codigo_ons_usina_conjunto` | `id_ons` | texto | Identificador da usina ou do conjunto no ONS. | — | 2022-01 a 2026-10 |
| `codigo_ceg` | `ceg` | texto | Código Único do Empreendimento de Geração (CEG), da ANEEL; `-` quando o registro não tem CEG (conjuntos). | — | 2022-01 a 2026-10 |
| `data_hora_referencia` | `din_instante` | data e hora | Instante de referência da medida, em base horária. O ONS não informa fuso: o valor é o horário de Brasília (UTC-3) da fonte, gravado sem fuso e sem conversão. | — | 2022-01 a 2026-10 |
| `geracao_programada_mwmed` | `val_geracaoprogramada` | número | Geração programada na hora, em MWmed. | MWmed | 2022-01 a 2026-10 |
| `geracao_verificada_mwmed` | `val_geracaoverificada` | número | Geração verificada na hora, em MWmed. | MWmed | 2022-01 a 2026-10 |
| `capacidade_instalada_mw` | `val_capacidadeinstalada` | número | Capacidade instalada da usina ou conjunto, em MW. | MW | 2022-01 a 2026-10 |
| `fator_capacidade` | `val_fatorcapacidade` | número | Fator de capacidade: relação entre a geração verificada e a capacidade instalada (1 = capacidade plena). A fonte publica valores acima de 1 e levemente negativos, preservados. | razão geração/capacidade | 2022-01 a 2026-10 |
| `periodicidade` | `periodicidade` | texto | Periodicidade do arquivo de origem: `mensal` (um arquivo por mês) ou `anual`. Coluna que o conversor acrescenta; não vem do ONS. | — | 2022-01 a 2026-10 |

## No lake

- Dataset `ons/fator-capacidade-2`, particionado por `ano`, `mes`; um Parquet por arquivo de origem.
- Os nomes e os tipos das colunas vêm do contrato de colunas do fetcher (`contratos/fator-capacidade-2.columns.toml`), que guarda também o nome de cada coluna no arquivo do ONS (`nome_na_fonte`). O conversor lê o Parquet ou o CSV (`;`, UTF-8 ou ISO-8859-1; o CSV todo como texto) e grava o Parquet tipado, igual em todos os anos: números como `double` (ou `decimal(18,2)` nos preços), datas como `date`, instantes como `timestamp` sem fuso (horário de Brasília) e códigos como texto. Os números que o ONS publica como texto (oito casas decimais, zero como `0E-8`) e o texto vazio nas colunas numéricas (nulo) passam pelo mesmo contrato. Uma coluna nova no arquivo do ONS faz a conversão falhar, com o nome da coluna, até o contrato a declarar.
- Nomes anteriores (lake gerado antes do contrato de colunas; reconstruir a fonte, não reconverter por cima): `id_subsistema` → `sigla_subsistema`; `nom_subsistema` → `nome_subsistema`; `id_estado` → `sigla_uf`; `nom_estado` → `nome_uf`; `cod_pontoconexao` → `codigo_ponto_conexao`; `nom_pontoconexao` → `nome_ponto_conexao`; `nom_localizacao` → `nome_localizacao`; `val_latitudesecoletora` → `latitude_subestacao_coletora`; `val_longitudesecoletora` → `longitude_subestacao_coletora`; `val_latitudepontoconexao` → `latitude_ponto_conexao`; `val_longitudepontoconexao` → `longitude_ponto_conexao`; `nom_modalidadeoperacao` → `nome_modalidade_operacao`; `nom_tipousina` → `nome_tipo_usina`; `nom_usina_conjunto` → `nome_usina_conjunto`; `id_ons` → `codigo_ons_usina_conjunto`; `ceg` → `codigo_ceg`; `din_instante` → `data_hora_referencia`; `val_geracaoprogramada` → `geracao_programada_mwmed`; `val_geracaoverificada` → `geracao_verificada_mwmed`; `val_capacidadeinstalada` → `capacidade_instalada_mw`; `val_fatorcapacidade` → `fator_capacidade`.
- A partição vem do nome do arquivo (`FATOR_CAPACIDADE-2_AAAA`; `_AAAA_MM` nos mensais, com `mes = 0` nos anuais) e não é uma coluna do Parquet.
- A coluna `periodicidade` (`anual` ou `mensal`) é acrescentada pelo conversor.
- O texto é gravado sem espaços nas pontas (o bruto preserva o original); o texto que fica vazio depois de aparar vira nulo.

## Cuidados de uso

- **Cada arquivo é a série do período, com o ano corrente em atualização.** O ONS reenvia o arquivo do ano (ou do mês) corrente e avisa que os dados passam por consistência; valores já publicados podem mudar. Reconverta depois de cada atualização antes de fechar um período.
- **Granularidade mista:** os arquivos anuais (de 2009 a 2021, com o prefixo `FATOR_CAPACIDADE`) e os mensais (desde 2022, `FATOR_CAPACIDADE-2`) convivem em `ano` e `mes`, com `mes = 0` para os anuais e a coluna `periodicidade`.
- `geracao_programada_mwmed`, `geracao_verificada_mwmed` e `capacidade_instalada_mw` (e `fator_capacidade`, exceto no arquivo mais recente) são texto na origem; o contrato os converte para `double`. Parte das linhas de `geracao_programada_mwmed` vem com texto vazio no Parquet; o lake as grava como nulo, igual ao CSV de origem.
- A coluna `nome_localizacao` só tem conteúdo para usinas da região Nordeste (descrição oficial).

## Exemplos

Fator de capacidade médio das usinas solares e eólicas em 2026-10, por tipo.

```python
import duckdb

duckdb.sql("""
    SELECT nome_tipo_usina, round(avg(fator_capacidade), 3) AS fator_medio
    FROM read_parquet('lake/ons/fator-capacidade-2/**/*.parquet', hive_partitioning = true, union_by_name = true)
    WHERE ano = 2026 AND mes = 10
    GROUP BY 1
""").show()
```

## Referências

- Conjunto no portal de dados abertos do ONS: https://dados.ons.org.br/dataset/fator-capacidade-2
- Dicionário de dados (PDF): https://ons-aws-prod-opendata.s3.amazonaws.com/dataset/fator_capacidade_2_di/DicionarioDados_FatorCapacidade.pdf
- Programa de dados abertos da AWS com o catálogo do ONS: https://registry.opendata.aws/ons-opendata-portal/
