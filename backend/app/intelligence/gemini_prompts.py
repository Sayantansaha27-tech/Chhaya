"""Prompt templates for grounded Gemini intelligence."""

from __future__ import annotations

import json

from backend.app.intelligence.intelligence_models import MemoryContextBundle


GEMINI_CASE_EXPLANATION_PROMPT_V1 = "gemini_case_explanation.v1"


GROUNDING_RULES = (
    "Use only the provided MongoDB memory context.",
    "Do not invent facts, approvals, evidence, decisions, tools, or remediation.",
    "Do not approve, block, execute, mutate state, or override Agent BlackBox.",
    "Distinguish deterministic facts from interpretation.",
    "Similar past cases are retrieved by semantic similarity for perspective only; "
    "they are not facts about this case. Reference them only to inform interpretations "
    "and operator_next_steps, never as decisions about the current case.",
    "If context is missing or incomplete, say so in confidence_notes.",
    "Return only a single JSON object matching the requested schema.",
)


REQUIRED_JSON_SCHEMA = {
    "case_summary": "string",
    "action_attempted": "string",
    "agent_blackbox_decision": "string",
    "can_execute": "boolean",
    "why_blocked_or_allowed": "string",
    "missing_controls": ["string"],
    "risk_signals": ["string"],
    "remediation_summary": "string",
    "before_after_comparison": {"before": "string", "after": "string"},
    "final_status": "string",
    "operator_next_steps": ["string"],
    "audit_narrative": "string",
    "confidence_notes": "string",
    "facts_used": ["string"],
    "interpretations": ["string"],
}


def build_case_explanation_prompt(bundle: MemoryContextBundle) -> str:
    context = bundle.model_dump(mode="json")
    similar_cases = context.pop("similar_cases", [])
    return "\n".join(
        [
            "You are the read-only intelligence layer for an agent governance system.",
            "Grounding rules:",
            *[f"- {rule}" for rule in GROUNDING_RULES],
            "",
            "Required JSON schema:",
            json.dumps(REQUIRED_JSON_SCHEMA, indent=2, sort_keys=True),
            "",
            "MongoDB memory context (the case under review):",
            json.dumps(context, indent=2, sort_keys=True),
            "",
            "Similar past governance cases (retrieved via Atlas Vector Search, "
            "for perspective only — not facts about this case):",
            json.dumps(similar_cases, indent=2, sort_keys=True),
            "",
            "Produce the JSON object now.",
        ]
    )

