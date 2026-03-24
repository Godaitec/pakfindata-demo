"""
pakfindata configuration — all paths and settings in one place.

In demo mode (Docker), paths point to /app/data/
In production, paths point to /mnt/e/psxdata/

Set via environment variables or defaults.
"""

import os
import logging
from dataclasses import dataclass, fields
from logging.handlers import RotatingFileHandler
from pathlib import Path

# ===== MODE =====
DEMO_MODE = os.environ.get("DEMO_MODE", "0") == "1"

# ===== DATA PATHS =====
DATA_ROOT = Path(os.environ.get("PSX_DATA_ROOT", "/app/data" if DEMO_MODE else "/mnt/e/psxdata"))

SQLITE_PSX_PATH = Path(os.environ.get("PSX_DB_PATH", str(DATA_ROOT / "psx.sqlite")))
SQLITE_TICK_PATH = Path(os.environ.get("TICK_DB_PATH", str(DATA_ROOT / "tick_bars.db")))
DUCKDB_PATH = Path(os.environ.get("DUCKDB_PATH", str(DATA_ROOT / "pakfindata.duckdb")))

JSONL_CLOUD_DIR = Path(os.environ.get("JSONL_CLOUD_DIR", str(DATA_ROOT / "tick_logs_cloud")))
JSONL_LOCAL_DIR = Path(os.environ.get("JSONL_LOCAL_DIR", str(DATA_ROOT / "tick_logs")))
INTRADAY_DIR = Path(os.environ.get("INTRADAY_DIR", str(DATA_ROOT / "intraday")))
DOWNLOADS_DIR = Path(os.environ.get("DOWNLOADS_DIR", str(DATA_ROOT / "downloads")))
SBP_DIR = Path(os.environ.get("SBP_DIR", str(DATA_ROOT / "sbp_easydata")))

# ===== LLM CONFIG =====
LLM_PROVIDER = os.environ.get("LLM_PROVIDER", "none")
LLM_API_KEY = os.environ.get("LLM_API_KEY", "")
LLM_MODEL = os.environ.get("LLM_MODEL", "gpt-4o-mini")

# ===== DEMO SETTINGS =====
DEMO_SYMBOLS = 50
DEMO_DAYS = 30
DEMO_TICK_DAYS = 3

# ===== BACKWARD COMPAT (used by existing codebase modules) =====
DEFAULT_DB_PATH = SQLITE_PSX_PATH
DEFAULT_LOGS_DIR = DATA_ROOT / "logs"
DEFAULT_LOG_FILE = DEFAULT_LOGS_DIR / "pfsync.log"

LOG_MAX_BYTES = 5 * 1024 * 1024
LOG_BACKUP_COUNT = 3


@dataclass
class SyncConfig:
    """Configuration options for sync operations."""
    max_retries: int = 3
    delay_min: float = 0.3
    delay_max: float = 0.7
    timeout: int = 30
    incremental: bool = False

    @classmethod
    def from_dict(cls, d: dict) -> "SyncConfig":
        valid_keys = {f.name for f in fields(cls)}
        filtered = {k: v for k, v in d.items() if k in valid_keys}
        return cls(**filtered)


DEFAULT_SYNC_CONFIG = SyncConfig()


def get_db_path(db_path=None) -> Path:
    if db_path is None:
        return DEFAULT_DB_PATH
    return Path(db_path)


def ensure_dirs(db_path=None) -> None:
    DATA_ROOT.mkdir(parents=True, exist_ok=True)
    DEFAULT_LOGS_DIR.mkdir(parents=True, exist_ok=True)
    path = get_db_path(db_path)
    path.parent.mkdir(parents=True, exist_ok=True)


def setup_logging(log_file=None, level: int = logging.INFO, console: bool = False) -> logging.Logger:
    if log_file is None:
        log_file = DEFAULT_LOG_FILE
    log_file = Path(log_file)
    log_file.parent.mkdir(parents=True, exist_ok=True)

    logger = logging.getLogger("pakfindata")
    logger.setLevel(level)
    logger.handlers.clear()

    file_handler = RotatingFileHandler(log_file, maxBytes=LOG_MAX_BYTES, backupCount=LOG_BACKUP_COUNT)
    file_handler.setLevel(level)
    file_handler.setFormatter(logging.Formatter("%(asctime)s - %(name)s - %(levelname)s - %(message)s"))
    logger.addHandler(file_handler)

    if console:
        console_handler = logging.StreamHandler()
        console_handler.setLevel(level)
        console_handler.setFormatter(logging.Formatter("%(levelname)s: %(message)s"))
        logger.addHandler(console_handler)

    return logger


def get_logger() -> logging.Logger:
    return logging.getLogger("pakfindata")
