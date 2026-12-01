"""Configuration loading utilities for ATS & GCC Job Radar."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any


DEFAULT_CONFIG_PATH = Path(__file__).resolve().parent.parent / "config.json"
EXAMPLE_CONFIG_PATH = Path(__file__).resolve().parent.parent / "config.example.json"


def load_config(config_path: str | Path | None = None) -> dict[str, Any]:
    """Load scanner configuration from JSON, falling back to config.example.json."""
    if config_path is not None:
        path = Path(config_path)
    elif DEFAULT_CONFIG_PATH.exists():
        path = DEFAULT_CONFIG_PATH
    else:
        path = EXAMPLE_CONFIG_PATH

    with path.open("r", encoding="utf-8") as fh:
        return json.load(fh)
