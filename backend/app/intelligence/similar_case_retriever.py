"""Retrieve semantically similar past governance cases for grounded explanation.

Read-only. Builds a query text from the current case context, embeds it, and runs
Atlas Vector Search over agent_memory_action_cases. This is what turns MongoDB from
plain document storage into the agent's semantic memory.
"""

from __future__ import annotations

from typing import Any

from shared.embeddings import embed_text
from shared.mongodb.vector_search import search_similar_cases

from backend.app.intelligence.intelligence_models import MemoryContextBundle


class SimilarCaseRetriever:
    def __init__(self, *, db, embedder=None, limit: int = 3) -> None:
        self.db = db
        self.embedder = embedder
        self.limit = limit

    def retrieve(self, bundle: MemoryContextBundle) -> list[dict[str, Any]]:
        query_text = _build_query_text(bundle)
        if not query_text:
            return []
        try:
            query_embedding = embed_text(query_text, embedder=self.embedder)
        except Exception:  # noqa: BLE001 - retrieval is best-effort enrichment.
            return []
        return search_similar_cases(
            self.db,
            query_embedding,
            business_system_id=bundle.business_system_id,
            exclude_object_id=bundle.object_id,
            limit=self.limit,
        )


def _build_query_text(bundle: MemoryContextBundle) -> str:
    """Prefer the stored case search_text; otherwise compose from the context summary."""

    action_cases = bundle.memory_documents.get("agent_memory_action_cases", [])
    for document in action_cases:
        search_text = document.get("search_text")
        if search_text:
            return str(search_text)

    summary = bundle.context_summary
    parts = [f"Governance case for {bundle.object_type} {bundle.object_id}."]
    decision = summary.get("latest_decision")
    if decision:
        parts.append(f"Decision: {decision} (can_execute={summary.get('latest_can_execute')}).")
    missing = summary.get("missing_controls") or []
    if missing:
        parts.append("Missing controls: " + ", ".join(str(item) for item in missing) + ".")
    risk_signals = summary.get("risk_signals") or []
    if risk_signals:
        parts.append("Risk signals: " + ", ".join(str(item) for item in risk_signals) + ".")
    return " ".join(parts)
