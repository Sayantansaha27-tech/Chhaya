"""Gemini adapter for Failure Investigator."""

from __future__ import annotations

import json
import os
import re
from pathlib import Path
from typing import Any

DEFAULT_GEMINI_MODEL = "gemini-1.5-pro"


class GeminiConfigurationError(RuntimeError):
    """Raised when Gemini mode is requested without usable configuration."""


class GeminiInvestigationError(RuntimeError):
    """Raised when Gemini generation or parsing fails."""


def _load_environment() -> None:
    repo_root = Path(__file__).resolve().parents[3]
    for path in (repo_root / ".env", repo_root / "backend" / ".env"):
        if not path.exists():
            continue
        values = _read_env_file(path)
        for key, value in values.items():
            if key.isidentifier():
                os.environ.setdefault(key, value)
        if "API KEY" in values:
            os.environ.setdefault("GOOGLE_API_KEY", values["API KEY"])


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


def get_gemini_model() -> str:
    _load_environment()
    return os.getenv("GEMINI_MODEL", DEFAULT_GEMINI_MODEL)


def is_gemini_configured() -> bool:
    """Return true when API-key Gemini mode can be attempted."""

    _load_environment()
    return bool(os.getenv("GOOGLE_API_KEY"))


def _extract_json_object(text: str) -> dict[str, Any]:
    cleaned = text.strip()
    if cleaned.startswith("```"):
        cleaned = re.sub(r"^```(?:json)?\s*", "", cleaned)
        cleaned = re.sub(r"\s*```$", "", cleaned)
    try:
        return json.loads(cleaned)
    except json.JSONDecodeError:
        match = re.search(r"\{.*\}", cleaned, flags=re.DOTALL)
        if not match:
            raise GeminiInvestigationError("Gemini response did not contain a JSON object.")
        return json.loads(match.group(0))


def generate_json_response(prompt: str, *, model: str | None = None) -> dict[str, Any]:
    """Call Gemini and return a parsed JSON object."""

    if not is_gemini_configured():
        raise GeminiConfigurationError("GOOGLE_API_KEY is not configured.")

    try:
        from google import genai
    except ImportError as exc:
        raise GeminiConfigurationError("google-genai is not installed.") from exc

    selected_model = model or get_gemini_model()
    try:
        client = genai.Client(api_key=os.environ["GOOGLE_API_KEY"])
        response = client.models.generate_content(model=selected_model, contents=prompt)
        text = getattr(response, "text", None)
        if not text:
            raise GeminiInvestigationError("Gemini response did not include text.")
        return _extract_json_object(text)
    except GeminiInvestigationError:
        raise
    except Exception as exc:
        raise GeminiInvestigationError(f"Gemini call failed: {exc}") from exc


def generate_investigation_response(prompt: str, *, model: str | None = None) -> dict[str, Any]:
    """Call Gemini for investigator output and return a parsed JSON object."""

    return generate_json_response(prompt, model=model)
