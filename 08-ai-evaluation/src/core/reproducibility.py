"""Reproducibility metadata capture and validation."""

from __future__ import annotations

import os
import platform
import subprocess
import sys
from pathlib import Path
from typing import Any

from src.core.models import RunStatus, utc_now_iso


def get_git_commit(repo_root: Path) -> str:
    try:
        out = subprocess.check_output(
            ["git", "rev-parse", "--short", "HEAD"],
            cwd=str(repo_root),
            stderr=subprocess.DEVNULL,
            text=True,
        ).strip()
        return out or "NO_GIT_COMMIT"
    except Exception:
        return "NO_GIT_COMMIT"


def capture_hardware_profile() -> dict[str, Any]:
    return {
        "machine": platform.machine(),
        "processor": platform.processor() or "unknown",
        "cpu_count": os.cpu_count() or 1,
        "platform": platform.platform(),
        "gpu_required": False,
    }


def capture_software_environment() -> dict[str, Any]:
    return {
        "python_version": sys.version.split()[0],
        "os": platform.system(),
        "os_release": platform.release(),
    }


def check_run_reproducibility(run_record: dict[str, Any]) -> RunStatus:
    required = [
        "benchmark_id",
        "benchmark_version",
        "dataset_id",
        "dataset_version",
        "configuration_hash",
        "random_seed",
        "execution_timestamp",
    ]
    for key in required:
        val = run_record.get(key)
        if val is None or val == "":
            return RunStatus.NON_REPRODUCIBLE
    if len(str(run_record.get("configuration_hash", ""))) != 64:
        return RunStatus.NON_REPRODUCIBLE
    return RunStatus.COMPLETED


def build_run_metadata(
    evaluation_run_id: str,
    benchmark_id: str,
    benchmark_version: str,
    dataset_id: str,
    dataset_version: str,
    configuration_hash: str,
    random_seed: int,
    repo_root: Path,
    code_version: str = "0.1.0",
) -> dict[str, Any]:
    return {
        "evaluation_run_id": evaluation_run_id,
        "benchmark_id": benchmark_id,
        "benchmark_version": benchmark_version,
        "dataset_id": dataset_id,
        "dataset_version": dataset_version,
        "source_commit": get_git_commit(repo_root),
        "code_version": code_version,
        "configuration_hash": configuration_hash,
        "random_seed": random_seed,
        "hardware_profile": capture_hardware_profile(),
        "software_environment": capture_software_environment(),
        "execution_timestamp": utc_now_iso(),
    }
