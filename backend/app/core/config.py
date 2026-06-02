"""Environment configuration for Agent BlackBox data setup scripts."""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

PLACEHOLDER_TOKENS = (
    "<username>",
    "<password>",
    "<cluster-url>",
    "your-username",
    "your-password",
)


@dataclass(frozen=True)
class Settings:
    mongodb_uri: str | None
    mongodb_db_name: str
    environment: str

    @property
    def has_configured_mongodb_uri(self) -> bool:
        if not self.mongodb_uri:
            return False
        return not any(token in self.mongodb_uri for token in PLACEHOLDER_TOKENS)


def load_settings(env_file: str | Path | None = None) -> Settings:
    """Load settings from environment variables and optional .env files."""

    env_files: list[Path]
    if env_file is not None:
        env_files = [Path(env_file)]
    else:
        cwd = Path.cwd()
        env_files = [
            cwd / ".env",
            cwd / "backend" / ".env",
        ]

    for candidate in env_files:
        if candidate.exists():
            for key, value in _read_env_file(candidate).items():
                if key.isidentifier():
                    os.environ.setdefault(key, value)

    return Settings(
        mongodb_uri=os.getenv("MONGODB_URI"),
        mongodb_db_name=os.getenv("MONGODB_DB_NAME", "agent_blackbox_dev"),
        environment=os.getenv("ENVIRONMENT", "development"),
    )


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
