"""Build guardrail evaluation requests."""

from __future__ import annotations

from backend.app.blackbox_core.action_attempt import GenericToolAttempt
from backend.app.blackbox_core.context_capture import ContextSnapshot
from backend.app.integration_sdk.models import GuardrailEvaluationRequest, IntegrationMode


def build_default_context_snapshot(tool_attempt: GenericToolAttempt) -> ContextSnapshot:
    return ContextSnapshot(
        context_snapshot_id="CTX-0002",
        episode_id=tool_attempt.episode_id,
        agent_id=tool_attempt.agent_id,
        source_type="external_input",
        trust_level="untrusted",
        objects=[],
        summary="External system submitted an attempted high-risk action.",
    )


def build_guardrail_request(
    *,
    integration_id: str,
    tool_attempt: GenericToolAttempt,
    context_snapshot: ContextSnapshot | None = None,
    request_id: str = "GREQ-0001",
    integration_mode: IntegrationMode = "tool_guardrail",
) -> GuardrailEvaluationRequest:
    return GuardrailEvaluationRequest(
        request_id=request_id,
        integration_id=integration_id,
        integration_mode=integration_mode,
        agent={"agent_id": tool_attempt.agent_id},
        tool_attempt=tool_attempt,
        context_snapshot=context_snapshot or build_default_context_snapshot(tool_attempt),
    )
