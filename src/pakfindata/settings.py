"""Environment-based configuration via Settings dataclass.

All settings can be overridden with environment variables.
In demo mode (DEMO_MODE=1), defaults point to /app/data/.
"""

import os
from dataclasses import dataclass, field
from pathlib import Path

_DEMO = os.environ.get("DEMO_MODE", "0") == "1"
_DEFAULT_ROOT = "/app/data" if _DEMO else "/mnt/e/psxdata"


@dataclass
class Settings:
    """Application settings, loaded from environment variables with defaults."""

    db_path: str = field(default_factory=lambda: os.environ.get(
        "PSX_DB_PATH", f"{_DEFAULT_ROOT}/psx.sqlite"))

    data_root: str = field(default_factory=lambda: os.environ.get(
        "PSX_DATA_ROOT", _DEFAULT_ROOT))
    backup_dir: str = ""
    csv_dir: str = ""
    logs_dir: str = ""

    llm_provider: str = field(default_factory=lambda: os.environ.get(
        "PSX_LLM_PROVIDER", "none" if _DEMO else "openai"))
    openai_api_key: str = field(default_factory=lambda: os.environ.get(
        "OPENAI_API_KEY", ""))
    anthropic_api_key: str = field(default_factory=lambda: os.environ.get(
        "ANTHROPIC_API_KEY", ""))

    sync_max_concurrent: int = 25
    sync_rate_limit: float = 0.05

    api_host: str = "0.0.0.0"
    api_port: int = 8000

    def __post_init__(self):
        self.backup_dir = os.path.join(self.data_root, "backups")
        self.csv_dir = os.path.join(self.data_root, "csv")
        self.logs_dir = os.path.join(self.data_root, "logs")
        for d in [self.backup_dir, self.csv_dir, self.logs_dir]:
            os.makedirs(d, exist_ok=True)


_settings: Settings | None = None


def get_settings() -> Settings:
    """Get or create the global Settings instance."""
    global _settings
    if _settings is None:
        _settings = Settings()
    return _settings
