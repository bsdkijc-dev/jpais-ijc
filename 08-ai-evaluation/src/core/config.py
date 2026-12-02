"""Configuration loader for YAML evaluation, metric, benchmark, and privacy configs."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import yaml

from src.core.hashing import sha256_json

PACKAGE_ROOT = Path(__file__).resolve().parents[2]
CONFIG_DIR = PACKAGE_ROOT / "config"


def load_yaml(path: Path) -> dict[str, Any]:
    with open(path, "r", encoding="utf-8") as f:
        data = yaml.safe_load(f) or {}
    return data


def load_all_configs(config_dir: Path | None = None) -> dict[str, Any]:
    cdir = config_dir or CONFIG_DIR
    return {
        "evaluation": load_yaml(cdir / "evaluation.yaml"),
        "metrics": load_yaml(cdir / "metrics.yaml"),
        "benchmark": load_yaml(cdir / "benchmark.yaml"),
        "privacy": load_yaml(c_dir_file := cdir / "privacy.yaml") if (cdir / "privacy.yaml").exists() else {},
    }


def compute_config_hash(configs: dict[str, Any]) -> str:
    return sha256_json(configs)
