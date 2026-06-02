"""Shared MongoDB client helpers."""

from __future__ import annotations

from threading import RLock
from typing import Any

from shared.mongodb.config import MongoDBConfig, load_mongodb_config


class MongoDBUnavailable(RuntimeError):
    """Raised when MongoDB is disabled, unconfigured, or unreachable."""


_CLIENT_CACHE: dict[tuple[str, str, str], Any] = {}
_CLIENT_CACHE_LOCK = RLock()


def get_mongo_client(config: MongoDBConfig | None = None, *, use_cache: bool = True):
    config = config or load_mongodb_config()
    if not config.enabled:
        raise MongoDBUnavailable("MONGODB_ENABLED is false.")
    if not config.has_configured_uri:
        raise MongoDBUnavailable("MONGODB_URI is not configured.")

    cache_key = _client_cache_key(config)
    if use_cache:
        with _CLIENT_CACHE_LOCK:
            cached = _CLIENT_CACHE.get(cache_key)
            if cached is not None:
                return cached
            client = _create_mongo_client(config)
            _CLIENT_CACHE[cache_key] = client
            return client

    return _create_mongo_client(config)


def reset_mongo_client_cache(*, close: bool = True) -> None:
    """Clear process-local MongoClient cache; intended for tests/diagnostics."""

    with _CLIENT_CACHE_LOCK:
        clients = list(_CLIENT_CACHE.values())
        _CLIENT_CACHE.clear()
    if close:
        for client in clients:
            try:
                client.close()
            except Exception:
                continue


def _client_cache_key(config: MongoDBConfig) -> tuple[str, str, str]:
    return (config.uri or "", config.database, config.app_name)


def _create_mongo_client(config: MongoDBConfig):
    try:
        import certifi
        from pymongo import MongoClient
        from pymongo.server_api import ServerApi
    except ImportError as exc:  # pragma: no cover - environment dependent
        raise MongoDBUnavailable("pymongo is not installed.") from exc

    client_kwargs: dict[str, Any] = {
        "appname": config.app_name,
        "server_api": ServerApi("1"),
        "serverSelectionTimeoutMS": 5000,
    }
    if config.uri and config.uri.startswith("mongodb+srv://"):
        client_kwargs["tlsCAFile"] = certifi.where()
    return MongoClient(config.uri, **client_kwargs)


def get_mongo_database(config: MongoDBConfig | None = None, *, client=None):
    config = config or load_mongodb_config()
    resolved_client = client if client is not None else get_mongo_client(config)
    return resolved_client[config.database]


def ping_database(db) -> bool:
    db.client.admin.command("ping")
    return True
