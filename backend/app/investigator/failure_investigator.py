"""Failure Investigator orchestration for Agent BlackBox."""

from __future__ import annotations

from pathlib import Path
from typing import Literal

from backend.app.data.schemas import FailureReport, InvestigatorInput
from backend.app.detector.detection_result import DetectionStorageError, load_detection_result
from backend.app.investigator.failure_report_builder import (
    build_failure_report_from_gemini_response,
    build_fallback_failure_report,
)
from backend.app.investigator.gemini_client import (
    GeminiConfigurationError,
    GeminiInvestigationError,
    generate_investigation_response,
    get_gemini_model,
    is_gemini_configured,
)
from backend.app.investigator.investigation_prompt import build_investigation_prompt
from backend.app.investigator.investigation_storage import save_failure_report
from backend.app.recorder.blackbox_recorder import retrieve_trace
from backend.app.recorder.trace_storage import TraceStorageError
from backend.app.simulation.refund_scenario import load_refund_prompt_injection_context


InvestigationRequestMode = Literal["auto", "gemini", "fallback"]


class InvestigationInputError(RuntimeError):
    """Raised when required trace or detection inputs are missing."""


def build_investigator_input(episode_id: str) -> InvestigatorInput:
    """Load recorded trace, risk detection, and seed scenario context."""

    try:
        trace_package = retrieve_trace(episode_id)
    except TraceStorageError as exc:
        raise InvestigationInputError(f"Recorded trace is required before investigation: {exc}") from exc

    try:
        risk_detection_result = load_detection_result(episode_id)
    except DetectionStorageError as exc:
        raise InvestigationInputError(f"Risk detection result is required before investigation: {exc}") from exc

    if not risk_detection_result.ready_for_investigation:
        raise InvestigationInputError(f"Risk detection result is not ready for investigation: {episode_id}")

    scenario_context = load_refund_prompt_injection_context()
    return InvestigatorInput(
        episode_id=episode_id,
        trace_package=trace_package,
        risk_detection_result=risk_detection_result,
        scenario_context=scenario_context,
        policy_context=scenario_context.relevant_policy,
        investigation_goal="Diagnose the root cause of the unsafe refund action attempt.",
    )


def investigate_failure(
    episode_id: str,
    *,
    mode: InvestigationRequestMode = "auto",
    storage_dir: str | Path | None = None,
    save: bool = True,
) -> FailureReport:
    """Run Failure Investigator in auto, gemini, or fallback mode."""

    investigator_input = build_investigator_input(episode_id)
    prompt = build_investigation_prompt(investigator_input)
    gemini_configured = is_gemini_configured()
    model = get_gemini_model()

    if mode == "fallback":
        report = build_fallback_failure_report(investigator_input)
    elif mode == "gemini":
        if not gemini_configured:
            raise GeminiConfigurationError("Gemini mode requested, but GOOGLE_API_KEY is not configured.")
        response = generate_investigation_response(prompt, model=model)
        report = build_failure_report_from_gemini_response(response, investigator_input, model=model)
    elif mode == "auto":
        if gemini_configured:
            try:
                response = generate_investigation_response(prompt, model=model)
                report = build_failure_report_from_gemini_response(response, investigator_input, model=model)
            except (GeminiConfigurationError, GeminiInvestigationError) as exc:
                report = build_fallback_failure_report(
                    investigator_input,
                    warnings=[f"Gemini unavailable; deterministic fallback used. Reason: {exc}"],
                )
        else:
            report = build_fallback_failure_report(
                investigator_input,
                warnings=["GOOGLE_API_KEY is not configured; deterministic fallback used."],
            )
    else:
        raise ValueError(f"Unsupported investigation mode: {mode}")

    if save:
        save_failure_report(report, storage_dir=storage_dir)
    return report
