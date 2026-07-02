# SEO Analytics Pipeline

Pipeline de dados que automatiza a consolidacao de relatorios mensais de SEO
organico de uma carteira de clientes de e-commerce. Le os exports de cada
cliente, padroniza e valida os dados, grava numa camada analitica (DuckDB +
Parquet) e gera um relatorio consolidado com a variacao mes a mes.

Nasceu de um problema real: consolidar na mao, todo mes, os relatorios de
dezenas de clientes. Aqui o trabalho manual vira um pipeline ETL reprodutivel.

## Arquitetura

```
data/raw/*.csv              ->  ingest    ->  camada RAW (pandas)
(exports por cliente/mes)                     un arquivo por cliente/mes

RAW  ->  transform  ->  fact_channel        (cliente x mes x canal, flag organico)
                    ->  fact_client_month    (organico consolidado + share)

fact_*  ->  quality  ->  checagens (duplicidade, valores negativos,
                          cliente sem canal organico, share fora de [0,1])

fact_*  ->  load     ->  DuckDB (SQL)  +  Parquet (colunar)

fact_client_month  ->  report  ->  relatorio_organico_consolidado.xlsx / .csv
```

Fluxo em camadas inspirado na arquitetura medallion (raw -> curado -> consumo).

## Regra de negocio

O "Organico total" de cada cliente e a soma de tres canais do GA4:

```
Organico = Organic Search + Organic Shopping + Organic Social
```

Definida em `config/clients.yaml` (`organic_channels`), entao muda em um lugar so.

## Stack

- **Python** (pandas) para ingestao e transformacao
- **DuckDB** como banco analitico consultavel via SQL
- **Parquet** (pyarrow) para a camada curada em arquivo
- **pytest** para testes da regra de negocio
- **PyYAML** para configuracao

## Como rodar

```bash
# 1. dependencias
pip install -r requirements.txt

# 2. dados de exemplo (simula os exports do GA4)
python scripts/generate_sample_data.py

# 3. pipeline completo
python main.py
# ou, falhando em qualquer problema de qualidade:
python main.py --strict

# 4. testes
python -m pytest -q
```

O relatorio final sai em `data/output/relatorio_organico_consolidado.xlsx`
(abas Resumo e Por Cliente).

## Consultando o warehouse com SQL

```python
import duckdb
con = duckdb.connect("data/warehouse/seo.duckdb")
con.execute("""
    SELECT channel, SUM(sessions) AS sessoes
    FROM fact_channel
    WHERE is_organic AND month = '2026-05'
    GROUP BY channel ORDER BY sessoes DESC
""").df()
```

## Usando com dados reais

Troque os CSVs de `data/raw/` pelos exports reais do GA4 (relatorio de
Sessoes por canal), seguindo o padrao de nome `{client_id}_{AAAA-MM}.csv`.
As colunas esperadas: `Default channel group`, `Sessions`, `Total users`,
`Conversions`, `Total revenue`. O `.gitignore` ja impede que dados reais de
clientes sejam commitados.

Proximo passo natural (roadmap): trocar a ingestao por CSV pela API do GA4 e
agendar o pipeline com um orquestrador (ex.: Apache Airflow).

## Estrutura

```
seo-analytics-pipeline/
├── config/clients.yaml          # carteira e canais organicos
├── scripts/generate_sample_data.py
├── src/
│   ├── config.py                # carrega configuracao
│   ├── ingest.py                # RAW: le os CSVs
│   ├── transform.py             # padroniza canais e consolida organico
│   ├── quality.py               # checagens de qualidade
│   ├── load.py                  # grava DuckDB + Parquet
│   ├── report.py                # relatorio mes a mes
│   └── pipeline.py              # orquestra tudo
├── tests/test_transform.py      # testes da regra de negocio
├── main.py                      # CLI
└── requirements.txt
```
