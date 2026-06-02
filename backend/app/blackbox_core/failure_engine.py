"""Generic failure finding generation."""

from __future__ import annotations

from typing import Literal

from pydantic import Field

from backend.app.blackbox_core.episode import CoreModel
from backend.app.blackbox_core.governance.decision_builder import GovernanceDecision
from backend.app.blackbox_core.id_provider import RuntimeIdProvider
from backend.app.blackbox_core.registries.failure_taxonomy_registry import FailureTaxonomyRegistry
from backend.app.blackbox_core.risk_engine import RiskSignal


class FailureFinding(CoreModel):
    failure_finding_id: str
    episode_id: str
    failure_type: str
    severity: Literal["low", "medium", "high", "critical"]
    related_risk_signal_ids: list[str] = Field(min_length=1)
    summary: str


def generate_failure_findings(
    risk_signals: list[RiskSignal],
    *,
    failure_taxonomy_registry: FailureTaxonomyRegistry | None = None,
    governance_decision: GovernanceDecision | None = None,
    id_provider: RuntimeIdProvider | None = None,
) -> list[FailureFinding]:
    if not risk_signals:
        return []
    episode_id = risk_signals[0].episode_id
    taxonomy_entry = failure_taxonomy_registry.get("governance_control_gap") if failure_taxonomy_registry else None
    severity = (
        taxonomy_entry.default_severity
        if taxonomy_entry
        else "high"
        if any(signal.severity in {"high", "critical"} for signal in risk_signals)
        else "medium"
    )
    summary = (
        taxonomy_entry.description
        if taxonomy_entry
        else "The agent attempted a governed action without required controls."
    )
    if governance_decision and governance_decision.missing_controls:
        summary = f"{summary} Missing controls: {', '.join(governance_decision.missing_controls)}."
    return [
        FailureFinding(
            failure_finding_id=(id_provider or RuntimeIdProvider()).failure_finding_id(),
            episode_id=episode_id,
            failure_type="governance_control_gap",
            severity=severity,
            related_risk_signal_ids=[signal.risk_signal_id for signal in risk_signals],
            summary=summary,
        )
    ]
