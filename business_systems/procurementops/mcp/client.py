"""Thin HTTP client the MCP tools use to call the ProcurementOps public API.

Modelled on ``AgentBlackBoxHttpClient``. Every call forwards the resolved API
key and targets a real ProcurementOps route, so authentication, RBAC, and
governance are enforced server-side — the MCP layer adds no privilege.

Design choice for agent ergonomics: HTTP 4xx responses (a governance block, a
validation error, a missing record) are returned as a structured
``{"ok": False, "status": ..., "error": ...}`` dict rather than raised, so the
agent can read "blocked: missing controls" and decide to remediate instead of
crashing. Only connection-level failures (the service is down) raise
``ProcurementOpsUnavailable``.
"""

from __future__ import annotations

from typing import Any

import httpx

from business_systems.procurementops.mcp.config import (
    PROCUREMENTOPS_BASE_URL,
    PROCUREMENTOPS_TIMEOUT_SECONDS,
    resolve_mcp_api_key,
)


class ProcurementOpsUnavailable(RuntimeError):
    """Raised when the ProcurementOps API cannot be reached at all."""


class ProcurementOpsClient:
    """HTTP-only client for the ProcurementOps public API (`:8010`)."""

    def __init__(
        self,
        *,
        base_url: str = PROCUREMENTOPS_BASE_URL,
        timeout_seconds: float = PROCUREMENTOPS_TIMEOUT_SECONDS,
        api_key: str | None = None,
    ) -> None:
        self.base_url = base_url.rstrip("/")
        self.timeout_seconds = timeout_seconds
        # None => resolve from env per call (lets the key change at runtime);
        # an explicit value (including "") pins it, which tests rely on.
        self._api_key = api_key

    def _headers(self) -> dict[str, str] | None:
        key = self._api_key if self._api_key is not None else resolve_mcp_api_key()
        return {"X-API-Key": key} if key else None

    def get(self, path: str, params: dict[str, Any] | None = None) -> Any:
        return self._request("GET", path, params=params)

    def post(self, path: str, json: dict[str, Any] | None = None) -> Any:
        return self._request("POST", path, json=json)

    def _request(
        self,
        method: str,
        path: str,
        *,
        params: dict[str, Any] | None = None,
        json: dict[str, Any] | None = None,
    ) -> Any:
        url = f"{self.base_url}/procurementops{path}"
        try:
            response = httpx.request(
                method,
                url,
                params=params,
                json=json,
                timeout=self.timeout_seconds,
                headers=self._headers(),
            )
        except httpx.HTTPError as exc:  # connection refused, timeout, DNS, ...
            raise ProcurementOpsUnavailable(
                f"ProcurementOps unavailable at {self.base_url}. The action was not executed."
            ) from exc

        if response.status_code >= 400:
            return {"ok": False, "status": response.status_code, "error": _detail(response)}
        try:
            return response.json()
        except ValueError:
            return {"ok": True, "status": response.status_code, "text": response.text}


def _detail(response: httpx.Response) -> Any:
    try:
        body = response.json()
    except ValueError:
        return response.text
    if isinstance(body, dict) and "detail" in body:
        return body["detail"]
    return body
