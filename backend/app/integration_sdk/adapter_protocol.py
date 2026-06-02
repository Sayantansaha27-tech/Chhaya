"""Business system adapter protocol for future integrations."""

from __future__ import annotations

from typing import Protocol

from backend.app.blackbox_core.action_attempt import GenericToolAttempt
from backend.app.blackbox_core.context_capture import ContextSnapshot
from backend.app.integration_sdk.models import BusinessAdapterManifest, GuardrailEvaluationRequest


class BusinessSystemAdapterProtocol(Protocol):
    adapter_id: str
    business_system_id: str

    def get_manifest(self) -> BusinessAdapterManifest:
        ...

    def normalize_tool_attempt(self, raw_event: dict) -> GenericToolAttempt:
        ...

    def build_context_snapshot(self, raw_event: dict) -> ContextSnapshot:
        ...

    def submit_for_evaluation(self, raw_event: dict) -> GuardrailEvaluationRequest:
        ...
