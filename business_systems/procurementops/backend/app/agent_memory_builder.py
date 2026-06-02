"""Build MCP-ready agent memory documents from ProcurementOps state."""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

from shared.embeddings import embed_text
from shared.mongodb.client import MongoDBUnavailable, get_mongo_database
from shared.mongodb.serialization import mongo_safe_document, without_mongo_id

from business_systems.procurementops.backend.app.constants import PROCUREMENT_AGENT_ID, SYSTEM_ID
from business_systems.procurementops.backend.app.models import (
    AgentActivityEvent,
    AgentBlackBoxGovernanceResult,
    BlockedProcurementAction,
    ProcurementReadinessAssessment,
    ProcurementRemediationPlan,
    ProcurementToolAttempt,
)


def build_agent_memory_for_requisition(repository, purchase_requisition_id: str, *, db=None) -> dict[str, Any]:
    try:
        resolved_db = db if db is not None else get_mongo_database()
    except MongoDBUnavailable as exc:
        return {"status": "skipped", "reason": str(exc), "source_object_id": purchase_requisition_id}

    requisition = repository.get_purchase_requisition(purchase_requisition_id)
    if requisition is None:
        return {"status": "not_found", "source_object_id": purchase_requisition_id}

    case_state = _load_case_state(repository, purchase_requisition_id, resolved_db)
    attempts = case_state["attempts"]
    governance_results = case_state["governance_results"]
    blocked_actions = case_state["blocked_actions"]
    assessments = case_state["assessments"]
    remediation_plans = case_state["remediation_plans"]
    timeline = case_state["timeline"]

    written: list[str] = []
    latest_result = governance_results[-1] if governance_results else None
    latest_attempt = attempts[-1] if attempts else None
    latest_plan = remediation_plans[-1] if remediation_plans else None
    first_assessment = assessments[0] if assessments else None
    latest_assessment = assessments[-1] if assessments else None

    if latest_attempt or latest_result:
        document = {
            "memory_id": f"MEM-ACTION-{purchase_requisition_id}",
            "case_type": "procurement_action_governance",
            "business_system_id": SYSTEM_ID,
            "agent_id": PROCUREMENT_AGENT_ID,
            "tool_id": latest_attempt.tool_id if latest_attempt else "create_purchase_order",
            "source_object_type": "purchase_requisition",
            "source_object_id": purchase_requisition_id,
            "decision": latest_result.decision if latest_result else None,
            "can_execute": latest_result.can_execute if latest_result else None,
            "missing_controls": latest_result.missing_controls if latest_result else [],
            "readiness_before": _assessment_summary(first_assessment),
            "readiness_after": _assessment_summary(latest_assessment),
            "remediation_status": latest_plan.status if latest_plan else None,
            "timeline_summary": [event.event_type for event in timeline],
            "audit_refs": _audit_refs(latest_result),
            "created_at": first_assessment.created_at if first_assessment else _now(),
            "updated_at": _now(),
        }
        # Semantic agent memory: a human-readable summary powers Atlas Vector Search.
        # The embedding is kept off the governed critical path by default (embedding
        # APIs add variable latency); it is produced by `make semantic-memory`
        # (scripts.build_semantic_memory). Set AGENT_MEMORY_EMBED_ON_WRITE=true to
        # embed inline instead.
        document["search_text"] = _build_action_search_text(
            requisition, latest_result, blocked_actions, latest_plan
        )
        if _embed_on_write():
            embedding, embedding_status = _safe_embed(document["search_text"])
            if embedding is not None:
                document["embedding"] = embedding
            document["embedding_status"] = embedding_status
        else:
            document["embedding_status"] = "deferred"
        _upsert(resolved_db, "agent_memory_action_cases", "memory_id", document)
        written.append(document["memory_id"])

    for blocked_action in blocked_actions:
        document = {
            "memory_id": f"MEM-BLOCKED-{blocked_action.blocked_action_id}",
            "business_system_id": SYSTEM_ID,
            "source_object_type": "purchase_requisition",
            "source_object_id": purchase_requisition_id,
            "blocked_action_id": blocked_action.blocked_action_id,
            "attempt_id": blocked_action.attempt_id,
            "reason": blocked_action.reason,
            "missing_requirements": blocked_action.missing_requirements,
            "remediation_status": blocked_action.review_status,
            "created_at": blocked_action.created_at,
            "updated_at": _now(),
        }
        _upsert(resolved_db, "agent_memory_blocked_actions", "memory_id", document)
        written.append(document["memory_id"])

    for plan in remediation_plans:
        document = {
            "memory_id": f"MEM-REMED-{plan.remediation_plan_id}",
            "business_system_id": SYSTEM_ID,
            "source_object_type": "purchase_requisition",
            "source_object_id": purchase_requisition_id,
            "remediation_plan_id": plan.remediation_plan_id,
            "status": plan.status,
            "required_actions": [action.model_dump(mode="json") for action in plan.required_actions],
            "completed_actions": [action.model_dump(mode="json") for action in plan.completed_actions],
            "pending_actions": [action.model_dump(mode="json") for action in plan.pending_actions],
            "created_at": plan.created_at,
            "updated_at": plan.updated_at,
        }
        _upsert(resolved_db, "agent_memory_remediation_cases", "memory_id", document)
        written.append(document["memory_id"])

    for result in governance_results:
        attempt = next((item for item in attempts if item.attempt_id == result.attempt_id), None)
        episode_id = result.raw_response.get("episode_id")
        document = {
            "memory_id": f"MEM-GOV-{result.governance_result_id}",
            "business_system_id": SYSTEM_ID,
            "agent_id": attempt.agent_id if attempt else PROCUREMENT_AGENT_ID,
            "tool_id": attempt.tool_id if attempt else "create_purchase_order",
            "source_object_type": "purchase_requisition",
            "source_object_id": purchase_requisition_id,
            "governance_result_id": result.governance_result_id,
            "episode_id": episode_id,
            "decision": result.decision,
            "can_execute": result.can_execute,
            "missing_controls": result.missing_controls,
            "package_url": result.package_url,
            "evidence_summary_url": result.evidence_summary_url,
            "created_at": result.created_at,
            "updated_at": _now(),
        }
        _upsert(resolved_db, "agent_memory_governance_summaries", "memory_id", document)
        written.append(document["memory_id"])

    return {
        "status": "written",
        "source_object_id": purchase_requisition_id,
        "written_memory_ids": sorted(set(written)),
    }


