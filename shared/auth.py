"""Shared API-key authentication + role mapping for the Chhaya services.

Two layers:
  1. Authentication (this middleware): every state-changing request
     (POST/PUT/PATCH/DELETE) must carry a valid API key. Reads (GET/HEAD) and CORS
     preflight (OPTIONS) are open. Enforced only when at least one key is configured;
     with no key configured the gate is open, which keeps unit tests (hermetic env)
     and local exploration friction-free.
  2. Authorization (role mapping, enforced by callers via per-route dependencies): each
     key maps to a set of roles. The single ``CHHAYA_API_KEY`` is an all-roles superkey
     (backward compatible). Additional role-scoped keys are configured via
     ``CHHAYA_API_KEYS`` as ``key:role1|role2,key2:role3`` so segregation of duties can
     be enforced (e.g. a requester key cannot approve).

Keys are accepted as ``X-API-Key`` or ``Authorization: Bearer <key>``.

This module is generic infrastructure — it imports no business-system or Agent BlackBox
code, so both apps can use it.
"""

from __future__ import annotations

import os

from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import JSONResponse

MUTATING_METHODS = frozenset({"POST", "PUT", "PATCH", "DELETE"})
DEFAULT_EXEMPT_PATHS = frozenset({"/", "/health", "/docs", "/redoc", "/openapi.json"})

API_KEY_ENV = "CHHAYA_API_KEY"
ROLE_KEYS_ENV = "CHHAYA_API_KEYS"
ROLE_WILDCARD = "*"  # the superkey holds every role


def load_api_key() -> str | None:
    raw = os.getenv(API_KEY_ENV)
    cleaned = raw.strip() if raw else ""
    return cleaned or None


def load_role_keys() -> dict[str, frozenset[str]]:
    """Parse ``CHHAYA_API_KEYS`` (``key:role1|role2,key2:role3``) into {key: {roles}}."""

    raw = os.getenv(ROLE_KEYS_ENV, "")
    mapping: dict[str, frozenset[str]] = {}
    for entry in raw.split(","):
        entry = entry.strip()
        if not entry or ":" not in entry:
            continue
        key, roles = entry.split(":", 1)
        key = key.strip()
        role_set = frozenset(r.strip() for r in roles.replace("|", " ").split() if r.strip())
        if key and role_set:
            mapping[key] = role_set
    return mapping


def valid_keys() -> set[str]:
    keys = set(load_role_keys())
    superkey = load_api_key()
    if superkey:
        keys.add(superkey)
    return keys


def new_api_key(nbytes: int = 24) -> str:
    """Generate a fresh URL-safe API key (used by onboarding to issue role keys)."""
    import secrets

    return secrets.token_urlsafe(nbytes)


def format_role_keys(key_roles: dict[str, list[str]]) -> str:
    """Build a ``CHHAYA_API_KEYS`` value from ``{key: [roles]}`` (inverse of load_role_keys)."""
    return ",".join(f"{key}:{'|'.join(roles)}" for key, roles in key_roles.items())


def auth_enabled() -> bool:
    return bool(valid_keys())


def extract_api_key(headers) -> str | None:
    provided = headers.get("x-api-key")
    if provided:
        return provided.strip()
    authorization = headers.get("authorization", "")
    if authorization.lower().startswith("bearer "):
        return authorization[7:].strip()
    return None


def roles_for_key(key: str | None) -> frozenset[str]:
    if not key:
        return frozenset()
    superkey = load_api_key()
    if superkey and key == superkey:
        return frozenset({ROLE_WILDCARD})
    return load_role_keys().get(key, frozenset())


def caller_roles(headers) -> frozenset[str]:
    return roles_for_key(extract_api_key(headers))


def has_role(caller: frozenset[str], required) -> bool:
    return ROLE_WILDCARD in caller or bool(caller & set(required))


class ApiKeyAuthMiddleware(BaseHTTPMiddleware):
    def __init__(self, app, *, exempt_paths: frozenset[str] = frozenset()) -> None:
        super().__init__(app)
        self.exempt_paths = set(DEFAULT_EXEMPT_PATHS) | set(exempt_paths)

    async def dispatch(self, request: Request, call_next):
        if (
            not auth_enabled()
            or request.method not in MUTATING_METHODS
            or request.url.path in self.exempt_paths
        ):
            return await call_next(request)

        provided = extract_api_key(request.headers)
        if not provided or provided not in valid_keys():
            return JSONResponse(
                status_code=401,
                content={
                    "detail": "Missing or invalid API key. Provide X-API-Key or Authorization: Bearer <key>."
                },
            )
        return await call_next(request)
