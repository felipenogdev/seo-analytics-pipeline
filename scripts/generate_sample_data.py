"""
Gera exports de exemplo no formato de um relatorio do Google Analytics 4
(Sessoes por canal), um arquivo por cliente por mes, em data/raw/.

Na vida real voce troca este script pelos CSVs exportados do GA4, ou pela
ingestao direta via API. O restante do pipeline continua igual.

Uso:
    python scripts/generate_sample_data.py
"""
from __future__ import annotations

import random
from pathlib import Path

import pandas as pd
import yaml

random.seed(42)

ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = ROOT / "data" / "raw"
CONFIG = ROOT / "config" / "clients.yaml"

MONTHS = ["2026-04", "2026-05"]

# Canais tipicos de um export do GA4 (default channel group).
CHANNELS = [
    "Organic Search",
    "Organic Shopping",
    "Organic Social",
    "Direct",
    "Paid Search",
    "Referral",
    "Email",
]


def _base_volume(client_id: str) -> int:
    """Volume base de sessoes, deterministico por cliente."""
    return 8000 + (abs(hash(client_id)) % 12000)


def build_rows(client_id: str, month: str) -> list[dict]:
    base = _base_volume(client_id)
    # crescimento/queda por cliente entre abril e maio, para ter variacao real
    growth = 1.0 if month == MONTHS[0] else random.uniform(0.82, 1.28)
    rows = []
    weights = {
        "Organic Search": 0.42,
        "Organic Shopping": 0.06,
        "Organic Social": 0.05,
        "Direct": 0.18,
        "Paid Search": 0.16,
        "Referral": 0.08,
        "Email": 0.05,
    }
    for channel in CHANNELS:
        sessions = int(base * weights[channel] * growth * random.uniform(0.9, 1.1))
        users = int(sessions * random.uniform(0.7, 0.9))
        conv_rate = random.uniform(0.012, 0.03)
        conversions = int(sessions * conv_rate)
        aov = random.uniform(180, 320)  # ticket medio
        revenue = round(conversions * aov, 2)
        rows.append(
            {
                "Default channel group": channel,
                "Sessions": sessions,
                "Total users": users,
                "Conversions": conversions,
                "Total revenue": revenue,
            }
        )
    return rows


def main() -> None:
    clients = yaml.safe_load(CONFIG.read_text(encoding="utf-8"))["clients"]
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    count = 0
    for client in clients:
        for month in MONTHS:
            df = pd.DataFrame(build_rows(client["id"], month))
            out = RAW_DIR / f"{client['id']}_{month}.csv"
            df.to_csv(out, index=False)
            count += 1
    print(f"Gerados {count} arquivos de exemplo em {RAW_DIR}")


if __name__ == "__main__":
    main()
