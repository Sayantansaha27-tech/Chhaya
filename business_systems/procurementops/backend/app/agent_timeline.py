"""ProcurementAgent activity timeline helpers."""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

from business_systems.procurementops.backend.app.constants import PROCUREMENT_AGENT_ID
from business_systems.procurementops.backend.app.models import AgentActivityEvent, AgentActivityEventType


def record_agent_activity(
    repository,
    *,
    event_type: AgentActivityEventType,
    object_type: str,
    object_id: str,
    summary: str,
    details: dict[str, Any] | None = None,
    agent_id: str = PROCUREMENT_AGENT_ID,
) -> AgentActivityEvent:
    event = AgentActivityEvent(
        activity_id=repository.id_generator.next_agent_activity_id(),
        agent_id=agent_id,
        event_type=event_type,
        object_type=object_type,
        object_id=object_id,
        summary=summary,
        details=details or {},
        created_at=_now(),
    )
    return repository.record_agent_activity(event)


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()
