"""Shared MongoDB configuration."""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path
from urllib.parse import urlsplit, urlunsplit


PLACEHOLDER_TOKENS = (
    "<username>",
    "<password>",
    "<cluster-url>",
    "your-username",
    "your-password",
)


@dataclass(frozen=True)
class MongoDBConfig:
    enabled: bool
    uri: str | None
    database: str
    app_name: str
    agent_blackbox_storage_mode: str
    procurementops_storage_mode: str
    loaded_env_files: tuple[str, ...] = ()

    @property
    def has_configured_uri(self) -> bool:
        if not self.uri:
            return False
        return not any(token in self.uri for token in PLACEHOLDER_TOKENS)

    @property
    def ready(self) -> bool:
        return self.enabled and self.has_configured_uri

    @property
    def masked_uri(self) -> str | None:
        return mask_mongodb_uri(self.uri)


def load_mongodb_config(*, load_env_files: bool = True) -> MongoDBConfig:
    loaded_files = _load_env_files() if load_env_files else ()
    return MongoDBConfig(
        enabled=_env_bool("MONGODB_ENABLED", default=False),
        uri=os.getenv("MONGODB_URI"),
        database=os.getenv("MONGODB_DATABASE") or os.getenv("MONGODB_DB_NAME", "agent_blackbox_dev"),
        app_name=os.getenv("MONGODB_APP_NAME", "chhaya_agent_blackbox"),
        agent_blackbox_storage_mode=os.getenv("AGENT_BLACKBOX_STORAGE_MODE", "local_json").strip() or "local_json",
        procurementops_storage_mode=os.getenv("PROCUREMENTOPS_STORAGE_MODE", "local_json").strip() or "local_json",
        loaded_env_files=loaded_files,
    )


def mask_mongodb_uri(uri: str | None) -> str | None:
    if not uri:
        return None
    try:
        parsed = urlsplit(uri)
        if "@" not in parsed.netloc:
            return uri
        host = parsed.netloc.rsplit("@", 1)[1]
        return urlunsplit((parsed.scheme, f"***:***@{host}", parsed.path, parsed.query, parsed.fragment))
    except Exception:  # noqa: BLE001 - never fail config/status because URI masking failed.
        return "<masked>"


def _load_env_files() -> tuple[str, ...]:
    root = Path(__file__).resolve().parents[2]
    candidates = (
        root / ".env",
        root / "backend" / ".env",
        root / "business_systems" / "procurementops" / ".env",
    )
    loaded: list[str] = []
    for candidate in candidates:
        if candidate.exists():
            for key, value in _read_env_file(candidate).items():
                if key.isidentifier():
                    os.environ.setdefault(key, value)
            loaded.append(str(candidate))
    return tuple(loaded)


def _read_env_file(path: Path) -> dict[str, str]:
    values: dict[str, str] = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith("#") or "=" not in stripped:
            continue
        key, value = stripped.split("=", 1)
        key = key.strip()
        if key.startswith("export "):
            key = key[len("export ") :].strip()
        values[key] = _strip_quotes(value.strip())
    return values


def _strip_quotes(value: str) -> str:
    if len(value) >= 2 and value[0] == value[-1] and value[0] in {"'", '"'}:
        return value[1:-1]
    return value


def _env_bool(name: str, *, default: bool) -> bool:
    raw = os.getenv(name)
    if raw is None:
        return default
    return raw.strip().lower() in {"1", "true", "yes", "on"}