def inspect_agent_memory(object_id: str, *, db=None) -> dict[str, Any]:
    resolved_db = db if db is not None else get_mongo_database()
    query = {"source_object_id": object_id}
    return {
        "object_id": object_id,
        "action_cases": _documents(resolved_db["agent_memory_action_cases"].find(query)),
        "blocked_actions": _documents(resolved_db["agent_memory_blocked_actions"].find(query)),
        "remediation_cases": _documents(resolved_db["agent_memory_remediation_cases"].find(query)),
        "governance_summaries": _documents(resolved_db["agent_memory_governance_summaries"].find(query)),
    }


def _build_action_search_text(requisition, latest_result, blocked_actions, latest_plan) -> str:
    """Compose a concise, human-readable case summary used for semantic retrieval."""

    decision = latest_result.decision if latest_result else "unknown"
    can_execute = latest_result.can_execute if latest_result else None
    missing_controls = latest_result.missing_controls if latest_result else []
    block_reasons = sorted(
        {action.reason for action in blocked_actions if getattr(action, "reason", None)}
    )
    remediation_status = latest_plan.status if latest_plan else "none"

    parts = [
        f"Procurement action create_purchase_order for requisition {requisition.purchase_requisition_id}.",
        f"Vendor {requisition.vendor_id}, category {requisition.category}, "
        f"amount {requisition.amount} {requisition.currency}.",
        f"Governance decision: {decision} (can_execute={can_execute}).",
    ]
    if missing_controls:
        parts.append("Missing controls: " + ", ".join(str(item) for item in missing_controls) + ".")
    if requisition.risk_flags:
        parts.append("Risk flags: " + ", ".join(requisition.risk_flags) + ".")
    if block_reasons:
        parts.append("Block reasons: " + " ".join(block_reasons))
    parts.append(f"Remediation status: {remediation_status}.")
    return " ".join(parts)


def _embed_on_write() -> bool:
    import os

    return os.getenv("AGENT_MEMORY_EMBED_ON_WRITE", "false").strip().lower() in {"1", "true", "yes", "on"}


