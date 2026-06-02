"""Gemini configuration for the intelligence layer."""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path


DEFAULT_GEMINI_MODEL = "gemini-3.1-pro-preview"
API_KEY_SOURCES = (
    "GEMINI_API_KEY",
    "GOOGLE_API_KEY",
    "GOOGLE_GENAI_API_KEY",
    "GOOGLE_AI_API_KEY",
)
NONSTANDARD_API_KEY_SOURCES = (
    "API KEY",
    "API_KEY",
    "GEMINI KEY",
)


@dataclass(frozen=True)
class GeminiConfig:
    provider: str
    configured: bool
    model: str
    api_key_source: str | None
    api_key: str | None
    vertexai_enabled: bool
    vertex_project: str | None
    vertex_location: str | None
    loaded_env_files: tuple[str, ...] = ()

    @property
    def auth_mode(self) -> str:
        if self.api_key:
            return "api_key"
        if self.vertexai_enabled and self.vertex_project and self.vertex_location:
            return "vertex_ai"
        return "unconfigured"

    @property
    def api_key_masked(self) -> str | None:
        return "****" if self.api_key else None

    def status(self) -> dict[str, object]:
        return {
            "provider": self.provider,
            "configured": self.configured,
            "model": self.model,
            "auth_mode": self.auth_mode,
            "api_key_source": self.api_key_source,
            "api_key_masked": self.api_key_masked,
            "vertex_project_configured": bool(self.vertex_project),
            "vertex_location": self.vertex_location if self.vertexai_enabled else None,
        }


class GeminiConfigurationError(RuntimeError):
    """Raised when Gemini cannot be configured for a live call."""


def load_gemini_config(*, load_env_files: bool = True) -> GeminiConfig:
    loaded_files, raw_env_values = _load_env_files() if load_env_files else ((), {})
    api_key_source, api_key = _detect_api_key(raw_env_values)
    vertexai_enabled = _env_bool("GOOGLE_GENAI_USE_VERTEXAI", default=False)
    vertex_project = os.getenv("GCP_PROJECT_ID") or os.getenv("GOOGLE_CLOUD_PROJECT")
    vertex_location = (
        os.getenv("GCP_LOCATION")
        or os.getenv("GOOGLE_CLOUD_LOCATION")
        or os.getenv("GOOGLE_CLOUD_REGION")
    )
    configured = bool(api_key) or bool(vertexai_enabled and vertex_project and vertex_location)
    return GeminiConfig(
        provider="gemini",
        configured=configured,
        model=os.getenv("GEMINI_MODEL", DEFAULT_GEMINI_MODEL).strip() or DEFAULT_GEMINI_MODEL,
        api_key_source=api_key_source,
        api_key=api_key,
        vertexai_enabled=vertexai_enabled,
        vertex_project=vertex_project,
        vertex_location=vertex_location,
        loaded_env_files=loaded_files,
    )


def require_gemini_configured(config: GeminiConfig | None = None) -> GeminiConfig:
    config = config or load_gemini_config()
    if not config.configured:
        raise GeminiConfigurationError(
            "Gemini is not configured. Set GEMINI_API_KEY or GOOGLE_API_KEY, "
            "or configure GOOGLE_GENAI_USE_VERTEXAI with project and location."
        )
    return config


def sanitize_gemini_error(message: str, config: GeminiConfig | None = None) -> str:
    config = config or load_gemini_config()
    sanitized = message
    if config.api_key:
        sanitized = sanitized.replace(config.api_key, "****")
    return sanitized


def _detect_api_key(raw_env_values: dict[str, str] | None = None) -> tuple[str | None, str | None]:
    for source in API_KEY_SOURCES:
        value = os.getenv(source)
        if value:
            return source, value
    raw_env_values = raw_env_values or {}
    for source in NONSTANDARD_API_KEY_SOURCES:
        value = raw_env_values.get(source)
        if value:
            return source, value
    return None, None


def _load_env_files() -> tuple[tuple[str, ...], dict[str, str]]:
    root = Path(__file__).resolve().parents[3]
    candidates = (
        root / ".env",
        root / "backend" / ".env",
    )
    loaded: list[str] = []
    raw_values: dict[str, str] = {}
    for candidate in candidates:
        if candidate.exists():
            values = _read_env_file(candidate)
            for key, value in values.items():
                raw_values.setdefault(key, value)
                if key.isidentifier():
                    os.environ.setdefault(key, value)
            loaded.append(str(candidate))
    return tuple(loaded), raw_values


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
