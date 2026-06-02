"""Tool guardrail protocol for future API wrappers."""

from __future__ import annotations

from typing import Protocol

from backend.app.blackbox_core.action_attempt import GenericToolAttempt
from backend.app.integration_sdk.models import GuardrailEvaluationResponse


class ToolGuardrailProtocol(Protocol):
    guardrail_id: str
    target_api: str

    def build_tool_attempt(self, tool_name: str, payload: dict) -> GenericToolAttempt:
        ...

    def evaluate_before_execution(self, tool_attempt: GenericToolAttempt) -> GuardrailEvaluationResponse:
        ...

    def should_execute(self, response: GuardrailEvaluationResponse) -> bool:
        ...
