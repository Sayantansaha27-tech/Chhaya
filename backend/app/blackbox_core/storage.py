"""Compatibility helpers for core governance package storage."""

from __future__ import annotations

from pathlib import Path

from backend.app.blackbox_core.audit_artifact import CoreGovernancePackage
from backend.app.blackbox_core.storage_repository import (
    CoreStorageError,
    LocalJsonGovernancePackageRepository,
)
from shared.mongodb.config import load_mongodb_config


DEFAULT_CORE_STORAGE_DIR = Path(__file__).resolve().parents[2] / "storage" / "core"


def _repository(storage_dir: str | Path | None = None):
    if storage_dir is not None:
        return LocalJsonGovernancePackageRepository(storage_dir)
    if load_mongodb_config().agent_blackbox_storage_mode == "mongodb":
        from backend.app.persistence.governance_mongo_repository import MongoGovernancePackageRepository

        return MongoGovernancePackageRepository()
    return LocalJsonGovernancePackageRepository(DEFAULT_CORE_STORAGE_DIR)


def resolve_core_package_path(episode_id: str, storage_dir: str | Path | None = None) -> Path:
    return _repository(storage_dir).resolve_path(episode_id)


def save_core_governance_package(
    package: CoreGovernancePackage,
    storage_dir: str | Path | None = None,
) -> Path | str:
    saved = _repository(storage_dir).save_package(package)
    return Path(saved) if str(saved).endswith(".json") else saved


def package_exists(
    episode_id: str,
    storage_dir: str | Path | None = None,
) -> bool:
    return _repository(storage_dir).exists(episode_id)


def load_core_governance_package(
    episode_id: str,
    storage_dir: str | Path | None = None,
) -> CoreGovernancePackage:
    return _repository(storage_dir).load_package(episode_id)


def _list_core_package_paths(storage_dir: str | Path | None = None) -> list[Path]:
    repository = _repository(storage_dir)
    if hasattr(repository, "_package_paths"):
        return repository._package_paths()
    return []


def list_core_governance_packages(
    storage_dir: str | Path | None = None,
) -> list[CoreGovernancePackage]:
    return _repository(storage_dir).list_packages()


def load_latest_core_governance_package(
    storage_dir: str | Path | None = None,
) -> CoreGovernancePackage:
    return _repository(storage_dir).load_latest_package()
