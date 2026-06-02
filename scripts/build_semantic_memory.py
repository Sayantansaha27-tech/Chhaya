"""Build/refresh semantic agent memory: Atlas vector index + embeddings backfill.

Run after agent memory exists (e.g. after the ProcurementOps E2E flow) to:
  1. ensure the Atlas Vector Search index over agent_memory_action_cases.embedding,
  2. backfill search_text + embedding on any action cases missing them,
  3. run a sample $vectorSearch to prove retrieval returns results.

Usage:
    python3 -m scripts.build_semantic_memory
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from shared.embeddings import embed_text, embedding_provider, load_embedding_config
from shared.mongodb.client import get_mongo_database
from shared.mongodb.config import load_mongodb_config
from shared.mongodb.indexes import (
    AGENT_MEMORY_VECTOR_COLLECTION,
    ensure_agent_memory_vector_index,
)
from shared.mongodb.vector_search import search_similar_cases


def _search_text_from_doc(document: dict) -> str:
    if document.get("search_text"):
        return str(document["search_text"])
    parts = [
        f"Procurement action {document.get('tool_id', 'create_purchase_order')} "
        f"for {document.get('source_object_id')}.",
        f"Governance decision: {document.get('decision')} "
        f"(can_execute={document.get('can_execute')}).",
    ]
    missing = document.get("missing_controls") or []
    if missing:
        parts.append("Missing controls: " + ", ".join(str(item) for item in missing) + ".")
    parts.append(f"Remediation status: {document.get('remediation_status')}.")
    return " ".join(parts)


def main() -> int:
    config = load_mongodb_config()
    if not config.ready:
        print("MongoDB is not enabled/configured. Set MONGODB_ENABLED=true and MONGODB_URI.")
        return 1

    embed_config = load_embedding_config()
    print(f"Embedding provider: {embedding_provider()} | model: {embed_config.model} | dims: {embed_config.dimensions}")

    db = get_mongo_database(config)
    collection = db[AGENT_MEMORY_VECTOR_COLLECTION]

    index_status = ensure_agent_memory_vector_index(db)
    print(f"Vector index: {index_status}")

    total = collection.count_documents({})
    backfilled = 0
    skipped = 0
    for document in collection.find({}):
        if document.get("embedding") and document.get("search_text"):
            continue
        search_text = _search_text_from_doc(document)
        try:
            embedding = embed_text(search_text, allow_fallback=False)
        except Exception as exc:  # noqa: BLE001
            skipped += 1
            collection.update_one(
                {"memory_id": document["memory_id"]},
                {"$set": {"search_text": search_text, "embedding_status": f"skipped:{type(exc).__name__}"}},
            )
            continue
        collection.update_one(
            {"memory_id": document["memory_id"]},
            {"$set": {"search_text": search_text, "embedding": embedding, "embedding_status": "embedded"}},
        )
        backfilled += 1

    embedded_now = collection.count_documents({"embedding": {"$exists": True}})
    print(f"Action cases: {total} total | {backfilled} backfilled | {skipped} skipped | {embedded_now} have embeddings")

    # Sample retrieval (the index may still be building on a fresh cluster).
    sample = collection.find_one({"embedding": {"$exists": True}})
    if sample is None:
        print("No embedded cases yet to sample.")
        return 0
    results = search_similar_cases(
        db,
        sample["embedding"],
        business_system_id=sample.get("business_system_id"),
        limit=3,
    )
    if results:
        print(f"Sample $vectorSearch returned {len(results)} case(s):")
        for case in results:
            print(f"  - {case.get('memory_id')} score={round(case.get('score', 0.0), 4)} decision={case.get('decision')}")
    else:
        print("Sample $vectorSearch returned 0 results — the Atlas index is likely still building (retry in ~30s).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
