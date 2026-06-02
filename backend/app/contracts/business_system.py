"""Domain-agnostic contract for connected business systems."""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, ConfigDict


class BusinessSystemProfile(BaseModel):
    """Represents a business system where agents read context and attempt actions."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    business_system_id: str
    name: str
    domain: str
    description: str
    adapter_type: Literal["local_simulation", "api", "database", "mcp", "manual"]
    status: Literal["planned", "active", "inactive", "archived"]
