"""Orquestra o pipeline completo: RAW -> transform -> qualidade -> carga -> relatorio."""
from __future__ import annotations

import logging

from src import ingest, load, quality, report, transform
from src.config import load_settings

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)-7s | %(message)s",
    datefmt="%H:%M:%S",
)
logger = logging.getLogger("pipeline")


def run(strict: bool = False) -> None:
    settings = load_settings()
    logger.info("Iniciando pipeline | %d clientes configurados", len(settings.clients))

    raw = ingest.read_raw()
    fact_channel = transform.build_fact_channel(raw, settings.organic_channels)
    client_month = transform.build_client_month(fact_channel)

    issues = quality.run_checks(fact_channel, client_month)
    if issues and strict:
        raise quality.DataQualityError(f"{len(issues)} problema(s) de qualidade: {issues}")

    load.load(fact_channel, client_month)

    mom = report.month_over_month(client_month, settings.client_names)
    summary = report.portfolio_summary(mom)
    report.export(mom, summary)

    logger.info("Pipeline concluido com sucesso")
    return mom, summary


if __name__ == "__main__":
    run()
