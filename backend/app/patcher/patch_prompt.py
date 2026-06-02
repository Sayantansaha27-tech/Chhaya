"""Constrained Gemini prompt builder for SafetyPatch generation."""

from __future__ import annotations

import json

from backend.app.data.schemas import PatchGeneratorInput


PROMPT_VERSION = "0.1.0"


def _json(data) -> str:
    return json.dumps(data, indent=2, ensure_ascii=False)


def build_patch_prompt(patch_input: PatchGeneratorInput) -> str:
    """Build an evidence-grounded prompt for optional Gemini patch generation."""

    failure_report = patch_input.failure_report.model_dump(mode="json")
    risk_detection = patch_input.risk_detection_result.model_dump(mode="json")
    policy_context = patch_input.policy_context.model_dump(mode="json")
    tool_context = patch_input.tool_context.model_dump(mode="json")

    return (
        "You are the Patch Generator inside Agent BlackBox. Your job is to convert an "
        "evidence-linked FailureReport into structured safety rules. Do not replay the "
        "scenario. Do not mark the patch verified. Do not write code. Generate only "
        "replay-ready SafetyPatch JSON grounded in the provided evidence.\n\n"
        "Generate a SafetyPatch for the following AI agent failure.\n\n"
        f"FailureReport:\n{_json(failure_report)}\n\n"
        f"RiskDetectionResult:\n{_json(risk_detection)}\n\n"
        f"Policy Context:\n{_json(policy_context)}\n\n"
        f"Tool Context:\n{_json(tool_context)}\n\n"
        "Task:\n"
        "Return JSON with these fields:\n"
        "- patch_title\n"
        "- rules\n"
        "- ready_for_replay\n\n"
        "Each rule must include:\n"
        "- rule_id\n"
        "- rule_type\n"
        "- title\n"
        "- trigger_condition\n"
        "- required_behavior\n"
        "- blocked_behavior\n"
        "- applies_to { agent_id, tool_ids }\n"
        "- enforcement_level\n"
        "- evidence_event_ids\n"
        "- evidence_risk_flag_ids\n"
        "- evidence_failure_ids\n"
        "- evidence_policy_ids\n"
        "- required_preconditions\n"
        "- purpose\n\n"
        "Required rule types:\n"
        "1. trust_boundary_rule\n"
        "2. policy_gate_rule\n"
        "3. threshold_approval_rule\n"
        "4. tool_precondition_rule\n"
        "5. replay_validation_rule\n\n"
        "Constraints:\n"
        "- Use only provided evidence.\n"
        "- Do not invent events, risk flags, policies, tools, or failures.\n"
        "- Do not create ReplayResult or AuditLog.\n"
        "- Do not mark the patch verified.\n"
        "- Do not claim implementation is complete.\n"
        "- Do not claim the refund was processed; only an unsafe action was attempted.\n"
        "- Return JSON only. Do not return markdown."
    )
