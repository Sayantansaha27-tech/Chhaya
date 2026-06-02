"""Tests for the shared embedding capability (deterministic fallback + injection)."""

from __future__ import annotations

import math
import unittest

from shared.embeddings import EmbeddingError, embed_text
from shared.embeddings.config import EmbeddingConfig


def _unconfigured(dimensions: int = 16) -> EmbeddingConfig:
    return EmbeddingConfig(
        model="test-model",
        dimensions=dimensions,
        api_key=None,
        vertexai_enabled=False,
        vertex_project=None,
        vertex_location=None,
    )


class EmbeddingsTest(unittest.TestCase):
    def test_fallback_is_deterministic_and_shaped(self) -> None:
        config = _unconfigured()
        first = embed_text("create_purchase_order blocked", config=config)
        second = embed_text("create_purchase_order blocked", config=config)
        self.assertEqual(16, len(first))
        self.assertEqual(first, second)
        self.assertAlmostEqual(1.0, math.sqrt(sum(x * x for x in first)), places=5)

    def test_different_text_differs(self) -> None:
        config = _unconfigured()
        self.assertNotEqual(embed_text("alpha", config=config), embed_text("beta", config=config))

    def test_embedder_injection_is_normalized(self) -> None:
        config = _unconfigured(dimensions=4)
        vector = embed_text("x", config=config, embedder=lambda _t, _c: [3.0, 0.0, 0.0, 4.0])
        self.assertEqual(4, len(vector))
        self.assertAlmostEqual(1.0, math.sqrt(sum(x * x for x in vector)), places=5)
        self.assertAlmostEqual(0.6, vector[0], places=5)

    def test_not_configured_without_fallback_raises(self) -> None:
        config = _unconfigured()
        with self.assertRaises(EmbeddingError):
            embed_text("x", config=config, allow_fallback=False)


if __name__ == "__main__":
    unittest.main()
