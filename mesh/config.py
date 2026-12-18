"""Central configuration for M.E.S.H. Core."""

from __future__ import annotations

from dataclasses import dataclass
import json
import os
from pathlib import Path


@dataclass(frozen=True)
class AppConfig:
    """Application configuration with safe local defaults."""

    host: str = "127.0.0.1"
    port: int = 8080
    title: str = "M.E.S.H. Core"
    reload: bool = False
    show: bool = True
    log_level: str = "INFO"


def load_config(path: str | Path | None = None) -> AppConfig:
    """Load configuration from optional JSON file and environment overrides."""
    data: dict[str, object] = {}
    if path is not None:
        config_path = Path(path)
        if config_path.is_file():
            loaded = json.loads(config_path.read_text(encoding="utf-8"))
            if isinstance(loaded, dict):
                data.update(loaded)

    host = str(os.getenv("MESH_HOST", data.get("host", "127.0.0.1")))
    port_raw = os.getenv("MESH_PORT", data.get("port", 8080))
    port = int(port_raw) if port_raw is not None else 8080
    title = str(data.get("title", "M.E.S.H. Core"))
    reload_flag = bool(data.get("reload", False))
    show_flag = bool(data.get("show", True))
    log_level = str(os.getenv("MESH_LOG_LEVEL", data.get("log_level", "INFO"))).upper()

    return AppConfig(
        host=host,
        port=port,
        title=title,
        reload=reload_flag,
        show=show_flag,
        log_level=log_level,
    )
