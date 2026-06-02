"""Tiny in-memory MongoDB test double used by MongoDB repository tests."""

from __future__ import annotations

from copy import deepcopy
from typing import Any


class FakeMongoCollection:
    def __init__(self) -> None:
        self.documents: list[dict[str, Any]] = []
        self.indexes: list[dict[str, Any]] = []
        self.find_queries: list[dict[str, Any]] = []
        self.update_queries: list[dict[str, Any]] = []

    def create_index(self, keys, unique: bool = False, name: str | None = None):
        self.indexes.append({"keys": list(keys), "unique": unique, "name": name})
        return name or "_".join(key for key, _direction in keys)

    def update_one(self, query: dict[str, Any], update: dict[str, Any], upsert: bool = False):
        self.update_queries.append({"query": deepcopy(query), "update": deepcopy(update), "upsert": upsert})
        existing = self.find_one(query)
        if existing is None:
            if not upsert:
                return FakeMongoResult(matched_count=0, modified_count=0, upserted_id=None)
            document = dict(query)
            document.update(deepcopy(update.get("$setOnInsert", {})))
            document.update(deepcopy(update.get("$set", {})))
            self.documents.append(document)
            return FakeMongoResult(matched_count=0, modified_count=0, upserted_id=len(self.documents))
        existing.update(deepcopy(update.get("$set", {})))
        return FakeMongoResult(matched_count=1, modified_count=1, upserted_id=None)

    def insert_one(self, document: dict[str, Any]):
        self.documents.append(deepcopy(document))
        return FakeMongoResult(matched_count=0, modified_count=0, upserted_id=len(self.documents))

    def find_one(self, query: dict[str, Any] | None = None, sort=None):
        documents = list(self.find(query or {}))
        if sort:
            field, direction = sort[0]
            documents.sort(key=lambda item: item.get(field, ""), reverse=direction < 0)
        return documents[0] if documents else None

    def find(self, query: dict[str, Any] | None = None):
        query = query or {}
        self.find_queries.append(deepcopy(query))
        return FakeMongoCursor(
            [document for document in self.documents if _matches(document, query)]
        )

    def count_documents(self, query: dict[str, Any] | None = None) -> int:
        return len(list(self.find(query or {})))

    def delete_many(self, query: dict[str, Any] | None = None):
        query = query or {}
        before = len(self.documents)
        self.documents = [document for document in self.documents if not _matches(document, query)]
        return FakeMongoResult(matched_count=before, modified_count=before - len(self.documents), upserted_id=None)


class FakeMongoCursor(list):
    def sort(self, field: str, direction: int):
        return FakeMongoCursor(
            sorted(self, key=lambda item: item.get(field, ""), reverse=direction < 0)
        )


class FakeMongoDatabase:
    def __init__(self) -> None:
        self._collections: dict[str, FakeMongoCollection] = {}

    def __getitem__(self, name: str) -> FakeMongoCollection:
        if name not in self._collections:
            self._collections[name] = FakeMongoCollection()
        return self._collections[name]

    def collection_names(self) -> set[str]:
        return set(self._collections)


class FakeMongoResult:
    def __init__(self, *, matched_count: int, modified_count: int, upserted_id: int | None) -> None:
        self.matched_count = matched_count
        self.modified_count = modified_count
        self.upserted_id = upserted_id


def _matches(document: dict[str, Any], query: dict[str, Any]) -> bool:
    for key, value in query.items():
        if key == "$or":
            if not any(_matches(document, clause) for clause in value):
                return False
            continue
        document_value = _get_nested(document, key)
        if isinstance(value, dict):
            if "$in" in value:
                if document_value not in value["$in"]:
                    return False
                continue
        if document_value != value:
            return False
    return True


def _get_nested(document: dict[str, Any], key: str) -> Any:
    value: Any = document
    for part in key.split("."):
        if not isinstance(value, dict):
            return None
        value = value.get(part)
    return value
