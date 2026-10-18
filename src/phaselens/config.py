"""Small, explicit configuration loader for the foundational CLI."""

from __future__ import annotations

import json
import tomllib
from pathlib import Path
from typing import Any


def load_config(path: str | Path) -> dict[str, Any]:
    """Load a JSON/JSON-compatible YAML or TOML object without implicit defaults.

    The checked-in ``.yaml`` manifests use the JSON subset of YAML 1.2. Full
    YAML syntax is intentionally not accepted without an explicit dependency.
    """
    file_path = Path(path)
    with file_path.open("rb") as stream:
        if file_path.suffix.lower() == ".toml":
            value = tomllib.load(stream)
        elif file_path.suffix.lower() in {".json", ".yaml", ".yml"}:
            value = json.load(stream)
        else:
            raise ValueError(f"Unsupported configuration extension: {file_path.suffix}")
    if not isinstance(value, dict):
        raise ValueError("Configuration root must be an object")
    return value
