"""Carrega a configuracao do pipeline (clientes e canais organicos)."""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
CONFIG_PATH = ROOT / "config" / "clients.yaml"

RAW_DIR = ROOT / "data" / "raw"
WAREHOUSE_DIR = ROOT / "data" / "warehouse"
OUTPUT_DIR = ROOT / "data" / "output"
DUCKDB_PATH = WAREHOUSE_DIR / "seo.duckdb"


@dataclass(frozen=True)
class Client:
    id: str
    name: str
    platform: str


@dataclass(frozen=True)
class Settings:
    organic_channels: list[str]
    clients: list[Client]

    @property
    def client_names(self) -> dict[str, str]:
        return {c.id: c.name for c in self.clients}

    @property
    def client_platforms(self) -> dict[str, str]:
        return {c.id: c.platform for c in self.clients}


def load_settings(path: Path = CONFIG_PATH) -> Settings:
    data = yaml.safe_load(path.read_text(encoding="utf-8"))
    clients = [Client(**c) for c in data["clients"]]
    return Settings(organic_channels=data["organic_channels"], clients=clients)
