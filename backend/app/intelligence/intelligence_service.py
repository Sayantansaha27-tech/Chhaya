"""Service layer for read-only Gemini intelligence generation."""

from __future__ import annotations

import json
import re
import uuid
from datetime import datetime, timezone
from typing import Any

from backend.app.intelligence.gemini_client import GeminiClient, GeminiGenerationError
from backend.app.intelligence.gemini_config import load_gemini_config, sanitize_gemini_error
from backend.app.intelligence.gemini_prompts import (
    GEMINI_CASE_EXPLANATION_PROMPT_V1,
    build_case_explanation_prompt,
)
from backend.app.intelligence.intelligence_memory_loader import IntelligenceMemoryLoader
from backend.app.intelligence.intelligence_models import (
    IntelligenceArtifact,
    IntelligenceCaseRequest,
    MemoryContextBundle,
)
from backend.app.intelligence.intelligence_safety import validate_structured_output
from backend.app.intelligence.intelligence_storage import IntelligenceArtifactStorage
from backend.app.intelligence.similar_case_retriever import SimilarCaseRetriever


class IntelligenceService:
    def __init__(
        self,
        *,
        memory_loader: IntelligenceMemoryLoader | None = None,
        gemini_client: GeminiClient | None = None,
        storage: IntelligenceArtifactStorage | None = None,
        similar_case_retriever: SimilarCaseRetriever | None = None,
    ) -> None:
        self.memory_loader = memory_loader or IntelligenceMemoryLoader()
        self.gemini_client = gemini_client or GeminiClient()
        self.storage = storage or IntelligenceArtifactStorage()
        if similar_case_retriever is not None:
            self.similar_case_retriever = similar_case_retriever
        else:
            db = getattr(self.memory_loader, "db", None)
            self.similar_case_retriever = SimilarCaseRetriever(db=db) if db is not None else None

    def retrieve_similar_cases(self, request: IntelligenceCaseRequest) -> dict[str, Any]:
        bundle = self.memory_loader.load_case_context(request)
        similar = self._similar_cases(bundle)
        return {
            "business_system_id": bundle.business_system_id,
            "object_type": bundle.object_type,
            "object_id": bundle.object_id,
            "context_missing": bundle.context_missing,
            "similar_case_ids": _similar_ids(similar),
            "similar_cases": similar,
        }

    def generate_case_explanation(self, request: IntelligenceCaseRequest) -> IntelligenceArtifact:
        bundle = self.memory_loader.load_case_context(request)
        gemini_config = load_gemini_config()
        if bundle.context_missing:
            artifact = self._artifact(
                request,
                status="context_missing",
                source_memory_ids=[],
                source_collections=[],
                gemini_model=gemini_config.model,
                context_summary=bundle.context_summary,
                error="No MongoDB agent memory records found for the requested case.",
            )
            return self.storage.save_artifact(artifact)

        similar_cases = self._similar_cases(bundle)
        bundle = bundle.model_copy(update={"similar_cases": similar_cases})
        similar_case_ids = _similar_ids(similar_cases)
        prompt = build_case_explanation_prompt(bundle)
        try:
            response = self.gemini_client.generate_structured_text(prompt)
        except GeminiGenerationError as exc:
            artifact = self._artifact(
                request,
                status="failed",
                source_memory_ids=bundle.source_memory_ids,
                source_collections=bundle.source_collections,
                similar_case_ids=similar_case_ids,
                similar_cases=similar_cases,
                gemini_model=gemini_config.model,
                context_summary=bundle.context_summary,
                error=sanitize_gemini_error(str(exc), gemini_config),
            )
            return self.storage.save_artifact(artifact)

        structured_output, parse_status, parse_warning = parse_gemini_json(response.raw_text)
        warnings: list[str] = []
        if parse_warning:
            warnings.append(parse_warning)
        safety = validate_structured_output(structured_output, bundle, response.raw_text)
        warnings.extend(safety.warnings)
        status = "generated" if not warnings else "generated_with_warnings"
        artifact = self._artifact(
            request,
            status=status,
            source_memory_ids=bundle.source_memory_ids,
            source_collections=bundle.source_collections,
            similar_case_ids=similar_case_ids,
            similar_cases=similar_cases,
            gemini_model=response.model,
            context_summary=bundle.context_summary,
            structured_output=structured_output,
            raw_text_output=response.raw_text,
            parse_status=parse_status,
            warnings=warnings,
        )
        return self.storage.save_artifact(artifact)

    def _similar_cases(self, bundle: MemoryContextBundle) -> list[dict[str, Any]]:
        if self.similar_case_retriever is None or bundle.context_missing:
            return []
        try:
            return self.similar_case_retriever.retrieve(bundle)
        except Exception:  # noqa: BLE001 - retrieval is best-effort enrichment.
            return []

    def summarize_governance_case(self, request: IntelligenceCaseRequest) -> IntelligenceArtifact:
        return self.generate_case_explanation(
            request.model_copy(update={"artifact_type": "governance_summary"})
        )

    def compare_remediation(self, request: IntelligenceCaseRequest) -> IntelligenceArtifact:
        return self.generate_case_explanation(
            request.model_copy(update={"artifact_type": "remediation_comparison"})
        )

    def get_artifact(self, artifact_id: str) -> IntelligenceArtifact | None:
        return self.storage.get_artifact(artifact_id)

    def get_latest_artifact(
        self,
        *,
        business_system_id: str | None = None,
        object_id: str | None = None,
        artifact_type: str | None = None,
    ) -> IntelligenceArtifact | None:
        return self.storage.get_latest_artifact(
            business_system_id=business_system_id,
            object_id=object_id,
            artifact_type=artifact_type,
        )

    def list_artifacts(
        self,
        *,
        business_system_id: str | None = None,
        object_id: str | None = None,
        artifact_type: str | None = None,
    ) -> list[IntelligenceArtifact]:
        return self.storage.list_artifacts(
            business_system_id=business_system_id,
            object_id=object_id,
            artifact_type=artifact_type,
        )

    def _artifact(
        self,
        request: IntelligenceCaseRequest,
        *,
        status: str,
        source_memory_ids: list[str],
        source_collections: list[str],
        gemini_model: str | None,
        context_summary: dict[str, Any],
        similar_case_ids: list[str] | None = None,
        similar_cases: list[dict[str, Any]] | None = None,
        structured_output: dict[str, Any] | None = None,
        raw_text_output: str | None = None,
        parse_status: str | None = None,
        warnings: list[str] | None = None,
        error: str | None = None,
    ) -> IntelligenceArtifact:
        return IntelligenceArtifact(
            artifact_id=_artifact_id(),
            artifact_type=request.artifact_type,
            business_system_id=request.business_system_id,
            object_type=request.object_type,
            object_id=request.object_id,
            source_memory_ids=source_memory_ids,
            source_collections=source_collections,
            similar_case_ids=similar_case_ids or [],
            similar_cases=similar_cases or [],
            gemini_model=gemini_model,
            prompt_version=GEMINI_CASE_EXPLANATION_PROMPT_V1,
            status=status,
            structured_output=structured_output or {},
            raw_text_output=raw_text_output,
            context_summary=context_summary,
            parse_status=parse_status,
            warnings=warnings or [],
            created_at=datetime.now(timezone.utc),
            error=error,
        )


