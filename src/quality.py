"""
Checagens de qualidade de dados. Rodam antes da carga; a ideia e falhar cedo
(ou pelo menos avisar) quando o dado chega estranho, em vez de gerar um
relatorio errado silenciosamente.
"""
from __future__ import annotations

import logging

import pandas as pd

logger = logging.getLogger(__name__)


class DataQualityError(Exception):
    """Erro bloqueante de qualidade de dados."""


def run_checks(fact_channel: pd.DataFrame, client_month: pd.DataFrame) -> list[str]:
    issues: list[str] = []

    # 1. nao pode ter cliente/mes/canal duplicado
    dup = fact_channel.duplicated(subset=["client_id", "month", "channel"])
    if dup.any():
        issues.append(f"{int(dup.sum())} linha(s) duplicada(s) em fact_channel")

    # 2. metricas nao podem ser negativas
    for col in ["sessions", "users", "conversions", "revenue"]:
        neg = fact_channel[col] < 0
        if neg.any():
            issues.append(f"{int(neg.sum())} valor(es) negativo(s) em '{col}'")

    # 3. nao pode haver cliente/mes sem nenhum canal organico
    has_organic = (
        fact_channel[fact_channel["is_organic"]]
        .groupby(["client_id", "month"])
        .size()
    )
    all_keys = client_month.set_index(["client_id", "month"]).index
    sem_organico = [k for k in all_keys if k not in has_organic.index]
    if sem_organico:
        issues.append(f"{len(sem_organico)} cliente/mes sem canal organico: {sem_organico}")

    # 4. participacao do organico tem de ficar entre 0 e 1
    fora = client_month[(client_month["organic_share"] < 0) | (client_month["organic_share"] > 1)]
    if not fora.empty:
        issues.append(f"{len(fora)} registro(s) com organic_share fora de [0,1]")

    for msg in issues:
        logger.warning("QUALIDADE: %s", msg)
    if not issues:
        logger.info("QUALIDADE: todas as checagens passaram")
    return issues
