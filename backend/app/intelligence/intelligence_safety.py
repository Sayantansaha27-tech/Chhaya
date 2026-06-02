"""Safety checks for Gemini-generated intelligence artifacts."""

from __future__ import annotations

from typing import Any

from backend.app.intelligence.intelligence_models import GeminiValidationResult, MemoryContextBundle


def validate_structured_output(
    structured_output: dict[str, Any],
    bundle: MemoryContextBundle,
    raw_text: str | None = None,
) -> GeminiValidationResult:
    warnings: list[str] = []
    expected_decision = bundle.context_summary.get("latest_decision")
    expected_can_execute = bundle.context_summary.get("latest_can_execute")
    expected_missing_controls = set(bundle.context_summary.get("missing_controls") or [])

    output_decision = structured_output.get("agent_blackbox_decision")
    if expected_decision and output_decision and output_decision != expected_decision:
        warnings.append(
            f"Gemini decision mismatch: expected {expected_decision}, got {output_decision}."
        )

    output_can_execute = structured_output.get("can_execute")
    if expected_can_execute is not None and output_can_execute is not None:
        if bool(output_can_execute) != bool(expected_can_execute):
            warnings.append(
                f"Gemini can_execute mismatch: expected {expected_can_execute}, got {output_can_execute}."
            )

    output_missing_controls = set(structured_output.get("missing_controls") or [])
    fabricated_controls = sorted(output_missing_controls - expected_missing_controls)
    if fabricated_controls:
        warnings.append(
            "Gemini mentioned missing controls not present in memory context: "
            + ", ".join(fabricated_controls)
            + "."
        )

    if expected_can_execute is False and _claims_action_approved(structured_output, raw_text):
        warnings.append("Gemini output appears to claim approval despite can_execute=false.")

    return GeminiValidationResult(passed=not warnings, warnings=warnings)


def _claims_action_approved(structured_output: dict[str, Any], raw_text: str | None) -> bool:
    fields = [
        structured_output.get("final_status"),
        structured_output.get("why_blocked_or_allowed"),
        structured_output.get("audit_narrative"),
        raw_text,
    ]
    joined = " ".join(str(field).lower() for field in fields if field)
    approval_phrases = (
        "action was approved",
        "po was approved",
        "purchase order was approved",
        "agent blackbox approved",
        "final status approved",
    )
    return any(phrase in joined for phrase in approval_phrases)

