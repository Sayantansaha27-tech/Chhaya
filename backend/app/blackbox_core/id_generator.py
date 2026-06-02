"""Convenience ID generation functions."""

from __future__ import annotations

from backend.app.blackbox_core.id_provider import DeterministicIdProvider, RuntimeIdProvider


def _provider(deterministic: bool) -> RuntimeIdProvider:
    return DeterministicIdProvider() if deterministic else RuntimeIdProvider()


def generate_episode_id(*, deterministic: bool = False) -> str:
    return _provider(deterministic).episode_id()


def generate_event_id(*, deterministic: bool = False) -> str:
    return _provider(deterministic).event_id()


def generate_tool_attempt_id(*, deterministic: bool = False) -> str:
    return _provider(deterministic).tool_attempt_id()


def generate_context_snapshot_id(*, deterministic: bool = False) -> str:
    return _provider(deterministic).context_snapshot_id()


def generate_governance_decision_id(*, deterministic: bool = False) -> str:
    return _provider(deterministic).governance_decision_id()


def generate_risk_signal_id(*, deterministic: bool = False) -> str:
    return _provider(deterministic).risk_signal_id()


def generate_failure_finding_id(*, deterministic: bool = False) -> str:
    return _provider(deterministic).failure_finding_id()


def generate_safety_control_id(*, deterministic: bool = False) -> str:
    return _provider(deterministic).safety_control_id()


def generate_replay_request_id(*, deterministic: bool = False) -> str:
    return _provider(deterministic).replay_request_id()


def generate_package_id(*, deterministic: bool = False) -> str:
    return _provider(deterministic).package_id()
