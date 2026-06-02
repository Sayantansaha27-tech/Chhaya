"""Produce embedding vectors for semantic agent memory.

Uses Gemini embeddings (via google-genai, API key or Vertex AI) when configured.
Falls back to a deterministic local vector when not configured, so unit tests and
offline runs never depend on the network. The fallback is stable for identical text,
which keeps tests reproducible.
"""

from __future__ import annotations

import hashlib
import math
from typing import Sequence

from shared.embeddings.config import EmbeddingConfig, load_embedding_config


class EmbeddingError(RuntimeError):
    """Raised when a live embedding request fails."""


def embedding_available(config: EmbeddingConfig | None = None) -> bool:
    config = config or load_embedding_config()
    return config.configured


def embedding_provider(config: EmbeddingConfig | None = None) -> str:
    config = config or load_embedding_config()
    return config.provider


def embed_text(
    text: str,
    *,
    config: EmbeddingConfig | None = None,
    allow_fallback: bool = True,
    embedder=None,
) -> list[float]:
    """Return an embedding vector for ``text``.

    - When Gemini is configured, calls the live embedding model.
    - When not configured and ``allow_fallback`` is True, returns a deterministic vector.
    - ``embedder`` is an injection point for tests: a callable ``(text, config) -> Sequence[float]``.
    """

    config = config or load_embedding_config()
    cleaned = (text or "").strip()

    if embedder is not None:
        return _normalize(list(embedder(cleaned, config)), config.dimensions)

    if not config.configured:
        if allow_fallback:
            return _deterministic_embedding(cleaned, config.dimensions)
        raise EmbeddingError("Embedding provider is not configured.")

    try:
        values = _live_embedding(cleaned, config)
    except Exception as exc:  # noqa: BLE001 - never leak provider internals to callers.
        if allow_fallback:
            return _deterministic_embedding(cleaned, config.dimensions)
        raise EmbeddingError(f"Embedding call failed: {type(exc).__name__}") from exc
    return _normalize(values, config.dimensions)


_CLIENT_CACHE: dict[tuple, object] = {}


def _genai_client(config: EmbeddingConfig):
    """Return a cached google-genai client; constructing one per call is expensive."""

    from google import genai

    key = (config.api_key, config.vertexai_enabled, config.vertex_project, config.vertex_location)
    client = _CLIENT_CACHE.get(key)
    if client is None:
        if config.api_key:
            client = genai.Client(api_key=config.api_key)
        else:
            client = genai.Client(
                vertexai=True,
                project=config.vertex_project,
                location=config.vertex_location,
            )
        _CLIENT_CACHE[key] = client
    return client


def _live_embedding(text: str, config: EmbeddingConfig) -> list[float]:
    from google.genai import types

    client = _genai_client(config)
    response = client.models.embed_content(
        model=config.model,
        contents=[text or " "],
        config=types.EmbedContentConfig(output_dimensionality=config.dimensions),
    )
    embeddings = getattr(response, "embeddings", None)
    if not embeddings:
        raise EmbeddingError("Embedding response did not include vectors.")
    return list(embeddings[0].values)


def _deterministic_embedding(text: str, dimensions: int) -> list[float]:
    """Stable pseudo-embedding derived from a hash of the text.

    Not semantically meaningful, but reproducible and the correct shape — used only
    when no embedding provider is configured (tests/offline).
    """

    values: list[float] = []
    counter = 0
    while len(values) < dimensions:
        digest = hashlib.sha256(f"{text}|{counter}".encode("utf-8")).digest()
        for i in range(0, len(digest), 4):
            if len(values) >= dimensions:
                break
            chunk = int.from_bytes(digest[i : i + 4], "big")
            values.append((chunk / 0xFFFFFFFF) * 2.0 - 1.0)
        counter += 1
    return _normalize(values, dimensions)


def _normalize(values: Sequence[float], dimensions: int) -> list[float]:
    vector = list(values[:dimensions])
    if len(vector) < dimensions:
        vector.extend([0.0] * (dimensions - len(vector)))
    norm = math.sqrt(sum(component * component for component in vector))
    if norm == 0.0:
        return vector
    return [component / norm for component in vector]
