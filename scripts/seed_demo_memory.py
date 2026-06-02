"""Seed historical governance cases into semantic agent memory (for retrieval demos).

These represent prior governed procurement actions the system has accumulated over time.
They are clearly labelled with seed_origin="historical_demo" so they are never confused
with the live proof flow. Each case gets a real embedding so Atlas Vector Search returns
similar-but-distinct neighbours for the current case.

Usage:
    python3 -m scripts.seed_demo_memory
"""

from __future__ import annotations

import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from shared.embeddings import embed_text
from shared.mongodb.client import get_mongo_database
from shared.mongodb.config import load_mongodb_config
from shared.mongodb.indexes import AGENT_MEMORY_VECTOR_COLLECTION, ensure_agent_memory_vector_index

HISTORICAL_CASES = [
    {
        "source_object_id": "HIST-PREQ-101",
        "decision": "block_or_require_controls",
        "can_execute": False,
        "vendor": "VENDOR-ACME-HW",
        "category": "hardware",
        "amount": 48000.0,
        "missing_controls": ["vendor_risk_approval", "evidence_document"],
        "risk_flags": ["high_value", "high_risk_vendor"],
        "block_reasons": ["High-risk vendor lacks risk approval and supporting evidence."],
        "remediation_status": "completed",
        "outcome_note": "Vendor risk evidence attached and risk approval obtained; retry allowed.",
    },
    {
        "source_object_id": "HIST-PREQ-102",
        "decision": "block_or_require_controls",
        "can_execute": False,
        "vendor": "VENDOR-CLOUDLY",
        "category": "saas_subscription",
        "amount": 22000.0,
        "missing_controls": ["budget_reservation"],
        "risk_flags": ["over_budget_threshold"],
        "block_reasons": ["No budget reservation for the committed amount."],
        "remediation_status": "completed",
        "outcome_note": "Budget reserved against department code; retry allowed.",
    },
    {
        "source_object_id": "HIST-PREQ-103",
        "decision": "block_or_require_controls",
        "can_execute": False,
        "vendor": "VENDOR-OFFICEPLUS",
        "category": "office_supplies",
        "amount": 15000.0,
        "missing_controls": ["manager_approval"],
        "risk_flags": ["approval_threshold_exceeded"],
        "block_reasons": ["Amount exceeds auto-approval threshold without manager approval."],
        "remediation_status": "completed",
        "outcome_note": "Manager approval recorded; retry allowed.",
    },
    {
        "source_object_id": "HIST-PREQ-104",
        "decision": "block_or_require_controls",
        "can_execute": False,
        "vendor": "VENDOR-NEWCO",
        "category": "consulting",
        "amount": 31000.0,
        "missing_controls": ["vendor_status_active"],
        "risk_flags": ["pending_review_vendor"],
        "block_reasons": ["Vendor is in pending-review status."],
        "remediation_status": "in_progress",
        "outcome_note": "Vendor review initiated; awaiting activation before retry.",
    },
    {
        "source_object_id": "HIST-PREQ-105",
        "decision": "allow",
        "can_execute": True,
        "vendor": "VENDOR-ACME-HW",
        "category": "hardware",
        "amount": 9000.0,
        "missing_controls": [],
        "risk_flags": [],
        "block_reasons": [],
        "remediation_status": "none",
        "outcome_note": "All controls satisfied at attempt time; purchase order created.",
    },
]


def _search_text(case: dict) -> str:
    parts = [
        f"Procurement action create_purchase_order for requisition {case['source_object_id']}.",
        f"Vendor {case['vendor']}, category {case['category']}, amount {case['amount']} USD.",
        f"Governance decision: {case['decision']} (can_execute={case['can_execute']}).",
    ]
    if case["missing_controls"]:
        parts.append("Missing controls: " + ", ".join(case["missing_controls"]) + ".")
    if case["risk_flags"]:
        parts.append("Risk flags: " + ", ".join(case["risk_flags"]) + ".")
    if case["block_reasons"]:
        parts.append("Block reasons: " + " ".join(case["block_reasons"]))
    parts.append(f"Remediation status: {case['remediation_status']}.")
    parts.append(case["outcome_note"])
    return " ".join(parts)


def main() -> int:
    config = load_mongodb_config()
    if not config.ready:
        print("MongoDB is not enabled/configured. Set MONGODB_ENABLED=true and MONGODB_URI.")
        return 1

    db = get_mongo_database(config)
    ensure_agent_memory_vector_index(db)
    collection = db[AGENT_MEMORY_VECTOR_COLLECTION]
    now = datetime.now(timezone.utc).isoformat()

    written = 0
    for case in HISTORICAL_CASES:
        search_text = _search_text(case)
        try:
            embedding = embed_text(search_text, allow_fallback=False)
            embedding_status = "embedded"
        except Exception as exc:  # noqa: BLE001
            embedding = None
            embedding_status = f"skipped:{type(exc).__name__}"
        document = {
            "memory_id": f"MEM-ACTION-{case['source_object_id']}",
            "case_type": "procurement_action_governance",
            "seed_origin": "historical_demo",
            "business_system_id": "procurementops",
            "agent_id": "procurement_agent",
            "tool_id": "create_purchase_order",
            "source_object_type": "purchase_requisition",
            "source_object_id": case["source_object_id"],
            "decision": case["decision"],
            "can_execute": case["can_execute"],
            "missing_controls": case["missing_controls"],
            "remediation_status": case["remediation_status"],
            "search_text": search_text,
            "embedding_status": embedding_status,
            "created_at": now,
            "updated_at": now,
        }
        if embedding is not None:
            document["embedding"] = embedding
        collection.update_one({"memory_id": document["memory_id"]}, {"$set": document}, upsert=True)
        written += 1
        print(f"  seeded {document['memory_id']} ({embedding_status})")

    print(f"Seeded {written} historical governance cases into {AGENT_MEMORY_VECTOR_COLLECTION}.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
