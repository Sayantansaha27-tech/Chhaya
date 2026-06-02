"""Replay verification request model."""

from __future__ import annotations

from typing import Literal

from pydantic import Field

from backend.app.blackbox_core.control_engine import SafetyControl
from backend.app.blackbox_core.episode import CoreModel
from backend.app.blackbox_core.id_provider import RuntimeIdProvider


class ReplayVerificationRequest(CoreModel):
    replay_request_id: str
    episode_id: str
    control_ids: list[str] = Field(default_factory=list)
    verification_status: Literal["not_run", "queued", "passed", "failed"]
    requires_business_system_adapter: bool


def build_replay_verification_request(
    episode_id: str,
    safety_controls: list[SafetyControl],
    *,
    id_provider: RuntimeIdProvider | None = None,
) -> ReplayVerificationRequest:
    return ReplayVerificationRequest(
        replay_request_id=(id_provider or RuntimeIdProvider()).replay_request_id(),
        episode_id=episode_id,
        control_ids=[control.control_id for control in safety_controls],
        verification_status="not_run",
        requires_business_system_adapter=True,
    )
