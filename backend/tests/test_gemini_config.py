"""Tests for Gemini intelligence configuration."""

from __future__ import annotations

import os
import unittest
from unittest.mock import patch

from backend.app.intelligence.gemini_config import load_gemini_config


class GeminiConfigTest(unittest.TestCase):
    def test_detects_gemini_api_key_without_exposing_value(self) -> None:
        with patch.dict(
            os.environ,
            {"GEMINI_API_KEY": "secret-value", "GEMINI_MODEL": "gemini-test"},
            clear=True,
        ):
            config = load_gemini_config(load_env_files=False)

        self.assertTrue(config.configured)
        self.assertEqual("GEMINI_API_KEY", config.api_key_source)
        self.assertEqual("api_key", config.auth_mode)
        status = config.status()
        self.assertEqual("****", status["api_key_masked"])
        self.assertNotIn("secret-value", str(status))
        self.assertEqual("gemini-test", status["model"])

    def test_prefers_gemini_api_key_over_google_api_key(self) -> None:
        with patch.dict(
            os.environ,
            {"GEMINI_API_KEY": "gemini-secret", "GOOGLE_API_KEY": "google-secret"},
            clear=True,
        ):
            config = load_gemini_config(load_env_files=False)

        self.assertEqual("GEMINI_API_KEY", config.api_key_source)
        self.assertEqual("gemini-secret", config.api_key)

    def test_supports_vertex_style_configuration(self) -> None:
        with patch.dict(
            os.environ,
            {
                "GOOGLE_GENAI_USE_VERTEXAI": "true",
                "GOOGLE_CLOUD_PROJECT": "project-id",
                "GOOGLE_CLOUD_LOCATION": "us-central1",
            },
            clear=True,
        ):
            config = load_gemini_config(load_env_files=False)

        self.assertTrue(config.configured)
        self.assertEqual("vertex_ai", config.auth_mode)
        self.assertIsNone(config.api_key_source)


if __name__ == "__main__":
    unittest.main()

