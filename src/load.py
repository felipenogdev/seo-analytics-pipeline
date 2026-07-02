"""
Camada de carga: grava as tabelas curadas no DuckDB (banco analitico em
arquivo) e tambem em Parquet, formato colunar padrao de engenharia de dados.
"""
from __future__ import annotations

import logging

import duckdb
import pandas as pd

from src.config import DUCKDB_PATH, WAREHOUSE_DIR

logger = logging.getLogger(__name__)


def load(fact_channel: pd.DataFrame, client_month: pd.DataFrame) -> None:
    WAREHOUSE_DIR.mkdir(parents=True, exist_ok=True)

    # Parquet (camada curada em arquivo)
    fact_channel.to_parquet(WAREHOUSE_DIR / "fact_channel.parquet", index=False)
    client_month.to_parquet(WAREHOUSE_DIR / "fact_client_month.parquet", index=False)

    # DuckDB (consultavel via SQL)
    con = duckdb.connect(str(DUCKDB_PATH))
    try:
        con.register("fc", fact_channel)
        con.register("cm", client_month)
        con.execute("CREATE OR REPLACE TABLE fact_channel AS SELECT * FROM fc")
        con.execute("CREATE OR REPLACE TABLE fact_client_month AS SELECT * FROM cm")
        n1 = con.execute("SELECT COUNT(*) FROM fact_channel").fetchone()[0]
        n2 = con.execute("SELECT COUNT(*) FROM fact_client_month").fetchone()[0]
        logger.info("CARGA: DuckDB gravado (%d fact_channel, %d fact_client_month)", n1, n2)
    finally:
        con.close()
    logger.info("CARGA: Parquet gravado em %s", WAREHOUSE_DIR)
