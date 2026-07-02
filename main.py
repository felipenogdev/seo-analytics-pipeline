"""
Ponto de entrada do pipeline.

Uso:
    python main.py            # roda o pipeline
    python main.py --strict   # falha se houver problema de qualidade
"""
from __future__ import annotations

import argparse

from tabulate import tabulate

from src.pipeline import run


def main() -> None:
    parser = argparse.ArgumentParser(description="Pipeline de analytics de SEO organico")
    parser.add_argument("--strict", action="store_true", help="falha em erro de qualidade")
    args = parser.parse_args()

    mom, summary = run(strict=args.strict)

    print("\n=== RESUMO DA CARTEIRA ===")
    print(tabulate(summary, headers="keys", tablefmt="github", showindex=False))
    print("\n=== VARIACAO DO ORGANICO POR CLIENTE ===")
    print(tabulate(mom, headers="keys", tablefmt="github", showindex=False))
    print("\nRelatorio completo em: data/output/relatorio_organico_consolidado.xlsx")


if __name__ == "__main__":
    main()
