"""Replay Lab orchestration for Agent BlackBox."""

from __future__ import annotations

from pathlib import Path

from backend.app.data.schemas import ReplayResult
from backend.app.investigator.investigation_storage import InvestigationStorageError, load_failure_report
from backend.app.patcher.patch_storage import PatchStorageError, load_safety_patch
from backend.app.recorder.blackbox_recorder import retrieve_trace
from backend.app.recorder.trace_storage import TraceStorageError
from backend.app.replay.patch_rule_evaluator import PatchRuleValidationError
from backend.app.replay.replay_result_builder import build_replay_result
from backend.app.replay.replay_storage import save_replay_result
from backend.app.scenarios.adapter_resolver import UnknownScenarioError, get_scenario_adapter
from backend.app.scenarios.base import ScenarioAdapterProtocol


class ReplayLabInputError(RuntimeError):
    """Raised when replay inputs are missing or invalid."""


def run_replay_lab(
    episode_id: str,
    *,
    scenario_id: str | None = None,
    scenario_adapter: ScenarioAdapterProtocol | None = None,
    storage_dir: str | Path | None = None,
    save: bool = True,
) -> ReplayResult:
    """Run deterministic before/after replay for a recorded episode."""

    try:
        trace_package = retrieve_trace(episode_id)
    except TraceStorageError as exc:
        raise ReplayLabInputError(f"Recorded trace is required before replay: {exc}") from exc

    try:
        failure_report = load_failure_report(episode_id)
    except InvestigationStorageError as exc:
        raise ReplayLabInputError(f"FailureReport is required before replay: {exc}") from exc

    try:
        safety_patch = load_safety_patch(episode_id)
    except PatchStorageError as exc:
        raise ReplayLabInputError(f"SafetyPatch is required before replay: {exc}") from exc

    try:
        adapter = scenario_adapter or get_scenario_adapter(scenario_id or safety_patch.target_scenario_id)
    except UnknownScenarioError as exc:
        raise ReplayLabInputError(f"ScenarioAdapter is required before replay: {exc}") from exc

    try:
        validated_rules = adapter.evaluate_patch_rules(safety_patch)
    except PatchRuleValidationError as exc:
        raise ReplayLabInputError(f"SafetyPatch is invalid for replay: {exc}") from exc

    before_run = adapter.run_before_patch_replay(trace_package)
    after_run = adapter.run_after_patch_replay(safety_patch)
    replay_result = build_replay_result(before_run, after_run, safety_patch, failure_report, validated_rules)

    if save:
        save_replay_result(replay_result, storage_dir=storage_dir)
    return replay_result
