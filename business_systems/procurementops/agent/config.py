"""Configuration for the ProcurementOps agent.

Resolves the Gemini model and makes sure the API key the project already uses
(`GEMINI_API_KEY`) is visible to Google ADK / google-genai, which look for
`GOOGLE_API_KEY`. Mirrors the model default of the existing intelligence layer
without importing it (boundary).
"""

from __future__ import annotations

import os

# Match the intelligence layer's default so the agent uses the same Gemini model
# unless explicitly overridden for the agent.
DEFAULT_AGENT_MODEL = "gemini-3.1-pro-preview"

AGENT_NAME = "procurement_ops_agent"
APP_NAME = "procurementops"

_API_KEY_SOURCES = ("GOOGLE_API_KEY", "GEMINI_API_KEY", "GOOGLE_GENAI_API_KEY", "GOOGLE_AI_API_KEY")


def agent_model() -> str:
    return (
        os.environ.get("PROCUREMENT_AGENT_MODEL")
        or os.environ.get("GEMINI_MODEL")
        or DEFAULT_AGENT_MODEL
    ).strip() or DEFAULT_AGENT_MODEL


def _detect_api_key() -> str | None:
    for source in _API_KEY_SOURCES:
        value = os.environ.get(source)
        if value and value.strip():
            return value.strip()
    return None


def ensure_gemini_env() -> bool:
    """Make the configured Gemini credentials usable by ADK / google-genai.

    ADK in API-key (non-Vertex) mode reads ``GOOGLE_API_KEY``; the project stores
    its key as ``GEMINI_API_KEY``. Mirror it across, and default the Vertex flag
    off when an API key is present. Returns True when a usable key is configured.
    """
    use_vertex = os.environ.get("GOOGLE_GENAI_USE_VERTEXAI", "").strip().lower() in {"1", "true", "yes", "on"}
    if use_vertex:
        return bool(os.environ.get("GOOGLE_CLOUD_PROJECT") or os.environ.get("GCP_PROJECT_ID"))

    key = _detect_api_key()
    if not key:
        return False
    os.environ.setdefault("GOOGLE_API_KEY", key)
    # Be explicit so ADK uses the Gemini Developer API, not Vertex.
    os.environ.setdefault("GOOGLE_GENAI_USE_VERTEXAI", "0")
    return True
