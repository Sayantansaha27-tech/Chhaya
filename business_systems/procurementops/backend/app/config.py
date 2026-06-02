"""ProcurementOps local configuration."""

from __future__ import annotations

import os
from pathlib import Path


PROCUREMENTOPS_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_STORAGE_DIR = PROCUREMENTOPS_ROOT / "storage" / "state"


def procurementops_storage_mode() -> str:
    return os.getenv("PROCUREMENTOPS_STORAGE_MODE", "local_json").strip() or "local_json"


def procurementops_storage_dir() -> Path:
    return Path(os.getenv("PROCUREMENTOPS_STORAGE_DIR", str(DEFAULT_STORAGE_DIR))).expanduser()


def procurementops_allow_state_reset() -> bool:
    return os.getenv("PROCUREMENTOPS_ALLOW_STATE_RESET", "false").lower() in {"1", "true", "yes"}