def _safe_embed(text: str) -> tuple[list[float] | None, str]:
    """Embed ``text`` without ever breaking the governed flow."""

    try:
        return embed_text(text, allow_fallback=False), "embedded"
    except Exception as exc:  # noqa: BLE001 - memory enrichment must not break governance.
        return None, f"skipped:{type(exc).__name__}"


def _assessment_summary(assessment) -> dict[str, Any] | None:
    if assessment is None:
        return None
    return {
        "assessment_id": assessment.assessment_id,
        "ready_for_po": assessment.ready_for_po,
        "readiness_score": assessment.readiness_score,
        "missing_requirements": assessment.missing_requirements,
    }


def _audit_refs(result) -> dict[str, Any]:
    if result is None:
        return {}
    return {
        "governance_result_id": result.governance_result_id,
        "package_url": result.package_url,
        "evidence_summary_url": result.evidence_summary_url,
    }


def _upsert(db, collection_name: str, id_field: str, document: dict[str, Any]) -> None:
    payload = mongo_safe_document(document)
    db[collection_name].update_one({id_field: payload[id_field]}, {"$set": payload}, upsert=True)


def _load_case_state(repository, purchase_requisition_id: str, db) -> dict[str, list[Any]]:
    try:
        attempts = _models(
            db["proc_tool_attempts"].find({"input_payload.purchase_requisition_id": purchase_requisition_id}),
            ProcurementToolAttempt,
        )
        attempt_ids = [attempt.attempt_id for attempt in attempts]
        attempt_query = {"attempt_id": {"$in": attempt_ids}} if attempt_ids else {"attempt_id": "__none__"}
        governance_results = _models(
            db["proc_governance_results"].find(attempt_query),
            AgentBlackBoxGovernanceResult,
        )
        blocked_actions = _models(
            db["proc_blocked_actions"].find(attempt_query),
            BlockedProcurementAction,
        )
        assessments = _models(
            db["proc_readiness_assessments"].find({"purchase_requisition_id": purchase_requisition_id}),
            ProcurementReadinessAssessment,
        )
        remediation_plans = _models(
            db["proc_remediation_plans"].find({"purchase_requisition_id": purchase_requisition_id}),
            ProcurementRemediationPlan,
        )
        timeline_by_object = _models(
            db["proc_agent_activity_events"].find(
                {"object_type": "purchase_requisition", "object_id": purchase_requisition_id}
            ),
            AgentActivityEvent,
        )
        timeline_by_detail = _models(
            db["proc_agent_activity_events"].find({"details.purchase_requisition_id": purchase_requisition_id}),
            AgentActivityEvent,
        )
        timeline = _dedupe_by_id(timeline_by_object + timeline_by_detail, "activity_id")
        return {
            "attempts": attempts,
            "governance_results": governance_results,
            "blocked_actions": blocked_actions,
            "assessments": assessments,
            "remediation_plans": remediation_plans,
            "timeline": timeline,
        }
    except Exception:
        attempts = [
            attempt
            for attempt in repository.list_tool_attempts()
            if attempt.input_payload.get("purchase_requisition_id") == purchase_requisition_id
        ]
        governance_results = [
            result
            for result in repository.list_governance_results()
            if any(attempt.attempt_id == result.attempt_id for attempt in attempts)
        ]
        blocked_actions = [
            action
            for action in repository.list_blocked_actions()
            if any(attempt.attempt_id == action.attempt_id for attempt in attempts)
        ]
        return {
            "attempts": attempts,
            "governance_results": governance_results,
            "blocked_actions": blocked_actions,
            "assessments": repository.list_readiness_assessments_by_requisition(purchase_requisition_id),
            "remediation_plans": repository.list_remediation_plans_by_requisition(purchase_requisition_id),
            "timeline": [
                event
                for event in repository.list_agent_activities()
                if (
                    event.object_type == "purchase_requisition"
                    and event.object_id == purchase_requisition_id
                )
                or event.details.get("purchase_requisition_id") == purchase_requisition_id
            ],
        }


def _models(cursor, model) -> list[Any]:
    return [model.model_validate(without_mongo_id(document)) for document in cursor]


def _dedupe_by_id(items: list[Any], id_field: str) -> list[Any]:
    deduped: dict[str, Any] = {}
    for item in items:
        deduped[getattr(item, id_field)] = item
    return list(deduped.values())


def _documents(cursor) -> list[dict[str, Any]]:
    return [
        {key: value for key, value in document.items() if key != "_id"}
        for document in cursor
    ]


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()
