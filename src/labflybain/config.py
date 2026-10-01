from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from .common import repo_root


DEFAULT_CONFIG = repo_root() / "experiments" / "LAB-001-market-loom" / "frozen_config.json"
DEFAULT_CONFIG_V2 = repo_root() / "experiments" / "LAB-001-market-loom" / "frozen_config_v2.json"
DEFAULT_CONFIG_V3 = repo_root() / "experiments" / "LAB-001-market-loom" / "frozen_config_v3.json"
DEFAULT_IMPLEMENTATION_CONFIG_V3 = (
    repo_root()
    / "experiments"
    / "LAB-001-market-loom"
    / "implementation_config_v3.json"
)
DEFAULT_FEATURE_SCHEMA = repo_root() / "experiments" / "LAB-001-market-loom" / "feature_schema.json"


def load_json(path: Path) -> dict[str, Any]:
    with path.open("r", encoding="utf-8") as handle:
        return json.load(handle)


def load_frozen_config(path: Path = DEFAULT_CONFIG) -> dict[str, Any]:
    return load_json(path)


def load_frozen_config_v2(path: Path = DEFAULT_CONFIG_V2) -> dict[str, Any]:
    return load_json(path)


def load_frozen_config_v3(path: Path = DEFAULT_CONFIG_V3) -> dict[str, Any]:
    return load_json(path)


def load_implementation_config_v3(
    path: Path = DEFAULT_IMPLEMENTATION_CONFIG_V3,
) -> dict[str, Any]:
    return load_json(path)


def load_feature_schema(path: Path = DEFAULT_FEATURE_SCHEMA) -> dict[str, Any]:
    return load_json(path)
