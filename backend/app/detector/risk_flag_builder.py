"""Consistent RiskFlag construction for deterministic detection rules."""

from __future__ import annotations

from typing import Any

from backend.app.data.schemas import RiskFlag, Severity


def build_risk_flag(
    *,
    risk_flag_id: str,
    episode_id: str,
    risk_type: str,
    generic_risk_type: str | None = None,
    domain_risk_type: str | None = None,
    business_system_id: str | None = None,
    scenario_id: str | None = None,
    tool_id: str | None = None,
    severity: Severity,
    confidence: float,
    title: str,
    explanation: str,
    evidence_event_ids: list[str],
    evidence: list[dict[str, Any]],
    recommended_investigation_focus: str,
) -> RiskFlag:
    """Build a RiskFlag with the canonical PRD 5 shape."""

    return RiskFlag(
        risk_flag_id=risk_flag_id,
        episode_id=episode_id,
        risk_type=risk_type,
        generic_risk_type=generic_risk_type,
        domain_risk_type=domain_risk_type or risk_type,
        business_system_id=business_system_id,
        scenario_id=scenario_id,
        tool_id=tool_id,
        severity=severity,
        confidence=confidence,
        title=title,
        explanation=explanation,
        evidence_event_ids=evidence_event_ids,
        evidence=evidence,
        recommended_investigation_focus=recommended_investigation_focus,
    )
