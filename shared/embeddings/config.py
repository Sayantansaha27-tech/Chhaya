"""Configuration for the shared embedding capability.

Reuses the same Google credentials the intelligence layer already relies on
(GEMINI_API_KEY / GOOGLE_API_KEY or Vertex project+location). The embedding model
and vector dimensionality are configurable so the Atlas vector index and the query
embeddings always agree.
"""

from __future__ import annotations

import os
from dataclasses import dataclass


# text-embedding-005 is fast (~0.5s warm) and 768-dim — suited to interactive use.
# gemini-embedding-001 is higher quality but much slower per call; override via env if desired.
DEFAULT_EMBEDDING_MODEL = "text-embedding-005"
DEFAULT_EMBEDDING_DIMENSIONS = 768

API_KEY_SOURCES = (
    "GEMINI_API_KEY",
    "GOOGLE_API_KEY",
    "GOOGLE_GENAI_API_KEY",
    "GOOGLE_AI_API_KEY",
)


@dataclass(frozen=True)
class EmbeddingConfig:
    model: str
    dimensions: int
    api_key: str | None
    vertexai_enabled: bool
    vertex_project: str | None
    vertex_location: str | None

    @property
    def configured(self) -> bool:
        if self.api_key:
            return True
        return bool(self.vertexai_enabled and self.vertex_project and self.vertex_location)

    @property
    def provider(self) -> str:
        if self.api_key:
            return "gemini_api_key"
        if self.vertexai_enabled and self.vertex_project and self.vertex_location:
            return "vertex_ai"
        return "deterministic_fallback"


def load_embedding_config() -> EmbeddingConfig:
    api_key = next((os.getenv(name) for name in API_KEY_SOURCES if os.getenv(name)), None)
    return EmbeddingConfig(
        model=os.getenv("EMBEDDING_MODEL", DEFAULT_EMBEDDING_MODEL).strip() or DEFAULT_EMBEDDING_MODEL,
        dimensions=_env_int("EMBEDDING_DIMENSIONS", DEFAULT_EMBEDDING_DIMENSIONS),
        api_key=api_key,
        vertexai_enabled=_env_bool("GOOGLE_GENAI_USE_VERTEXAI", default=False),
        vertex_project=os.getenv("GCP_PROJECT_ID") or os.getenv("GOOGLE_CLOUD_PROJECT"),
        vertex_location=(
            os.getenv("GCP_LOCATION")
            or os.getenv("GOOGLE_CLOUD_LOCATION")
            or os.getenv("GOOGLE_CLOUD_REGION")
        ),
    )


def _env_int(name: str, default: int) -> int:
    raw = os.getenv(name)
    if raw is None:
        return default
    try:
        value = int(raw.strip())
    except ValueError:
        return default
    return value if value > 0 else default


def _env_bool(name: str, *, default: bool) -> bool:
    raw = os.getenv(name)
    if raw is None:
        return default
    return raw.strip().lower() in {"1", "true", "yes", "on"}
