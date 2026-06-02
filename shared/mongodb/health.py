"""MongoDB health and collection-count helpers."""

from __future__ import annotations

from typing import Any

from shared.mongodb.client import MongoDBUnavailable, get_mongo_database, ping_database
from shared.mongodb.config import MongoDBConfig, load_mongodb_config
from shared.mongodb.indexes import (
    ABB_COLLECTIONS,
    AGENT_MEMORY_COLLECTIONS,
    PROCUREMENTOPS_COLLECTIONS,
    ensure_agent_blackbox_indexes,
    ensure_agent_memory_indexes,
    ensure_procurementops_indexes,
)

FAST_COLLECTIONS_BY_OWNER = {
    "agent_blackbox": (
        "abb_external_agents",
        "abb_external_tools",
        "abb_external_policies",
        "abb_governance_packages",
        "abb_governance_decisions",
    ),
    "procurementops": (
        "proc_purchase_requisitions",
        "proc_governance_results",
        "proc_readiness_assessments",
        "proc_remediation_plans",
        "proc_agent_activity_events",
        "proc_budget_reservations",
        "agent_memory_action_cases",
        "agent_memory_governance_summaries",
        "agent_memory_intelligence_artifacts",
    ),
    "agent_memory": AGENT_MEMORY_COLLECTIONS,
}


def mongodb_status(
    *,
    owner: str,
    storage_mode: str,
    config: MongoDBConfig | None = None,
    db=None,
    ensure_indexes: bool = True,
    full: bool = False,
) -> dict[str, Any]:
    config = config or load_mongodb_config()
    if not config.enabled:
        return {
            "mongodb_enabled": False,
            "storage_mode": storage_mode,
            "database": config.database,
            "masked_uri": config.masked_uri,
            "connected": False,
            "collections": {},
            "indexes_ready": False,
            "status_mode": "full" if full else "fast",
            "reason": "MONGODB_ENABLED is false",
        }
    if not config.has_configured_uri and db is None:
        return {
            "mongodb_enabled": True,
            "storage_mode": storage_mode,
            "database": config.database,
            "masked_uri": config.masked_uri,
            "connected": False,
            "collections": {},
            "indexes_ready": False,
            "status_mode": "full" if full else "fast",
            "reason": "MONGODB_URI is not configured",
        }

    try:
        resolved_db = db if db is not None else get_mongo_database(config)
        if hasattr(resolved_db, "client"):
            ping_database(resolved_db)
        index_summary = (
            _ensure_indexes(owner, resolved_db, force=full)
            if ensure_indexes
            else {"indexes_ready": True, "cached": True}
        )
        collections = _collections_for_owner(owner, full=full)
        return {
            "mongodb_enabled": True,
            "storage_mode": storage_mode,
            "database": config.database,
            "masked_uri": config.masked_uri,
            "connected": True,
            "collections": _collection_counts(resolved_db, collections),
            "indexes_ready": bool(index_summary.get("indexes_ready", True)),
            "indexes_cached": bool(index_summary.get("cached", False)),
            "status_mode": "full" if full else "fast",
            "count_scope": "all" if full else "selected",
        }
    except (MongoDBUnavailable, Exception) as exc:  # noqa: BLE001 - status endpoint should fail closed.
        return {
            "mongodb_enabled": config.enabled,
            "storage_mode": storage_mode,
            "database": config.database,
            "masked_uri": config.masked_uri,
            "connected": False,
            "collections": {},
            "indexes_ready": False,
            "status_mode": "full" if full else "fast",
            "reason": str(exc),
        }


def _collections_for_owner(owner: str, *, full: bool) -> tuple[str, ...]:
    if not full:
        return FAST_COLLECTIONS_BY_OWNER.get(owner, FAST_COLLECTIONS_BY_OWNER["agent_blackbox"])
    if owner == "agent_blackbox":
        return ABB_COLLECTIONS
    if owner == "procurementops":
        return PROCUREMENTOPS_COLLECTIONS + AGENT_MEMORY_COLLECTIONS
    if owner == "agent_memory":
        return AGENT_MEMORY_COLLECTIONS
    return ABB_COLLECTIONS + PROCUREMENTOPS_COLLECTIONS + AGENT_MEMORY_COLLECTIONS


def _ensure_indexes(owner: str, db, *, force: bool = False) -> dict[str, Any]:
    if owner == "agent_blackbox":
        return ensure_agent_blackbox_indexes(db, force=force)
    if owner == "procurementops":
        proc_summary = ensure_procurementops_indexes(db, force=force)
        memory_summary = ensure_agent_memory_indexes(db, force=force)
        return {
            "indexes_ready": bool(proc_summary.get("indexes_ready", True))
            and bool(memory_summary.get("indexes_ready", True)),
            "cached": bool(proc_summary.get("cached", False)) and bool(memory_summary.get("cached", False)),
        }
    if owner == "agent_memory":
        return ensure_agent_memory_indexes(db, force=force)
    return {"indexes_ready": True, "cached": True}


def _collection_counts(db, collections: tuple[str, ...]) -> dict[str, int]:
    counts: dict[str, int] = {}
    for collection_name in collections:
        try:
            counts[collection_name] = db[collection_name].count_documents({})
        except Exception:  # noqa: BLE001 - health should degrade instead of crashing.
            counts[collection_name] = -1
    return counts
