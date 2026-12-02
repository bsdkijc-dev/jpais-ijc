"""Base adapter contract that never fabricates live upstream integrations."""

from __future__ import annotations

from pathlib import Path
from typing import Any


class BaseUpstreamAdapter:
    agent_name: str = "unknown"
    upstream_dirname: str = ""

    def __init__(self, jpais_root: Path | None = None) -> None:
        self.jpais_root = jpais_root or Path(__file__).resolve().parents[3]
        self.target_path = self.jpais_root / self.upstream_dirname if self.upstream_dirname else self.jpais_root

    @property
    def is_live_available(self) -> bool:
        return bool(self.upstream_dirname) and self.target_path.exists()

    @property
    def adapter_mode(self) -> str:
        return "live_local" if self.is_live_available else "synthetic_placeholder"

    def status(self) -> dict[str, Any]:
        return {
            "agent_name": self.agent_name,
            "upstream_dirname": self.upstream_dirname,
            "target_path": str(self.target_path),
            "is_live_available": self.is_live_available,
            "adapter_mode": self.adapter_mode,
        }
