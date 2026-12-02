"""ConfigurationManager for JPAIS-IJC Micro-Agent 011."""

from pathlib import Path
from typing import Any, Dict
import yaml


class ConfigurationManager:
    """Loads and validates factory configuration profiles and governance constants."""

    def __init__(self, base_dir: Path, config_rel_path: str = "config/factory_config.yaml") -> None:
        self.base_dir = Path(base_dir).resolve()
        self.config_path = self.base_dir / config_rel_path
        with self.config_path.open("r", encoding="utf-8") as fh:
            self._config: Dict[str, Any] = yaml.safe_load(fh)

    @property
    def raw(self) -> Dict[str, Any]:
        return dict(self._config)

    def get_profile_count(self, profile: str) -> int:
        profiles = self._config.get("profiles", {})
        if profile not in profiles:
            raise ValueError(f"Unknown profile '{profile}'. Valid: {list(profiles.keys())}")
        return int(profiles[profile])

    @property
    def chunk_size(self) -> int:
        return int(self._config.get("chunk_size", 500))

    @property
    def min_disk_multiplier(self) -> int:
        return int(self._config.get("min_disk_headroom_multiplier", 5))

    @property
    def sqlite_path(self) -> Path:
        return self.base_dir / self._config["database"]["sqlite_path"]

    @property
    def schema_sql_path(self) -> Path:
        return self.base_dir / self._config["database"]["schema_sql"]
