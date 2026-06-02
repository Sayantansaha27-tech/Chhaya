"""Models for Gemini intelligence artifacts and memory bundles."""

from __future__ import annotations

import os
from datetime import datetime, timezone
from typing import Any

from pydantic import BaseModel, Field


PROMPT_VERSION_CASE_EXPLANATION = "gemini_case_explanation.v1"
INTELLIGENCE_COLLECTION = "agent_memory_intelligence_artifacts"


def default_business_system_id() -> str:
    return os.getenv("INTELLIGENCE_DEFAULT_BUSINESS_SYSTEM_ID", "procurementops")


class IntelligenceCaseRequest(BaseModel):
    business_system_id: str = Field(default_factory=default_business_system_id)
    object_type: str = "purchase_requisition"
    object_id: str
    artifact_type: str = "case_explanation"
    include_raw_context: bool = False


class MemoryContextBundle(BaseModel):
    business_system_id: str
    object_type: str
    object_id: str
    source_memory_ids: list[str] = Field(default_factory=list)
    source_collections: list[str] = Field(default_factory=list)
    memory_documents: dict[str, list[dict[str, Any]]] = Field(default_factory=dict)
    supporting_documents: dict[str, list[dict[str, Any]]] = Field(default_factory=dict)
    similar_cases: list[dict[str, Any]] = Field(default_factory=list)
    context_summary: dict[str, Any] = Field(default_factory=dict)
    context_missing: bool = False


class GeminiStructuredExplanation(BaseModel):
    case_summary: str | None = None
    action_attempted: str | None = None
    agent_blackbox_decision: str | None = None
    can_execute: bool | None = None
    why_blocked_or_allowed: str | None = None
    missing_controls: list[str] = Field(default_factory=list)
    risk_signals: list[str] = Field(default_factory=list)
    remediation_summary: str | None = None
    before_after_comparison: dict[str, Any] = Field(default_factory=dict)
    final_status: str | None = None
    operator_next_steps: list[str] = Field(default_factory=list)
    audit_narrative: str | None = None
    confidence_notes: str | None = None
    facts_used: list[str] = Field(default_factory=list)
    interpretations: list[str] = Field(default_factory=list)


class GeminiCallResult(BaseModel):
    model: str
    raw_text: str
    response_metadata: dict[str, Any] = Field(default_factory=dict)


class GeminiValidationResult(BaseModel):
    passed: bool
    warnings: list[str] = Field(default_factory=list)


class IntelligenceArtifact(BaseModel):
    artifact_id: str
    artifact_type: str
    business_system_id: str
    object_type: str
    object_id: str
    source_memory_ids: list[str] = Field(default_factory=list)
    source_collections: list[str] = Field(default_factory=list)
    similar_case_ids: list[str] = Field(default_factory=list)
    similar_cases: list[dict[str, Any]] = Field(default_factory=list)
    gemini_model: str | None = None
    prompt_version: str = PROMPT_VERSION_CASE_EXPLANATION
    status: str
    structured_output: dict[str, Any] = Field(default_factory=dict)
    raw_text_output: str | None = None
    context_summary: dict[str, Any] = Field(default_factory=dict)
    parse_status: str | None = None
    warnings: list[str] = Field(default_factory=list)
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    error: str | None = None


class IntelligenceArtifactResponse(IntelligenceArtifact):
    pass


class IntelligenceArtifactListResponse(BaseModel):
    count: int
    items: list[IntelligenceArtifactResponse]

