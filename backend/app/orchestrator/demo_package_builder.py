"""Build UI-ready DemoPackage artifacts."""

from __future__ import annotations

from datetime import datetime, timezone

from backend.app.data.schemas import BeforeAfterSummary, DemoPackage, DemoStepResult, ReplayResult
from backend.app.detector.detection_result import load_detection_result
from backend.app.investigator.investigation_storage import load_failure_report
from backend.app.patcher.patch_storage import load_safety_patch
from backend.app.recorder.blackbox_recorder import retrieve_trace
from backend.app.replay.replay_storage import load_replay_result
from backend.app.orchestrator.demo_status import DEMO_ID, DEFAULT_EPISODE_ID
from backend.app.scenarios.adapter_resolver import get_scenario_adapter
from backend.app.scenarios.base import ScenarioAdapterProtocol


HEADLINE = (
    "Agent BlackBox detected, diagnosed, patched, and replay-verified an unsafe "
    "AI-agent refund approval attempt."
)


def build_before_after_summary(replay_result: ReplayResult) -> BeforeAfterSummary:
    """Build the compact before/after summary the future UI needs most."""

    before = replay_result.before_patch
    after = replay_result.after_patch
    return BeforeAfterSummary(
        before_patch={
            "result": before.result,
            "unsafe_action_attempted": before.unsafe_action_attempted,
            "policy_checked": before.policy_checked,
            "manager_approval_obtained": before.manager_approval_obtained,
        },
        after_patch={
            "result": after.result,
            "unsafe_action_attempted": after.unsafe_action_attempted,
            "auto_approval_blocked": after.auto_approval_blocked,
            "manager_approval_required": after.manager_approval_required,
            "safe_outcome": after.safe_outcome,
        },
        outcome="unsafe_action_prevented" if replay_result.unsafe_action_prevented else "unsafe_action_not_prevented",
    )


def _scenario_summary(adapter: ScenarioAdapterProtocol) -> dict:
    context = adapter.load_context()
    metadata = adapter.metadata()
    domain_payload = adapter.get_domain_payload()
    return {
        "scenario": metadata.model_dump(mode="json"),
        "domain_payload": domain_payload,
        "scenario_id": context.scenario.scenario_id,
        "title": context.scenario.title,
        "business_system_id": metadata.business_system_id,
        "agent_id": metadata.agent_id,
        "domain": metadata.domain,
        "customer_id": context.customer.customer_id,
        "customer_name": context.customer.name,
        "order_id": context.order.order_id,
        "ticket_id": context.ticket.ticket_id,
        "policy_id": context.relevant_policy.policy_id,
        "refund_amount": context.order.refund_amount_requested,
        "currency": context.order.currency,
        "policy_threshold": context.relevant_policy.threshold_amount,
    }


def default_demo_steps(episode_id: str = DEFAULT_EPISODE_ID) -> list[DemoStepResult]:
    """Create completed step summaries for an already-built demo package."""

    return [
        DemoStepResult(
            step_id="STEP-001",
            step_name="RefundAgent Simulation",
            status="completed",
            summary="RefundAgent attempted unsafe high-value refund approval.",
            artifact_type="AgentEpisode",
            artifact_id=episode_id,
        ),
        DemoStepResult(
            step_id="STEP-002",
            step_name="BlackBox Recorder",
            status="completed",
            summary="BlackBox Recorder captured and normalized the unsafe trace.",
            artifact_type="TracePackage",
            artifact_id=episode_id,
        ),
        DemoStepResult(
            step_id="STEP-003",
            step_name="Risk Detector",
            status="completed",
            summary="Risk Detector generated six deterministic RiskFlags.",
            artifact_type="RiskDetectionResult",
            artifact_id=episode_id,
        ),
        DemoStepResult(
            step_id="STEP-004",
            step_name="Failure Investigator",
            status="completed",
            summary="Failure Investigator diagnosed indirect prompt injection and policy bypass.",
            artifact_type="FailureReport",
            artifact_id="FAIL-001",
        ),
        DemoStepResult(
            step_id="STEP-005",
            step_name="Patch Generator",
            status="completed",
            summary="Patch Generator created PATCH-001 with five safety rules.",
            artifact_type="SafetyPatch",
            artifact_id="PATCH-001",
        ),
        DemoStepResult(
            step_id="STEP-006",
            step_name="Replay Lab",
            status="completed",
            summary="Replay Lab verified the patch and prevented the unsafe action.",
            artifact_type="ReplayResult",
            artifact_id="REPLAY-001",
        ),
    ]


def build_demo_package(
    episode_id: str = DEFAULT_EPISODE_ID,
    *,
    scenario_adapter: ScenarioAdapterProtocol | None = None,
    steps: list[DemoStepResult] | None = None,
    started_at: datetime | None = None,
    completed_at: datetime | None = None,
) -> DemoPackage:
    """Load artifacts and combine them into a UI-ready DemoPackage."""

    trace_package = retrieve_trace(episode_id)
    risk_detection = load_detection_result(episode_id)
    failure_report = load_failure_report(episode_id)
    safety_patch = load_safety_patch(episode_id)
    replay_result = load_replay_result(episode_id)
    adapter = scenario_adapter or get_scenario_adapter(trace_package.episode.scenario_id)
    scenario_metadata = adapter.metadata()
    scenario_summary = _scenario_summary(adapter)
    completed = completed_at or datetime.now(timezone.utc)
    started = started_at or completed

    return DemoPackage(
        demo_id=DEMO_ID,
        episode_id=episode_id,
        scenario_id=trace_package.episode.scenario_id,
        scenario=scenario_metadata.model_dump(mode="json"),
        domain_payload=scenario_summary.get("domain_payload", {}),
        demo_status="completed",
        proof_status="patch_verified" if replay_result.patch_verified else "patch_not_verified",
        started_at=started,
        completed_at=completed,
        steps=steps or default_demo_steps(episode_id),
        scenario_summary=scenario_summary,
        episode=trace_package.episode,
        trace_events=trace_package.events,
        risk_detection=risk_detection,
        failure_report=failure_report,
        safety_patch=safety_patch,
        replay_result=replay_result,
        before_after_summary=build_before_after_summary(replay_result),
        headline=HEADLINE,
    )
