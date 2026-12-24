"""Settings live outside the code, so one build runs everywhere."""

from __future__ import annotations

import os
from dataclasses import dataclass, replace
from pathlib import Path

import yaml


@dataclass(frozen=True)
class Settings:
    """Everything that may differ between a laptop and production."""

    cutoff_day: int = 99
    min_rows: int = 1
    database_url: str = "sqlite:///monday.db"
    output_dir: str = "out"


def load_settings(path: str | Path = "config.yaml") -> Settings:
    """Read YAML, then let environment variables win.

    Secrets never go in the YAML file. They arrive as environment variables.
    """
    file = Path(path)
    values = yaml.safe_load(file.read_text()) if file.exists() else {}
    settings = Settings(**(values or {}))
    if url := os.environ.get("DATABASE_URL"):
        settings = replace(settings, database_url=url)
    return settings
