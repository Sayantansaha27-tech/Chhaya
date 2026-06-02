"""Read MongoDB-backed agent memory for Gemini context."""

from __future__ import annotations

from typing import Any

from shared.mongodb.client import get_mongo_database
from shared.mongodb.serialization import without_mongo_id

from backend.app.intelligence.intelligence_models import IntelligenceCaseRequest, MemoryContextBundle


PRIMARY_MEMORY_COLLECTIONS = (
    "agent_memory_action_cases",
    "agent_memory_blocked_actions",
    "agent_memory_remediation_cases",
    "agent_memory_governance_summaries",
)

SUPPORTING_COLLECTIONS = (
    "abb_governance_decisions",
    "abb_evidence_summaries",
    "abb_risk_signals",
)


class IntelligenceMemoryLoader:
    def __init__(self, *, db=None) -> None:
        self.db = db if db is not None else get_mongo_database()

    def load_case_context(self, request: IntelligenceCaseRequest) -> MemoryContextBundle:
        query = {
            "business_system_id": request.business_system_id,
            "source_object_id": request.object_id,
        }
        memory_documents = {
            collection: _documents(self.db[collection].find(query))
            for collection in PRIMARY_MEMORY_COLLECTIONS
        }
        source_memory_ids = _source_memory_ids(memory_documents)
        source_collections = [
            collection for collection, documents in memory_documents.items() if documents
        ]
        supporting_documents = self._load_supporting_documents(memory_documents)
        context_summary = _summarize_context(memory_documents, supporting_documents)
        context_missing = not any(memory_documents.values())
        return MemoryContextBundle(
            business_system_id=request.business_system_id,
            object_type=request.object_type,
            object_id=request.object_id,
            source_memory_ids=source_memory_ids,
            source_collections=source_collections,
            memory_documents=memory_documents,
            supporting_documents=supporting_documents,
            context_summary=context_summary,
            context_missing=context_missing,
        )

    def _load_supporting_documents(
        self,
        memory_documents: dict[str, list[dict[str, Any]]],
    ) -> dict[str, list[dict[str, Any]]]:
        episode_ids = {
            document.get("episode_id")
            for document in memory_documents.get("agent_memory_governance_summaries", [])
            if document.get("episode_id")
        }
        if not episode_ids:
            return {collection: [] for collection in SUPPORTING_COLLECTIONS}
        episode_query = {"episode_id": {"$in": sorted(episode_ids)}}
        supporting: dict[str, list[dict[str, Any]]] = {}
        for collection in SUPPORTING_COLLECTIONS:
            supporting[collection] = _documents(self.db[collection].find(episode_query))
        return supporting


def _documents(cursor) -> list[dict[str, Any]]:
    return [without_mongo_id(document) for document in cursor]


def _source_memory_ids(documents_by_collection: dict[str, list[dict[str, Any]]]) -> list[str]:
    ids: list[str] = []
    for documents in documents_by_collection.values():
        ids.extend(str(document["memory_id"]) for document in documents if document.get("memory_id"))
    return sorted(set(ids))


def _summarize_context(
    memory_documents: dict[str, list[dict[str, Any]]],
    supporting_documents: dict[str, list[dict[str, Any]]],
) -> dict[str, Any]:
    action_cases = memory_documents.get("agent_memory_action_cases", [])
    governance_summaries = memory_documents.get("agent_memory_governance_summaries", [])
    remediation_cases = memory_documents.get("agent_memory_remediation_cases", [])
    latest_action = _latest(action_cases)
    latest_governance = _latest(governance_summaries)
    latest_remediation = _latest(remediation_cases)
    risk_signals = [
        document.get("risk_type") or document.get("risk_category") or document.get("description")
        for document in supporting_documents.get("abb_risk_signals", [])
        if document.get("risk_type") or document.get("risk_category") or document.get("description")
    ]
    return {
        "memory_counts": {
            collection: len(documents) for collection, documents in memory_documents.items()
        },
        "latest_decision": (latest_governance or latest_action or {}).get("decision"),
        "latest_can_execute": (latest_governance or latest_action or {}).get("can_execute"),
        "missing_controls": (latest_governance or latest_action or {}).get("missing_controls", []),
        "remediation_status": (latest_remediation or latest_action or {}).get("status")
        or (latest_action or {}).get("remediation_status"),
        "timeline_summary": (latest_action or {}).get("timeline_summary", []),
        "risk_signals": sorted(set(str(item) for item in risk_signals if item)),
    }


def _latest(documents: list[dict[str, Any]]) -> dict[str, Any] | None:
    if not documents:
        return None
    return sorted(
        documents,
        key=lambda document: document.get("updated_at") or document.get("created_at") or "",
    )[-1]
