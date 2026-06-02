"""Repository boundary for governance package storage."""

from __future__ import annotations

from pathlib import Path
from typing import Protocol

from backend.app.blackbox_core.audit_artifact import CoreGovernancePackage


class CoreStorageError(RuntimeError):
    """Raised when a core governance package cannot be found or read."""


class GovernancePackageRepository(Protocol):
    def save_package(self, package: CoreGovernancePackage) -> str:
        ...

    def load_package(self, episode_id: str) -> CoreGovernancePackage:
        ...

    def load_latest_package(self) -> CoreGovernancePackage:
        ...

    def list_packages(self) -> list[CoreGovernancePackage]:
        ...

    def exists(self, episode_id: str) -> bool:
        ...


class LocalJsonGovernancePackageRepository:
    """Local JSON repository used until persistent storage is introduced."""

    def __init__(self, storage_dir: str | Path | None = None) -> None:
        self.storage_dir = (
            Path(storage_dir)
            if storage_dir is not None
            else Path(__file__).resolve().parents[2] / "storage" / "core"
        )

    def resolve_path(self, episode_id: str) -> Path:
        return self.storage_dir / f"{episode_id}_governance_package.json"

    def save_package(self, package: CoreGovernancePackage) -> str:
        self.storage_dir.mkdir(parents=True, exist_ok=True)
        episode_id = package.episode.episode_id
        path = self.resolve_path(episode_id)
        path.write_text(package.model_dump_json(indent=2), encoding="utf-8")
        return str(path)

    def exists(self, episode_id: str) -> bool:
        return self.resolve_path(episode_id).exists()

    def load_package(self, episode_id: str) -> CoreGovernancePackage:
        path = self.resolve_path(episode_id)
        if not path.exists():
            raise CoreStorageError(f"Core governance package not found for episode {episode_id}.")
        try:
            return CoreGovernancePackage.model_validate_json(path.read_text(encoding="utf-8"))
        except Exception as exc:  # pragma: no cover - defensive corruption guard
            raise CoreStorageError(f"Failed to load core governance package for episode {episode_id}: {exc}") from exc

    def _package_paths(self) -> list[Path]:
        if not self.storage_dir.exists():
            return []
        return sorted(
            self.storage_dir.glob("*_governance_package.json"),
            key=lambda path: path.stat().st_mtime,
            reverse=True,
        )

    def list_packages(self) -> list[CoreGovernancePackage]:
        packages: list[CoreGovernancePackage] = []
        for path in self._package_paths():
            try:
                packages.append(CoreGovernancePackage.model_validate_json(path.read_text(encoding="utf-8")))
            except Exception as exc:
                raise CoreStorageError(f"Failed to load core governance package {path.name}: {exc}") from exc
        return packages

    def load_latest_package(self) -> CoreGovernancePackage:
        paths = self._package_paths()
        if not paths:
            raise CoreStorageError("No core governance package found.")
        latest = paths[0]
        try:
            return CoreGovernancePackage.model_validate_json(latest.read_text(encoding="utf-8"))
        except Exception as exc:
            raise CoreStorageError(f"Failed to load latest core governance package {latest.name}: {exc}") from exc