def parse_gemini_json(text: str) -> tuple[dict[str, Any], str, str | None]:
    cleaned = text.strip()
    if cleaned.startswith("```"):
        cleaned = re.sub(r"^```(?:json)?\s*", "", cleaned)
        cleaned = re.sub(r"\s*```$", "", cleaned)
    try:
        parsed = json.loads(cleaned)
        return _dict_or_wrapped(parsed), "parsed", None
    except json.JSONDecodeError:
        match = re.search(r"\{.*\}", cleaned, flags=re.DOTALL)
        if match:
            try:
                parsed = json.loads(match.group(0))
                return _dict_or_wrapped(parsed), "parsed_from_text", None
            except json.JSONDecodeError:
                pass
    return {}, "failed_json_parse", "Gemini response was not valid JSON; raw text was stored."


def _similar_ids(similar_cases: list[dict[str, Any]]) -> list[str]:
    return [str(case["memory_id"]) for case in similar_cases if case.get("memory_id")]


def _dict_or_wrapped(value: Any) -> dict[str, Any]:
    if isinstance(value, dict):
        return value
    return {"value": value}


def _artifact_id() -> str:
    timestamp = datetime.now(timezone.utc).strftime("%Y%m%d%H%M%S")
    return f"INTEL-{timestamp}-{uuid.uuid4().hex[:8].upper()}"
