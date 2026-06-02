"""Factory for ProcurementOps repository selection."""

from __future__ import annotations

from pathlib import Path

from business_systems.procurementops.backend.app.config import procurementops_storage_mode
from business_systems.procurementops.backend.app.in_memory_repository import InMemoryProcurementOpsRepository
from business_systems.procurementops.backend.app.local_json_repository import LocalJsonProcurementOpsRepository


def create_repository(*, storage_mode: str | None = None, storage_dir: Path | str | None = None):
    mode = storage_mode or procurementops_storage_mode()
    if mode == "memory":
        return InMemoryProcurementOpsRepository()
    if mode == "local_json":
        return LocalJsonProcurementOpsRepository(storage_dir=storage_dir)
    if mode == "mongodb":
        from business_systems.procurementops.backend.app.mongo_repository import MongoProcurementOpsRepository

        return MongoProcurementOpsRepository()
    raise ValueError(f"Unsupported ProcurementOps storage mode: {mode}")
