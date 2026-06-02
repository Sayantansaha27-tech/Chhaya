"""Factory for external registry repository selection."""

from __future__ import annotations

from shared.mongodb.config import load_mongodb_config

from backend.app.integration_sdk.registry_repository import LocalJsonExternalRegistryRepository


def create_external_registry_repository(*, storage_mode: str | None = None, db=None):
    mode = storage_mode or load_mongodb_config().agent_blackbox_storage_mode
    if mode == "mongodb":
        from backend.app.integration_sdk.registry_mongo_repository import MongoExternalRegistryRepository

        return MongoExternalRegistryRepository(db=db)
    if mode == "local_json":
        return LocalJsonExternalRegistryRepository()
    raise ValueError(f"Unsupported Agent BlackBox external registry storage mode: {mode}")
