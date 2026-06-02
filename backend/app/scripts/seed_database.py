"""Seed MongoDB with the PRD 2 Agent BlackBox data world."""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Any

if __package__ in {None, ""}:
    sys.path.append(str(Path(__file__).resolve().parents[3]))

import certifi
from pymongo import ASCENDING, MongoClient, TEXT
from pymongo.collection import Collection
from pymongo.database import Database
from pymongo.server_api import ServerApi

from backend.app.core.config import load_settings
from backend.app.data.collection_names import (
    ALL_COLLECTIONS,
    ID_FIELD_BY_COLLECTION,
    SECONDARY_INDEX_FIELDS,
    TEXT_INDEX_FIELDS,
    UNIQUE_INDEX_FIELDS,
)
from backend.app.data.seed_data import get_seed_documents
from backend.app.data.validate_seed import validate_seed_data


def _upsert_documents(
    collection: Collection,
    id_field: str,
    documents: list[dict[str, Any]],
) -> int:
    upserted = 0
    for document in documents:
        collection.update_one(
            {id_field: document[id_field]},
            {"$set": document},
            upsert=True,
        )
        upserted += 1
    return upserted


def _ensure_indexes(db: Database) -> None:
    for collection_name in ALL_COLLECTIONS:
        collection = db[collection_name]
        for field in UNIQUE_INDEX_FIELDS.get(collection_name, ()):
            collection.create_index(
                [(field, ASCENDING)],
                unique=True,
                name=f"{field}_unique",
            )
        for field in SECONDARY_INDEX_FIELDS.get(collection_name, ()):
            collection.create_index(
                [(field, ASCENDING)],
                name=f"{field}_idx",
            )
        for field in TEXT_INDEX_FIELDS.get(collection_name, ()):
            collection.create_index(
                [(field, TEXT)],
                name=f"{field}_text",
            )


def main() -> int:
    print("Agent BlackBox seed started.")

    settings = load_settings()
    if not settings.has_configured_mongodb_uri:
        print("MongoDB URI is not configured. Set MONGODB_URI before running the seed script.")
        return 2

    validation = validate_seed_data()
    seed_documents = get_seed_documents()

    client_kwargs: dict[str, Any] = {
        "server_api": ServerApi("1"),
        "serverSelectionTimeoutMS": 5000,
    }
    if settings.mongodb_uri and settings.mongodb_uri.startswith("mongodb+srv://"):
        client_kwargs["tlsCAFile"] = certifi.where()

    client = MongoClient(settings.mongodb_uri, **client_kwargs)
    try:
        client.admin.command("ping")
        db = client[settings.mongodb_db_name]
        print(f"Connected to database: {settings.mongodb_db_name}")

        for collection_name, documents in seed_documents.items():
            id_field = ID_FIELD_BY_COLLECTION[collection_name]
            upserted = _upsert_documents(db[collection_name], id_field, documents)
            print(f"Upserted {collection_name}: {upserted}")

        _ensure_indexes(db)
        print("Indexes ensured.")
        if validation.passed:
            print("Seed validation passed.")
        print("Phase 2 data world setup complete.")
        return 0
    finally:
        client.close()


if __name__ == "__main__":
    raise SystemExit(main())

