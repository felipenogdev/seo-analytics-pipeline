"""
Camada RAW: le todos os exports de data/raw/ e junta num unico DataFrame.

Convencao de nome do arquivo: {client_id}_{YYYY-MM}.csv
Ex.: moda_bella_2026-05.csv
"""
from __future__ import annotations

import logging
import re
from pathlib import Path

import pandas as pd

from src.config import RAW_DIR

logger = logging.getLogger(__name__)

FILENAME_RE = re.compile(r"^(?P<client_id>.+)_(?P<month>\d{4}-\d{2})$")

# mapeia colunas do export do GA4 para nomes internos do pipeline
COLUMN_MAP = {
    "Default channel group": "channel",
    "Sessions": "sessions",
    "Total users": "users",
    "Conversions": "conversions",
    "Total revenue": "revenue",
}


def _parse_filename(path: Path) -> tuple[str, str]:
    m = FILENAME_RE.match(path.stem)
    if not m:
        raise ValueError(
            f"Arquivo fora do padrao esperado '{{client_id}}_{{YYYY-MM}}.csv': {path.name}"
        )
    return m.group("client_id"), m.group("month")


def read_raw(raw_dir: Path = RAW_DIR) -> pd.DataFrame:
    files = sorted(raw_dir.glob("*.csv"))
    if not files:
        raise FileNotFoundError(
            f"Nenhum CSV em {raw_dir}. Rode: python scripts/generate_sample_data.py"
        )

    frames: list[pd.DataFrame] = []
    for path in files:
        client_id, month = _parse_filename(path)
        df = pd.read_csv(path)
        missing = set(COLUMN_MAP) - set(df.columns)
        if missing:
            raise ValueError(f"{path.name} sem as colunas {missing}")
        df = df.rename(columns=COLUMN_MAP)[list(COLUMN_MAP.values())]
        df.insert(0, "client_id", client_id)
        df.insert(1, "month", month)
        df["source_file"] = path.name
        frames.append(df)
        logger.info("RAW lido: %s (%d linhas)", path.name, len(df))

    raw = pd.concat(frames, ignore_index=True)
    logger.info("RAW total: %d linhas de %d arquivos", len(raw), len(files))
    return raw
