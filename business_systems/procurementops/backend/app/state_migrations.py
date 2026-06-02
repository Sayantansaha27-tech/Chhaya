"""ProcurementOps state migration placeholder."""

from __future__ import annotations

from business_systems.procurementops.backend.app import seed_data


CURRENT_PROCUREMENTOPS_STATE_SCHEMA_VERSION = "procurementops_state.v1"


def migrate_state_if_needed(raw_state: dict) -> dict:
    if raw_state.get("schema_version") in {None, CURRENT_PROCUREMENTOPS_STATE_SCHEMA_VERSION}:
        if raw_state.get("schema_version") is None:
            raw_state["schema_version"] = CURRENT_PROCUREMENTOPS_STATE_SCHEMA_VERSION
        raw_state.setdefault("policies", [item.model_dump(mode="json") for item in seed_data.POLICIES])
        raw_state.setdefault("budget_reservations", [])
        raw_state.setdefault("tool_attempts", [])
        raw_state.setdefault("blocked_actions", [])
        raw_state.setdefault("governance_results", [])
        raw_state.setdefault("readiness_assessments", [])
        raw_state.setdefault("remediation_plans", [])
        raw_state.setdefault("agent_activity_events", [])
        raw_state.setdefault("metadata", {})
        return raw_state
    raise ValueError(f"Unsupported ProcurementOps state schema version: {raw_state.get('schema_version')}")
