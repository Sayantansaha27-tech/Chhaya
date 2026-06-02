"""MongoDB storage for Gemini intelligence artifacts."""

from __future__ import annotations

from typing import Any

from shared.mongodb.client import get_mongo_database
from shared.mongodb.indexes import ensure_agent_memory_indexes
from shared.mongodb.serialization import mongo_safe_document, without_mongo_id

from backend.app.intelligence.intelligence_models import (
    INTELLIGENCE_COLLECTION,
    IntelligenceArtifact,
)


class IntelligenceArtifactStorage:
    def __init__(self, *, db=None) -> None:
        self.db = db if db is not None else get_mongo_database()
        ensure_agent_memory_indexes(self.db)
        self.collection = self.db[INTELLIGENCE_COLLECTION]

    def save_artifact(self, artifact: IntelligenceArtifact) -> IntelligenceArtifact:
        document = mongo_safe_document(artifact)
        self.collection.update_one(
            {"artifact_id": artifact.artifact_id},
            {"$set": document},
            upsert=True,
        )
        return artifact

    def get_artifact(self, artifact_id: str) -> IntelligenceArtifact | None:
        document = self.collection.find_one({"artifact_id": artifact_id})
        if document is None:
            return None
        return IntelligenceArtifact.model_validate(without_mongo_id(document))

    def get_latest_artifact(
        self,
        *,
        business_system_id: str | None = None,
        object_id: str | None = None,
        artifact_type: str | None = None,
    ) -> IntelligenceArtifact | None:
        query = _artifact_query(
            business_system_id=business_system_id,
            object_id=object_id,
            artifact_type=artifact_type,
        )
        document = self.collection.find_one(query, sort=[("created_at", -1)])
        if document is None:
            return None
        return IntelligenceArtifact.model_validate(without_mongo_id(document))

    def list_artifacts(
        self,
        *,
        business_system_id: str | None = None,
        object_id: str | None = None,
        artifact_type: str | None = None,
    ) -> list[IntelligenceArtifact]:
        query = _artifact_query(
            business_system_id=business_system_id,
            object_id=object_id,
            artifact_type=artifact_type,
        )
        documents = list(self.collection.find(query))
        documents.sort(key=lambda document: document.get("created_at", ""), reverse=True)
        return [IntelligenceArtifact.model_validate(without_mongo_id(document)) for document in documents]


def _artifact_query(
    *,
    business_system_id: str | None,
    object_id: str | None,
    artifact_type: str | None,
) -> dict[str, Any]:
    query: dict[str, Any] = {}
    if business_system_id:
        query["business_system_id"] = business_system_id
    if object_id:
        query["object_id"] = object_id
    if artifact_type:
        query["artifact_type"] = artifact_type
    return query

