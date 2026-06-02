"""In-memory ProcurementOps repository implementation."""

from __future__ import annotations

from business_systems.procurementops.backend.app.repository import ProcurementOpsRepository


class InMemoryProcurementOpsRepository(ProcurementOpsRepository):
    """Explicit in-memory repository for deterministic tests."""

    storage_mode = "memory"
