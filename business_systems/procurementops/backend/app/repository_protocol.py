"""ProcurementOps repository protocol.

The concrete implementations are the existing in-memory repository and the
local JSON-backed repository. The protocol stays intentionally small here:
runtime callers depend on behavior, while tests assert concrete methods.
"""

from __future__ import annotations

from typing import Protocol


class ProcurementOpsRepositoryProtocol(Protocol):
    storage_mode: str
