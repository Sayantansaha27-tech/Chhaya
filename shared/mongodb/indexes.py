"""MongoDB collection names and index setup."""

from __future__ import annotations

from threading import RLock
from typing import Any

from shared.embeddings.config import load_embedding_config


AGENT_MEMORY_VECTOR_INDEX_NAME = "agent_memory_vector_index"
AGENT_MEMORY_VECTOR_COLLECTION = "agent_memory_action_cases"


ABB_COLLECTIONS = (
    "abb_external_agents",
    "abb_external_tools",
    "abb_external_policies",
    "abb_tool_attempts",
    "abb_governance_packages",
    "abb_governance_decisions",
    "abb_risk_signals",
    "abb_safety_controls",
    "abb_evidence_summaries",
    "abb_registry_events",
    "abb_audit_events",
)

PROCUREMENTOPS_COLLECTIONS = (
    "proc_vendors",
    "proc_purchase_requests",
    "proc_purchase_requisitions",
    "proc_purchase_orders",
    "proc_budgets",
    "proc_budget_reservations",
    "proc_approvals",
    "proc_policies",
    "proc_evidence_documents",
    "proc_tool_attempts",
    "proc_blocked_actions",
    "proc_governance_results",
    "proc_readiness_assessments",
    "proc_remediation_plans",
    "proc_agent_activity_events",
    "proc_inventory_items",
    "proc_goods_receipts",
    "proc_invoices",
    "proc_rfqs",
    "proc_quotations",
)

AGENT_MEMORY_COLLECTIONS = (
    "agent_memory_action_cases",
    "agent_memory_blocked_actions",
    "agent_memory_remediation_cases",
    "agent_memory_governance_summaries",
    "agent_memory_intelligence_artifacts",
)


_INDEX_OWNERS_READY: set[str] = set()
_INDEX_GUARD_LOCK = RLock()


def reset_index_guard() -> None:
    """Clear process-local index readiness guard; intended for tests/diagnostics."""

    with _INDEX_GUARD_LOCK:
        _INDEX_OWNERS_READY.clear()


def ensure_agent_blackbox_indexes(db, *, force: bool = False) -> dict[str, Any]:
    cached = _index_owner_cached("agent_blackbox", force=force)
    if cached:
        return {"collections": list(ABB_COLLECTIONS), "indexes_ready": True, "cached": True}
    _unique(db, "abb_external_agents", ("source_system_id", "agent_id"))
    _unique(db, "abb_external_tools", ("source_system_id", "tool_id"))
    _unique(db, "abb_external_policies", ("source_system_id", "policy_id"))
    _index(db, "abb_tool_attempts", ("tool_attempt_id",), unique=True)
    _index(db, "abb_tool_attempts", ("agent_id",))
    _index(db, "abb_tool_attempts", ("tool_id",))
    _index(db, "abb_tool_attempts", ("business_system_id",))
    _index(db, "abb_tool_attempts", ("created_at",))
    _index(db, "abb_governance_packages", ("package_id",), unique=True)
    _index(db, "abb_governance_packages", ("episode_id",), unique=True)
    _index(db, "abb_governance_packages", ("created_at",))
    _index(db, "abb_governance_decisions", ("episode_id",))
    _index(db, "abb_governance_decisions", ("decision",))
    _index(db, "abb_governance_decisions", ("can_execute",))
    _index(db, "abb_governance_decisions", ("created_at",))
    _index(db, "abb_evidence_summaries", ("episode_id",))
    _index(db, "abb_evidence_summaries", ("package_id",))
    _mark_index_owner_ready("agent_blackbox")
    return {"collections": list(ABB_COLLECTIONS), "indexes_ready": True, "cached": False}


def ensure_procurementops_indexes(db, *, force: bool = False) -> dict[str, Any]:
    cached = _index_owner_cached("procurementops", force=force)
    if cached:
        return {"collections": list(PROCUREMENTOPS_COLLECTIONS), "indexes_ready": True, "cached": True}
    single_unique = {
        "proc_vendors": "vendor_id",
        "proc_purchase_requests": "purchase_request_id",
        "proc_purchase_requisitions": "purchase_requisition_id",
        "proc_purchase_orders": "purchase_order_id",
        "proc_budgets": "budget_id",
        "proc_budget_reservations": "reservation_id",
        "proc_approvals": "approval_id",
        "proc_policies": "policy_id",
        "proc_evidence_documents": "evidence_id",
        "proc_governance_results": "governance_result_id",
        "proc_readiness_assessments": "assessment_id",
        "proc_remediation_plans": "remediation_plan_id",
        "proc_agent_activity_events": "activity_id",
        "proc_inventory_items": "sku",
        "proc_goods_receipts": "receipt_id",
        "proc_invoices": "invoice_id",
        "proc_rfqs": "rfq_id",
        "proc_quotations": "quotation_id",
    }
    for collection, field in single_unique.items():
        _index(db, collection, (field,), unique=True)
    _index(db, "proc_budgets", ("department_id", "category"))
    _index(db, "proc_budget_reservations", ("budget_id",))
    _index(db, "proc_budget_reservations", ("object_type", "object_id"))
    _index(db, "proc_approvals", ("object_type", "object_id"))
    _index(db, "proc_evidence_documents", ("object_type", "object_id"))
    _index(db, "proc_governance_results", ("attempt_id",))
    _index(db, "proc_readiness_assessments", ("purchase_requisition_id",))
    _index(db, "proc_remediation_plans", ("purchase_requisition_id",))
    _index(db, "proc_remediation_plans", ("status",))
    _index(db, "proc_agent_activity_events", ("object_type", "object_id"))
    _index(db, "proc_agent_activity_events", ("created_at",))
    _mark_index_owner_ready("procurementops")
    return {"collections": list(PROCUREMENTOPS_COLLECTIONS), "indexes_ready": True, "cached": False}


