"""Local JSON state store for ProcurementOps."""

from __future__ import annotations

import json
import shutil
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from business_systems.procurementops.backend.app import seed_data
from business_systems.procurementops.backend.app.constants import SYSTEM_ID
from business_systems.procurementops.backend.app.state_migrations import (
    CURRENT_PROCUREMENTOPS_STATE_SCHEMA_VERSION,
    migrate_state_if_needed,
)
from business_systems.procurementops.backend.app.state_models import ProcurementOpsPersistedState


STATE_FILE_NAME = "procurementops_state.json"


class ProcurementOpsStateStore:
    def __init__(self, storage_dir: Path | str) -> None:
        self.storage_dir = Path(storage_dir)
        self.state_file = self.storage_dir / STATE_FILE_NAME

    def load_or_initialize(self) -> ProcurementOpsPersistedState:
        self.storage_dir.mkdir(parents=True, exist_ok=True)
        if self.state_file.exists():
            return self.load()
        state = self.default_state(last_write_reason="initialized_from_seed")
        self.write(state)
        return state

    def load(self) -> ProcurementOpsPersistedState:
        raw = json.loads(self.state_file.read_text(encoding="utf-8"))
        return ProcurementOpsPersistedState.model_validate(migrate_state_if_needed(raw))

    def write(self, state: ProcurementOpsPersistedState) -> ProcurementOpsPersistedState:
        self.storage_dir.mkdir(parents=True, exist_ok=True)
        tmp_file = self.storage_dir / "procurementops_state.tmp.json"
        data = state.model_dump(mode="json")
        with tmp_file.open("w", encoding="utf-8") as handle:
            json.dump(data, handle, indent=2)
            handle.write("\n")
            handle.flush()
        tmp_file.replace(self.state_file)
        return state

    def default_state(self, *, last_write_reason: str = "seed") -> ProcurementOpsPersistedState:
        now = _now()
        return ProcurementOpsPersistedState(
            schema_version=CURRENT_PROCUREMENTOPS_STATE_SCHEMA_VERSION,
            system_id=SYSTEM_ID,
            storage_created_at=now,
            storage_updated_at=now,
            vendors=list(seed_data.VENDORS),
            purchase_requests=list(seed_data.PURCHASE_REQUESTS),
            purchase_requisitions=list(seed_data.PURCHASE_REQUISITIONS),
            purchase_orders=list(seed_data.PURCHASE_ORDERS),
            budgets=list(seed_data.BUDGETS),
            approvals=list(seed_data.APPROVALS),
            policies=list(seed_data.POLICIES),
            evidence_documents=list(seed_data.EVIDENCE_DOCUMENTS),
            inventory_items=list(seed_data.INVENTORY_ITEMS),
            rfqs=list(seed_data.RFQS),
            quotations=list(seed_data.QUOTATIONS),
            metadata={
                "storage_mode": "local_json",
                "source": "seed_or_runtime",
                "last_write_reason": last_write_reason,
                "id_counters": {},
            },
        )

    def backup(self) -> Path:
        self.storage_dir.mkdir(parents=True, exist_ok=True)
        if not self.state_file.exists():
            self.write(self.default_state(last_write_reason="backup_initialized_from_seed"))
        backup_path = self.storage_dir / f"procurementops_state_backup_{datetime.now(timezone.utc).strftime('%Y%m%d%H%M%S')}.json"
        shutil.copy2(self.state_file, backup_path)
        return backup_path

    def reset_to_seed(self) -> tuple[ProcurementOpsPersistedState, Path]:
        backup_path = self.backup()
        state = self.default_state(last_write_reason="reset_to_seed")
        self.write(state)
        return state, backup_path

    def state_from_repository(self, repository, *, last_write_reason: str) -> ProcurementOpsPersistedState:
        current = self.load() if self.state_file.exists() else None
        now = _now()
        return ProcurementOpsPersistedState(
            schema_version=CURRENT_PROCUREMENTOPS_STATE_SCHEMA_VERSION,
            system_id=SYSTEM_ID,
            storage_created_at=current.storage_created_at if current else now,
            storage_updated_at=now,
            vendors=repository.list_vendors(),
            purchase_requests=repository.list_purchase_requests(),
            purchase_requisitions=repository.list_purchase_requisitions(),
            purchase_orders=repository.list_purchase_orders(),
            budgets=repository.list_budgets(),
            approvals=repository.list_approvals(),
            policies=repository.list_policies(),
            evidence_documents=repository.list_evidence_documents(),
            budget_reservations=repository.list_budget_reservations(),
            tool_attempts=repository.list_tool_attempts(),
            blocked_actions=repository.list_blocked_actions(),
            governance_results=repository.list_governance_results(),
            readiness_assessments=repository.list_readiness_assessments(),
            remediation_plans=repository.list_remediation_plans(),
            agent_activity_events=repository.list_agent_activities(),
            inventory_items=repository.list_inventory_items(),
            goods_receipts=repository.list_goods_receipts(),
            invoices=repository.list_invoices(),
            rfqs=repository.list_rfqs(),
            quotations=repository.list_quotations(),
            metadata={
                "storage_mode": "local_json",
                "source": "seed_or_runtime",
                "last_write_reason": last_write_reason,
                "id_counters": repository.id_generator.snapshot(),
            },
        )


