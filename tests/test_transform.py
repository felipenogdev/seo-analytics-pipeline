"""Testes da camada de transformacao (o coracao da regra de negocio)."""
from __future__ import annotations

import pandas as pd

from src.transform import build_client_month, build_fact_channel, standardize_channel

ORGANIC = ["Organic Search", "Organic Shopping", "Organic Social"]


def test_standardize_channel_normaliza_variacoes():
    assert standardize_channel("  organic search ") == "Organic Search"
    assert standardize_channel("ORGANICO") == "Organic Search"
    assert standardize_channel("Direct") == "Direct"


def _raw():
    return pd.DataFrame(
        {
            "client_id": ["c1"] * 4,
            "month": ["2026-05"] * 4,
            "channel": ["Organic Search", "Organic Shopping", "Organic Social", "Direct"],
            "sessions": [100, 20, 30, 50],
            "users": [80, 15, 25, 40],
            "conversions": [5, 1, 2, 3],
            "revenue": [1000.0, 200.0, 300.0, 500.0],
            "source_file": ["c1_2026-05.csv"] * 4,
        }
    )


def test_flag_organico_correto():
    fc = build_fact_channel(_raw(), ORGANIC)
    organicos = set(fc[fc["is_organic"]]["channel"])
    assert organicos == set(ORGANIC)
    assert not fc[fc["channel"] == "Direct"]["is_organic"].iloc[0]


def test_organico_soma_os_tres_canais():
    fc = build_fact_channel(_raw(), ORGANIC)
    cm = build_client_month(fc)
    row = cm.iloc[0]
    # 100 + 20 + 30 = 150 sessoes organicas
    assert row["organic_sessions"] == 150
    # total 150 + 50 = 200 -> share 0.75
    assert row["total_sessions"] == 200
    assert round(row["organic_share"], 2) == 0.75


def test_agrega_linhas_duplicadas_do_mesmo_canal():
    raw = _raw()
    dobrado = pd.concat([raw, raw.iloc[[0]]], ignore_index=True)  # 2a linha Organic Search
    fc = build_fact_channel(dobrado, ORGANIC)
    # continua havendo 1 linha por cliente/mes/canal
    assert len(fc[fc["channel"] == "Organic Search"]) == 1
    # e as sessoes foram somadas: 100 + 100 = 200
    assert fc[fc["channel"] == "Organic Search"]["sessions"].iloc[0] == 200