def ensure_agent_memory_indexes(db, *, force: bool = False) -> dict[str, Any]:
    cached = _index_owner_cached("agent_memory", force=force)
    if cached:
        return {"collections": list(AGENT_MEMORY_COLLECTIONS), "indexes_ready": True, "cached": True}
    _index(db, "agent_memory_action_cases", ("memory_id",), unique=True)
    _index(db, "agent_memory_action_cases", ("business_system_id",))
    _index(db, "agent_memory_action_cases", ("agent_id",))
    _index(db, "agent_memory_action_cases", ("tool_id",))
    _index(db, "agent_memory_action_cases", ("source_object_id",))
    _index(db, "agent_memory_action_cases", ("decision",))
    _index(db, "agent_memory_blocked_actions", ("source_object_id",))
    _index(db, "agent_memory_blocked_actions", ("remediation_status",))
    _index(db, "agent_memory_remediation_cases", ("source_object_id",))
    _index(db, "agent_memory_remediation_cases", ("remediation_plan_id",))
    _index(db, "agent_memory_remediation_cases", ("status",))
    _index(db, "agent_memory_governance_summaries", ("episode_id",))
    _index(db, "agent_memory_governance_summaries", ("decision",))
    _index(db, "agent_memory_governance_summaries", ("can_execute",))
    _index(db, "agent_memory_governance_summaries", ("business_system_id",))
    _index(db, "agent_memory_intelligence_artifacts", ("artifact_id",), unique=True)
    _index(db, "agent_memory_intelligence_artifacts", ("business_system_id",))
    _index(db, "agent_memory_intelligence_artifacts", ("object_type", "object_id"))
    _index(db, "agent_memory_intelligence_artifacts", ("artifact_type",))
    _index(db, "agent_memory_intelligence_artifacts", ("created_at",))
    _index(db, "agent_memory_intelligence_artifacts", ("status",))
    vector_index = ensure_agent_memory_vector_index(db)
    _mark_index_owner_ready("agent_memory")
    return {
        "collections": list(AGENT_MEMORY_COLLECTIONS),
        "indexes_ready": True,
        "cached": False,
        "vector_index": vector_index,
    }


def ensure_agent_memory_vector_index(db) -> dict[str, Any]:
    """Create the Atlas Vector Search index over agent_memory_action_cases.embedding.

    Idempotent and best-effort: Atlas builds the index asynchronously, and non-Atlas
    deployments (local mongod) do not support search indexes — in both cases this
    returns a status rather than raising, so it never blocks startup.
    """

    dimensions = load_embedding_config().dimensions
    collection = db[AGENT_MEMORY_VECTOR_COLLECTION]
    try:
        existing = {idx.get("name") for idx in collection.list_search_indexes()}
    except Exception as exc:  # noqa: BLE001 - search indexes unsupported off Atlas.
        return {"status": "unsupported", "reason": type(exc).__name__, "name": AGENT_MEMORY_VECTOR_INDEX_NAME}

    if AGENT_MEMORY_VECTOR_INDEX_NAME in existing:
        return {"status": "exists", "name": AGENT_MEMORY_VECTOR_INDEX_NAME, "dimensions": dimensions}

    try:
        from pymongo.operations import SearchIndexModel

        model = SearchIndexModel(
            name=AGENT_MEMORY_VECTOR_INDEX_NAME,
            type="vectorSearch",
            definition={
                "fields": [
                    {
                        "type": "vector",
                        "path": "embedding",
                        "numDimensions": dimensions,
                        "similarity": "cosine",
                    },
                    {"type": "filter", "path": "business_system_id"},
                ]
            },
        )
        collection.create_search_index(model=model)
    except Exception as exc:  # noqa: BLE001 - creation may race or be unsupported.
        return {"status": "error", "reason": type(exc).__name__, "name": AGENT_MEMORY_VECTOR_INDEX_NAME}
    return {"status": "creating", "name": AGENT_MEMORY_VECTOR_INDEX_NAME, "dimensions": dimensions}


def ensure_all_indexes(db, *, force: bool = False) -> dict[str, Any]:
    return {
        "agent_blackbox": ensure_agent_blackbox_indexes(db, force=force),
        "procurementops": ensure_procurementops_indexes(db, force=force),
        "agent_memory": ensure_agent_memory_indexes(db, force=force),
    }


def _index_owner_cached(owner: str, *, force: bool) -> bool:
    if force:
        return False
    with _INDEX_GUARD_LOCK:
        return owner in _INDEX_OWNERS_READY


def _mark_index_owner_ready(owner: str) -> None:
    with _INDEX_GUARD_LOCK:
        _INDEX_OWNERS_READY.add(owner)


def _unique(db, collection_name: str, fields: tuple[str, ...]) -> None:
    _index(db, collection_name, fields, unique=True)


def _index(db, collection_name: str, fields: tuple[str, ...], *, unique: bool = False) -> None:
    keys = [(field, 1) for field in fields]
    name = "_".join(fields) + ("_unique" if unique else "_idx")
    db[collection_name].create_index(keys, unique=unique, name=name)