def entity_counts(state: ProcurementOpsPersistedState) -> dict[str, int]:
    return {
        "vendors": len(state.vendors),
        "purchase_requests": len(state.purchase_requests),
        "purchase_requisitions": len(state.purchase_requisitions),
        "purchase_orders": len(state.purchase_orders),
        "budgets": len(state.budgets),
        "approvals": len(state.approvals),
        "policies": len(state.policies),
        "evidence_documents": len(state.evidence_documents),
        "budget_reservations": len(state.budget_reservations),
        "tool_attempts": len(state.tool_attempts),
        "blocked_actions": len(state.blocked_actions),
        "governance_results": len(state.governance_results),
        "readiness_assessments": len(state.readiness_assessments),
        "remediation_plans": len(state.remediation_plans),
        "agent_activity_events": len(state.agent_activity_events),
    }


def validate_state_integrity(state: ProcurementOpsPersistedState) -> dict[str, Any]:
    issues: list[dict[str, str]] = []
    request_ids = {item.purchase_request_id for item in state.purchase_requests}
    requisition_ids = {item.purchase_requisition_id for item in state.purchase_requisitions}
    vendor_ids = {item.vendor_id for item in state.vendors}
    budget_ids = {item.budget_id for item in state.budgets}
    purchase_order_ids = {item.purchase_order_id for item in state.purchase_orders}

    for requisition in state.purchase_requisitions:
        if requisition.purchase_request_id not in request_ids:
            issues.append(_issue("warning", "purchase_requisition", requisition.purchase_requisition_id, "purchase_request_id not found"))
        if requisition.vendor_id not in vendor_ids:
            issues.append(_issue("warning", "purchase_requisition", requisition.purchase_requisition_id, "vendor_id not found"))
    for purchase_order in state.purchase_orders:
        if purchase_order.purchase_requisition_id not in requisition_ids:
            issues.append(_issue("warning", "purchase_order", purchase_order.purchase_order_id, "purchase_requisition_id not found"))
    for approval in state.approvals:
        if not _object_exists(approval.object_type, approval.object_id, request_ids, requisition_ids, vendor_ids, purchase_order_ids):
            issues.append(_issue("warning", "approval", approval.approval_id, "approval object reference not found"))
    for evidence in state.evidence_documents:
        if not _object_exists(evidence.object_type, evidence.object_id, request_ids, requisition_ids, vendor_ids, purchase_order_ids):
            issues.append(_issue("warning", "evidence_document", evidence.evidence_id, "evidence object reference not found"))
    for budget in state.budgets:
        expected_available = budget.allocated_amount - budget.committed_amount
        if abs(expected_available - budget.available_amount) > 0.001:
            issues.append(_issue("warning", "budget", budget.budget_id, "available_amount does not match allocated minus committed"))
    for reservation in state.budget_reservations:
        if reservation.budget_id not in budget_ids:
            issues.append(_issue("warning", "budget_reservation", reservation.reservation_id, "budget_id not found"))

    return {"status": "passed" if not issues else "issues_found", "issues": issues}


def _object_exists(
    object_type: str,
    object_id: str,
    request_ids: set[str],
    requisition_ids: set[str],
    vendor_ids: set[str],
    purchase_order_ids: set[str],
) -> bool:
    if object_type == "purchase_request":
        return object_id in request_ids
    if object_type == "purchase_requisition":
        return object_id in requisition_ids
    if object_type == "vendor":
        return object_id in vendor_ids
    if object_type == "purchase_order":
        return object_id in purchase_order_ids
    return True


def _issue(severity: str, object_type: str, object_id: str, message: str) -> dict[str, str]:
    return {
        "severity": severity,
        "object_type": object_type,
        "object_id": object_id,
        "message": message,
    }


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()
