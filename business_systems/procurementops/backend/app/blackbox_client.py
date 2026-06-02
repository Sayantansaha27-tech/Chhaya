"""HTTP client for the public Agent BlackBox integration boundary."""

from __future__ import annotations

from typing import Any

import httpx

from shared.auth import load_api_key

from business_systems.procurementops.backend.app.blackbox_config import (
    AGENT_BLACKBOX_BASE_URL,
    AGENT_BLACKBOX_TIMEOUT_SECONDS,
)


class AgentBlackBoxUnavailable(RuntimeError):
    """Raised when the Agent BlackBox API cannot be reached."""


class AgentBlackBoxInvalidResponse(RuntimeError):
    """Raised when Agent BlackBox returns a malformed response."""


class AgentBlackBoxHttpClient:
    """Small HTTP-only client for public `/integrations/*` APIs."""

    def __init__(
        self,
        *,
        base_url: str = AGENT_BLACKBOX_BASE_URL,
        timeout_seconds: float = AGENT_BLACKBOX_TIMEOUT_SECONDS,
    ) -> None:
        self.base_url = base_url.rstrip("/")
        self.timeout_seconds = timeout_seconds

    def register_agent(self, payload: dict[str, Any]) -> dict[str, Any]:
        return self._post("/integrations/agents/register", payload)

    def register_tool(self, payload: dict[str, Any]) -> dict[str, Any]:
        return self._post("/integrations/tools/register", payload)

    def register_policy(self, payload: dict[str, Any]) -> dict[str, Any]:
        return self._post("/integrations/policies/register", payload)

    def evaluate_tool_attempt(self, payload: dict[str, Any]) -> dict[str, Any]:
        return self._post("/integrations/tool-attempts/evaluate", payload)

    def _post(self, path: str, payload: dict[str, Any]) -> dict[str, Any]:
        # Forward the shared API key so ProcurementOps can call Agent BlackBox when the
        # auth gate is enabled. No-op header when no key is configured.
        api_key = load_api_key()
        headers = {"X-API-Key": api_key} if api_key else None
        try:
            response = httpx.post(
                f"{self.base_url}{path}",
                json=payload,
                timeout=self.timeout_seconds,
                headers=headers,
            )
            response.raise_for_status()
            data = response.json()
        except httpx.HTTPError as exc:
            raise AgentBlackBoxUnavailable("Agent BlackBox unavailable. Action was not executed.") from exc
        except ValueError as exc:
            raise AgentBlackBoxInvalidResponse("Agent BlackBox returned non-JSON response.") from exc

        if not isinstance(data, dict):
            raise AgentBlackBoxInvalidResponse("Agent BlackBox returned an invalid response shape.")
        return data
