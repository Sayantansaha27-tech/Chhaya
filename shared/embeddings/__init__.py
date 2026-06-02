"""Generic Gemini text-embedding capability shared by Agent BlackBox and business systems.

This package contains no business logic. It produces embedding vectors used to build
and query semantic agent memory (Atlas Vector Search). When Gemini is not configured
(e.g. unit tests), a deterministic local fallback vector is produced so callers never
depend on the network.
"""

from shared.embeddings.client import (
    EmbeddingError,
    embed_text,
    embedding_provider,
    embedding_available,
)
from shared.embeddings.config import EmbeddingConfig, load_embedding_config

__all__ = [
    "EmbeddingConfig",
    "EmbeddingError",
    "embed_text",
    "embedding_available",
    "embedding_provider",
    "load_embedding_config",
]
