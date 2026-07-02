"""
Camada STAGING/CURATED: padroniza canais, marca o que e organico e agrega
os dados por cliente-mes.

Saidas:
  - fact_channel: uma linha por cliente/mes/canal (nivel de detalhe)
  - fact_client_month: uma linha por cliente/mes com o Organico consolidado
"""
from __future__ import annotations

import pandas as pd

# variacoes comuns de nome de canal -> nome canonico
CHANNEL_ALIASES = {
    "organic search": "Organic Search",
    "organic shopping": "Organic Shopping",
    "organic social": "Organic Social",
    "organico": "Organic Search",
    "direct": "Direct",
    "paid search": "Paid Search",
    "referral": "Referral",
    "email": "Email",
}


def standardize_channel(value: str) -> str:
    """Normaliza o nome do canal (tira espacos, corrige capitalizacao)."""
    key = str(value).strip().lower()
    return CHANNEL_ALIASES.get(key, str(value).strip().title())


def build_fact_channel(raw: pd.DataFrame, organic_channels: list[str]) -> pd.DataFrame:
    df = raw.copy()
    df["channel"] = df["channel"].map(standardize_channel)

    numeric = ["sessions", "users", "conversions", "revenue"]
    for col in numeric:
        df[col] = pd.to_numeric(df[col], errors="coerce").fillna(0)

    # agrega caso o export venha com mais de uma linha por canal (ex.: diario)
    fact = (
        df.groupby(["client_id", "month", "channel"], as_index=False)[numeric]
        .sum()
    )
    fact["is_organic"] = fact["channel"].isin(organic_channels)
    return fact.sort_values(["client_id", "month", "channel"]).reset_index(drop=True)


def build_client_month(fact_channel: pd.DataFrame) -> pd.DataFrame:
    """Consolida por cliente/mes: total, organico e participacao do organico."""
    grp = fact_channel.groupby(["client_id", "month"])

    total = grp[["sessions", "revenue"]].sum().rename(
        columns={"sessions": "total_sessions", "revenue": "total_revenue"}
    )
    organic = (
        fact_channel[fact_channel["is_organic"]]
        .groupby(["client_id", "month"])[["sessions", "revenue"]]
        .sum()
        .rename(columns={"sessions": "organic_sessions", "revenue": "organic_revenue"})
    )

    out = total.join(organic, how="left").fillna(0).reset_index()
    out["organic_share"] = (
        out["organic_sessions"] / out["total_sessions"].replace(0, pd.NA)
    ).fillna(0).round(4)
    return out.sort_values(["client_id", "month"]).reset_index(drop=True)
