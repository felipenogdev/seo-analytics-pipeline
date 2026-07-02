"""
Camada de consumo: monta o relatorio final que hoje voce faz na mao.

Para cada cliente compara os dois meses mais recentes e calcula a variacao
do organico (sessoes e receita). Exporta um Excel com uma aba consolidada e
um resumo da carteira.
"""
from __future__ import annotations

import logging

import pandas as pd

from src.config import OUTPUT_DIR

logger = logging.getLogger(__name__)


def month_over_month(client_month: pd.DataFrame, client_names: dict[str, str]) -> pd.DataFrame:
    rows = []
    for client_id, g in client_month.groupby("client_id"):
        g = g.sort_values("month")
        if len(g) < 2:
            continue
        prev, curr = g.iloc[-2], g.iloc[-1]

        def pct(a, b):
            return round((b - a) / a * 100, 1) if a else None

        rows.append(
            {
                "cliente": client_names.get(client_id, client_id),
                "mes_anterior": prev["month"],
                "mes_atual": curr["month"],
                "org_sessoes_ant": int(prev["organic_sessions"]),
                "org_sessoes_atual": int(curr["organic_sessions"]),
                "var_sessoes_%": pct(prev["organic_sessions"], curr["organic_sessions"]),
                "org_receita_ant": round(prev["organic_revenue"], 2),
                "org_receita_atual": round(curr["organic_revenue"], 2),
                "var_receita_%": pct(prev["organic_revenue"], curr["organic_revenue"]),
                "share_organico_atual_%": round(curr["organic_share"] * 100, 1),
            }
        )
    return pd.DataFrame(rows).sort_values("var_sessoes_%", ascending=False).reset_index(drop=True)


def portfolio_summary(mom: pd.DataFrame) -> pd.DataFrame:
    if mom.empty:
        return pd.DataFrame()
    return pd.DataFrame(
        [
            {"metrica": "Clientes analisados", "valor": len(mom)},
            {"metrica": "Sessoes organicas (mes atual)", "valor": int(mom["org_sessoes_atual"].sum())},
            {"metrica": "Variacao media de sessoes (%)", "valor": round(mom["var_sessoes_%"].mean(), 1)},
            {"metrica": "Clientes em crescimento", "valor": int((mom["var_sessoes_%"] > 0).sum())},
            {"metrica": "Clientes em queda", "valor": int((mom["var_sessoes_%"] < 0).sum())},
            {"metrica": "Receita organica (mes atual)", "valor": round(mom["org_receita_atual"].sum(), 2)},
        ]
    )


def export(mom: pd.DataFrame, summary: pd.DataFrame) -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    xlsx = OUTPUT_DIR / "relatorio_organico_consolidado.xlsx"
    with pd.ExcelWriter(xlsx, engine="openpyxl") as writer:
        summary.to_excel(writer, sheet_name="Resumo", index=False)
        mom.to_excel(writer, sheet_name="Por Cliente", index=False)
    mom.to_csv(OUTPUT_DIR / "relatorio_organico_consolidado.csv", index=False)
    logger.info("RELATORIO: exportado para %s", xlsx)
