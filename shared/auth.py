"""Shared API-key authentication for the Chhaya services.

Gates every state-changing request (POST/PUT/PATCH/DELETE) behind a shared API key.
Reads (GET/HEAD) and CORS preflight (OPTIONS) are open. Auth is enforced only when
``CHHAYA_API_KEY`` is configured in the environment; when it is unset the gate is
open, which keeps unit tests (hermetic env, no key) and local exploration friction-free
while production/runtime simply sets the key. The key is accepted as ``X-API-Key`` or
``Authorization: Bearer <key>``.

This module is generic infrastructure — it imports no business-system or Agent BlackBox
code, so it is safe for both apps to use.
"""

from __future__ import annotations

import os

from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import JSONResponse

MUTATING_METHODS = frozenset({"POST", "PUT", "PATCH", "DELETE"})
DEFAULT_EXEMPT_PATHS = frozenset({"/", "/health", "/docs", "/redoc", "/openapi.json"})

API_KEY_ENV = "CHHAYA_API_KEY"


def load_api_key() -> str | None:
    raw = os.getenv(API_KEY_ENV)
    cleaned = raw.strip() if raw else ""
    return cleaned or None


def auth_enabled() -> bool:
    return load_api_key() is not None


def extract_api_key(headers) -> str | None:
    provided = headers.get("x-api-key")
    if provided:
        return provided.strip()
    authorization = headers.get("authorization", "")
    if authorization.lower().startswith("bearer "):
        return authorization[7:].strip()
    return None


class ApiKeyAuthMiddleware(BaseHTTPMiddleware):
    def __init__(self, app, *, exempt_paths: frozenset[str] = frozenset()) -> None:
        super().__init__(app)
        self.exempt_paths = set(DEFAULT_EXEMPT_PATHS) | set(exempt_paths)

    async def dispatch(self, request: Request, call_next):
        expected = load_api_key()
        if (
            expected is None
            or request.method not in MUTATING_METHODS
            or request.url.path in self.exempt_paths
        ):
            return await call_next(request)

        provided = extract_api_key(request.headers)
        if not provided or provided != expected:
            return JSONResponse(
                status_code=401,
                content={
                    "detail": "Missing or invalid API key. Provide X-API-Key or Authorization: Bearer <key>."
                },
            )
        return await call_next(request)
