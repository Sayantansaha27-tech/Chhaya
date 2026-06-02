"""Live Gemini client for intelligence generation."""

from __future__ import annotations

from typing import Any

from backend.app.intelligence.gemini_config import (
    GeminiConfig,
    GeminiConfigurationError,
    load_gemini_config,
    require_gemini_configured,
    sanitize_gemini_error,
)
from backend.app.intelligence.intelligence_models import GeminiCallResult


class GeminiGenerationError(RuntimeError):
    """Raised when a live Gemini request fails."""


class GeminiClient:
    """Thin wrapper around google-genai with injectable behavior for tests."""

    def __init__(
        self,
        *,
        config: GeminiConfig | None = None,
        timeout_seconds: int = 60,
        generator=None,
    ) -> None:
        self.config = config or load_gemini_config()
        self.timeout_seconds = timeout_seconds
        self._generator = generator

    def generate_structured_text(self, prompt: str) -> GeminiCallResult:
        config = require_gemini_configured(self.config)
        if self._generator is not None:
            text = self._generator(prompt, config)
            return GeminiCallResult(model=config.model, raw_text=str(text))

        try:
            from google import genai
            from google.genai import types
        except ImportError as exc:  # pragma: no cover - dependency availability is environment-specific.
            raise GeminiConfigurationError("google-genai is not installed.") from exc

        try:
            http_options = types.HttpOptions(timeout=self.timeout_seconds * 1000)
            if config.api_key:
                client = genai.Client(api_key=config.api_key, http_options=http_options)
            else:
                client = genai.Client(
                    vertexai=True,
                    project=config.vertex_project,
                    location=config.vertex_location,
                    http_options=http_options,
                )
            generation_config = types.GenerateContentConfig(
                temperature=0.1,
                maxOutputTokens=8192,
                responseMimeType="application/json",
            )
            response = client.models.generate_content(
                model=config.model,
                contents=prompt,
                config=generation_config,
            )
            text = getattr(response, "text", None)
            if not text:
                raise GeminiGenerationError("Gemini response did not include text.")
            return GeminiCallResult(
                model=config.model,
                raw_text=text,
                response_metadata=_response_metadata(response),
            )
        except GeminiGenerationError:
            raise
        except Exception as exc:
            raise GeminiGenerationError(
                f"Gemini call failed: {sanitize_gemini_error(str(exc), config)}"
            ) from exc


def _response_metadata(response: Any) -> dict[str, Any]:
    metadata: dict[str, Any] = {}
    usage = getattr(response, "usage_metadata", None)
    if usage is not None:
        try:
            metadata["usage_metadata"] = usage.model_dump(mode="json")
        except AttributeError:
            metadata["usage_metadata"] = str(usage)
    return metadata
