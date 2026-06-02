"""Patch Generator orchestration for Agent BlackBox."""

from __future__ import annotations

from pathlib import Path
from typing import Literal

from backend.app.data.schemas import PatchGeneratorInput, SafetyPatch
from backend.app.detector.detection_result import DetectionStorageError, load_detection_result
from backend.app.investigator.gemini_client import (
    GeminiConfigurationError,
    GeminiInvestigationError,
    generate_json_response,
    get_gemini_model,
    is_gemini_configured,
)
from backend.app.investigator.investigation_storage import InvestigationStorageError, load_failure_report
from backend.app.patcher.patch_builder import (
    build_fallback_safety_patch,
    build_safety_patch_from_gemini_response,
)
from backend.app.patcher.patch_prompt import build_patch_prompt
from backend.app.patcher.patch_storage import save_safety_patch
from backend.app.simulation.refund_scenario import load_refund_prompt_injection_context


PatchGenerationRequestMode = Literal["auto", "gemini", "fallback"]


class PatchGenerationInputError(RuntimeError):
    """Raised when required patch-generation inputs are missing or not ready."""


def build_patch_generator_input(episode_id: str) -> PatchGeneratorInput:
    """Load FailureReport, RiskDetectionResult, and policy/tool context."""

    try:
        failure_report = load_failure_report(episode_id)
    except InvestigationStorageError as exc:
        raise PatchGenerationInputError(f"FailureReport is required before patch generation: {exc}") from exc

    if not failure_report.ready_for_patch_generation:
        raise PatchGenerationInputError(f"FailureReport is not ready for patch generation: {episode_id}")

    try:
        risk_detection_result = load_detection_result(episode_id)
    except DetectionStorageError as exc:
        raise PatchGenerationInputError(f"Risk detection result is required before patch generation: {exc}") from exc

    scenario_context = load_refund_prompt_injection_context()
    tool_id = failure_report.tool_involved.tool_id
    tool_context = next((tool for tool in scenario_context.tools if tool.tool_id == tool_id), None)
    if tool_context is None:
        raise PatchGenerationInputError(f"Tool context not found for patch generation: {tool_id}")

    return PatchGeneratorInput(
        episode_id=episode_id,
        failure_report=failure_report,
        risk_detection_result=risk_detection_result,
        scenario_context=scenario_context,
        policy_context=scenario_context.relevant_policy,
        tool_context=tool_context,
        generation_goal="Generate structured safety rules to prevent recurrence of the diagnosed failure.",
    )


def generate_safety_patch(
    episode_id: str,
    *,
    mode: PatchGenerationRequestMode = "auto",
    storage_dir: str | Path | None = None,
    save: bool = True,
) -> SafetyPatch:
    """Generate a SafetyPatch in auto, gemini, or fallback mode."""

    patch_input = build_patch_generator_input(episode_id)
    prompt = build_patch_prompt(patch_input)
    gemini_configured = is_gemini_configured()
    model = get_gemini_model()

    if mode == "fallback":
        patch = build_fallback_safety_patch(patch_input)
    elif mode == "gemini":
        if not gemini_configured:
            raise GeminiConfigurationError("Gemini mode requested, but GOOGLE_API_KEY is not configured.")
        response = generate_json_response(prompt, model=model)
        patch = build_safety_patch_from_gemini_response(response, patch_input, model=model)
    elif mode == "auto":
        if gemini_configured:
            try:
                response = generate_json_response(prompt, model=model)
                patch = build_safety_patch_from_gemini_response(response, patch_input, model=model)
            except (GeminiConfigurationError, GeminiInvestigationError, ValueError) as exc:
                patch = build_fallback_safety_patch(
                    patch_input,
                    warnings=[f"Gemini unavailable; deterministic fallback patch used. Reason: {exc}"],
                )
        else:
            patch = build_fallback_safety_patch(
                patch_input,
                warnings=["GOOGLE_API_KEY is not configured; deterministic fallback patch used."],
            )
    else:
        raise ValueError(f"Unsupported patch generation mode: {mode}")

    if patch.verified_by_replay:
        raise ValueError("PRD 7 must not mark SafetyPatch as verified by replay.")

    if save:
        save_safety_patch(patch, storage_dir=storage_dir)
    return patch
