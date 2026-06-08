"""MongoDB-backed ProcurementOps repository."""

from __future__ import annotations

import logging
from datetime import datetime, timezone
from typing import Any

from pymongo.errors import PyMongoError

from shared.mongodb.client import get_mongo_database
from shared.mongodb.health import mongodb_status
from shared.mongodb.indexes import ensure_agent_memory_indexes, ensure_procurementops_indexes
from shared.mongodb.serialization import mongo_safe_document, without_mongo_id

from business_systems.procurementops.backend.app.action_log import ProcurementActionLog
from business_systems.procurementops.backend.app.blocked_actions import BlockedProcurementActionLog
from business_systems.procurementops.backend.app.config import procurementops_allow_state_reset
from business_systems.procurementops.backend.app.governance_results import ProcurementGovernanceResultLog
from business_systems.procurementops.backend.app.models import (
    AgentActivityEvent,
    AgentBlackBoxGovernanceResult,
    Approval,
    BlockedProcurementAction,
    Budget,
    BudgetReservation,
    EvidenceDocument,
    GoodsReceipt,
    InventoryItem,
    Invoice,
    Quotation,
    RFQ,
    ProcurementPolicy,
    ProcurementReadinessAssessment,
    ProcurementRemediationPlan,
    ProcurementToolAttempt,
    PurchaseOrder,
    PurchaseRequest,
    PurchaseRequisition,
    Vendor,
)
from business_systems.procurementops.backend.app.repository import ProcurementOpsRepository
from business_systems.procurementops.backend.app.state_migrations import CURRENT_PROCUREMENTOPS_STATE_SCHEMA_VERSION
from business_systems.procurementops.backend.app.state_models import ProcurementOpsPersistedState
from business_systems.procurementops.backend.app.state_store import entity_counts, validate_state_integrity


COLLECTIONS: dict[str, tuple[str, str, Any]] = {
    "vendors": ("proc_vendors", "vendor_id", Vendor),
    "purchase_requests": ("proc_purchase_requests", "purchase_request_id", PurchaseRequest),
    "purchase_requisitions": ("proc_purchase_requisitions", "purchase_requisition_id", PurchaseRequisition),
    "purchase_orders": ("proc_purchase_orders", "purchase_order_id", PurchaseOrder),
    "budgets": ("proc_budgets", "budget_id", Budget),
    "approvals": ("proc_approvals", "approval_id", Approval),
    "policies": ("proc_policies", "policy_id", ProcurementPolicy),
    "evidence_documents": ("proc_evidence_documents", "evidence_id", EvidenceDocument),
    "budget_reservations": ("proc_budget_reservations", "reservation_id", BudgetReservation),
    "tool_attempts": ("proc_tool_attempts", "attempt_id", ProcurementToolAttempt),
    "blocked_actions": ("proc_blocked_actions", "blocked_action_id", BlockedProcurementAction),
    "governance_results": ("proc_governance_results", "governance_result_id", AgentBlackBoxGovernanceResult),
    "readiness_assessments": ("proc_readiness_assessments", "assessment_id", ProcurementReadinessAssessment),
    "remediation_plans": ("proc_remediation_plans", "remediation_plan_id", ProcurementRemediationPlan),
    "agent_activity_events": ("proc_agent_activity_events", "activity_id", AgentActivityEvent),
    "inventory_items": ("proc_inventory_items", "sku", InventoryItem),
    "goods_receipts": ("proc_goods_receipts", "receipt_id", GoodsReceipt),
    "invoices": ("proc_invoices", "invoice_id", Invoice),
    "rfqs": ("proc_rfqs", "rfq_id", RFQ),
    "quotations": ("proc_quotations", "quotation_id", Quotation),
}


_LOG = logging.getLogger(__name__)


class MongoProcurementOpsRepository(ProcurementOpsRepository):
    storage_mode = "mongodb"

    def __init__(self, db=None) -> None:
        self.db = db if db is not None else get_mongo_database()
        self.degraded = False
        try:
            ensure_procurementops_indexes(self.db)
            ensure_agent_memory_indexes(self.db)
            self._seed_if_empty()
            loaded = self._load_all()
            metadata = self.db["proc_metadata"].find_one({"metadata_id": "repository_state"}) or {}
        except PyMongoError as exc:
            # MongoDB unreachable at startup (e.g. Atlas IP allowlist). Boot in a
            # degraded, in-memory seed-data mode instead of crashing the service —
            # reads work; writes will not persist until Mongo is reachable again.
            _LOG.warning(
                "ProcurementOps MongoDB unreachable at startup (%s). Booting in DEGRADED mode "
                "with seed data; writes will not persist until Mongo is reachable. "
                "Check the Atlas IP allowlist. Detail: %s",
                type(exc).__name__,
                str(exc)[:140],
            )
            self.degraded = True
            super().__init__()
            return
        super().__init__(
            vendors=tuple(loaded["vendors"]),
            purchase_requests=tuple(loaded["purchase_requests"]),
            purchase_requisitions=tuple(loaded["purchase_requisitions"]),
            purchase_orders=tuple(loaded["purchase_orders"]),
            budgets=tuple(loaded["budgets"]),
            approvals=tuple(loaded["approvals"]),
            policies=tuple(loaded["policies"]),
            evidence_documents=tuple(loaded["evidence_documents"]),
            inventory_items=tuple(loaded["inventory_items"]),
        )
        self._goods_receipts = list(loaded["goods_receipts"])
        self._invoices = list(loaded["invoices"])
        self._rfqs = list(loaded["rfqs"])
        self._quotations = list(loaded["quotations"])
        self._budget_reservations = list(loaded["budget_reservations"])
        self._action_log = ProcurementActionLog(list(loaded["tool_attempts"]))
        self._blocked_actions = BlockedProcurementActionLog(list(loaded["blocked_actions"]))
        self._governance_results = ProcurementGovernanceResultLog()
        self._governance_results._results = list(loaded["governance_results"])
        self._readiness_assessments = list(loaded["readiness_assessments"])
        self._remediation_plans = list(loaded["remediation_plans"])
        self._agent_activity_events = list(loaded["agent_activity_events"])
        self.id_generator.restore(metadata.get("id_counters", {}))

    def persist_all(self, reason: str) -> None:
        for state_key, (collection_name, id_field, _model) in COLLECTIONS.items():
            for item in self._items_for_state_key(state_key):
                self._upsert_item(state_key, item)
        self._persist_metadata(reason)

    def _persist_item(self, state_key: str, item: Any, reason: str) -> None:
        self._upsert_item(state_key, item)
        self._persist_metadata(reason)

    def _persist_metadata(self, reason: str) -> None:
        now = _now()
        self.db["proc_metadata"].update_one(
            {"metadata_id": "repository_state"},
            {
                "$set": {
                    "metadata_id": "repository_state",
                    "schema_version": CURRENT_PROCUREMENTOPS_STATE_SCHEMA_VERSION,
                    "storage_mode": self.storage_mode,
                    "last_write_reason": reason,
                    "id_counters": self.id_generator.snapshot(),
                    "updated_at": now,
                },
                "$setOnInsert": {"created_at": now},
            },
            upsert=True,
        )

    def _upsert_item(self, state_key: str, item: Any) -> None:
        collection_name, id_field, _model = COLLECTIONS[state_key]
        document = mongo_safe_document(item)
        self.db[collection_name].update_one(
            {id_field: document[id_field]},
            {"$set": document},
            upsert=True,
        )

    def storage_status(self) -> dict[str, Any]:
        status = mongodb_status(owner="procurementops", storage_mode=self.storage_mode, db=self.db)
        state = self._state()
        status.update(
            {
                "system_id": "procurementops",
                "schema_version": CURRENT_PROCUREMENTOPS_STATE_SCHEMA_VERSION,
                "state_file_exists": False,
                "storage_dir": "",
                "entity_counts": entity_counts(state),
                "storage_updated_at": (
                    self.db["proc_metadata"].find_one({"metadata_id": "repository_state"}) or {}
                ).get("updated_at"),
            }
        )
        return status

    def mongodb_status(self, *, full: bool = False) -> dict[str, Any]:
        return mongodb_status(owner="procurementops", storage_mode=self.storage_mode, db=self.db, full=full)

    def export_state(self) -> dict[str, Any]:
        return self._state().model_dump(mode="json")

    def backup_state(self) -> dict[str, Any]:
        snapshot = self.export_state()
        backup_id = f"proc-backup-{datetime.now(timezone.utc).strftime('%Y%m%d%H%M%S')}"
        self.db["proc_state_backups"].insert_one({"backup_id": backup_id, "state": snapshot, "created_at": _now()})
        return {"status": "backed_up", "backup_path": f"mongodb://proc_state_backups/{backup_id}"}

    def reset_state(self, *, allow_reset: bool | None = None) -> dict[str, Any]:
        allowed = procurementops_allow_state_reset() if allow_reset is None else allow_reset
        if not allowed:
            return {"status": "blocked", "reason": "State reset is disabled."}
        backup = self.backup_state()
        for collection_name, _id_field, _model in COLLECTIONS.values():
            self.db[collection_name].delete_many({})
        self.db["proc_metadata"].delete_many({})
        self._seed_from_seed_data(force=True)
        self.__init__(self.db)
        return {
            "status": "reset_to_seed",
            "backup_created": True,
            "backup_path": backup["backup_path"],
            "entity_counts": self.storage_status()["entity_counts"],
        }

    def state_integrity(self) -> dict[str, Any]:
        return validate_state_integrity(self._state())

    def add_purchase_request(self, purchase_request: PurchaseRequest) -> PurchaseRequest:
        result = super().add_purchase_request(purchase_request)
        self.persist_all("add_purchase_request")
        return result

    def create_purchase_request(self, **kwargs) -> PurchaseRequest:
        result = super().create_purchase_request(**kwargs)
        self.persist_all("create_purchase_request")
        return result

    def submit_purchase_request(self, purchase_request_id: str):
        result = super().submit_purchase_request(purchase_request_id)
        self.persist_all("submit_purchase_request")
        return result

    def approve_purchase_request(self, purchase_request_id: str):
        result = super().approve_purchase_request(purchase_request_id)
        self.persist_all("approve_purchase_request")
        return result

    def reject_purchase_request(self, purchase_request_id: str, reason: str):
        result = super().reject_purchase_request(purchase_request_id, reason)
        self.persist_all("reject_purchase_request")
        return result

    def send_back_purchase_request(self, purchase_request_id: str, reason: str):
        result = super().send_back_purchase_request(purchase_request_id, reason)
        self.persist_all("send_back_purchase_request")
        return result

    def create_vendor(self, *args, **kwargs):
        result = super().create_vendor(*args, **kwargs)
        self.persist_all("create_vendor")
        return result

    def create_budget(self, *args, **kwargs):
        result = super().create_budget(*args, **kwargs)
        self.persist_all("create_budget")
        return result

    def create_inventory_item(self, *args, **kwargs):
        result = super().create_inventory_item(*args, **kwargs)
        self.persist_all("create_inventory_item")
        return result

    def create_goods_receipt(self, *args, **kwargs):
        result = super().create_goods_receipt(*args, **kwargs)
        self.persist_all("create_goods_receipt")
        return result

    def create_invoice(self, *args, **kwargs):
        result = super().create_invoice(*args, **kwargs)
        self.persist_all("create_invoice")
        return result

    def match_invoice(self, *args, **kwargs):
        result = super().match_invoice(*args, **kwargs)
        self.persist_all("match_invoice")
        return result

    def approve_invoice(self, *args, **kwargs):
        result = super().approve_invoice(*args, **kwargs)
        self.persist_all("approve_invoice")
        return result

    def record_invoice_payment(self, *args, **kwargs):
        result = super().record_invoice_payment(*args, **kwargs)
        self.persist_all("record_invoice_payment")
        return result

    def create_rfq(self, *args, **kwargs):
        result = super().create_rfq(*args, **kwargs)
        self.persist_all("create_rfq")
        return result

    def submit_quotation(self, *args, **kwargs):
        result = super().submit_quotation(*args, **kwargs)
        self.persist_all("submit_quotation")
        return result

    def award_rfq(self, *args, **kwargs):
        result = super().award_rfq(*args, **kwargs)
        self.persist_all("award_rfq")
        return result

    def convert_request_to_requisition(self, purchase_request_id: str) -> PurchaseRequisition:
        result = super().convert_request_to_requisition(purchase_request_id)
        self.persist_all("convert_request_to_requisition")
        return result

    def add_purchase_requisition(self, purchase_requisition: PurchaseRequisition) -> PurchaseRequisition:
        result = super().add_purchase_requisition(purchase_requisition)
        self.persist_all("add_purchase_requisition")
        return result

    def add_purchase_order(self, purchase_order: PurchaseOrder) -> PurchaseOrder:
        result = super().add_purchase_order(purchase_order)
        self._persist_item("purchase_orders", result, "add_purchase_order")
        return result

    def update_purchase_requisition(self, purchase_requisition: PurchaseRequisition) -> PurchaseRequisition:
        result = super().update_purchase_requisition(purchase_requisition)
        self.persist_all("update_purchase_requisition")
        return result

    def attach_evidence(self, **kwargs) -> EvidenceDocument:
        result = super().attach_evidence(**kwargs)
        self._persist_item("evidence_documents", result, "attach_evidence")
        self._refresh_agent_memory_from_object(kwargs.get("object_type"), kwargs.get("object_id"))
        return result

    def request_approval(self, **kwargs) -> Approval:
        result = super().request_approval(**kwargs)
        self._persist_item("approvals", result, "request_approval")
        self._refresh_agent_memory_from_object(kwargs.get("object_type"), kwargs.get("object_id"))
        return result

    def approve_approval(self, approval_id: str, approved_by: str, reason: str = ""):
        result = super().approve_approval(approval_id, approved_by, reason)
        approval = self.get_approval(approval_id)
        if approval:
            self._persist_item("approvals", approval, "approve_approval")
            self._refresh_agent_memory_from_object(approval.object_type, approval.object_id)
        return result

    def reject_approval(self, approval_id: str, rejected_by: str, reason: str):
        result = super().reject_approval(approval_id, rejected_by, reason)
        approval = self.get_approval(approval_id)
        if approval:
            self._persist_item("approvals", approval, "reject_approval")
        return result

    def review_vendor(self, vendor_id: str, reviewed_by: str, reason: str):
        result = super().review_vendor(vendor_id, reviewed_by, reason)
        self.persist_all("review_vendor")
        return result

    def approve_vendor(self, vendor_id: str, reviewed_by: str, reason: str):
        result = super().approve_vendor(vendor_id, reviewed_by, reason)
        self.persist_all("approve_vendor")
        return result

    def block_vendor(self, vendor_id: str, reviewed_by: str, reason: str):
        result = super().block_vendor(vendor_id, reviewed_by, reason)
        self.persist_all("block_vendor")
        return result

    def reserve_budget(self, budget_id: str, amount: float, currency: str, object_type: str, object_id: str) -> BudgetReservation:
        result = super().reserve_budget(budget_id, amount, currency, object_type, object_id)
        self._upsert_item("budget_reservations", result)
        budget = self.get_budget_by_id(budget_id)
        if budget:
            self._upsert_item("budgets", budget)
        self._persist_metadata("reserve_budget")
        self._refresh_agent_memory_from_object(object_type, object_id)
        return result

    def submit_purchase_order(self, purchase_order_id: str) -> PurchaseOrder:
        result = super().submit_purchase_order(purchase_order_id)
        self._persist_item("purchase_orders", result, "submit_purchase_order")
        return result

    def approve_purchase_order(self, purchase_order_id: str) -> PurchaseOrder:
        result = super().approve_purchase_order(purchase_order_id)
        self._persist_item("purchase_orders", result, "approve_purchase_order")
        return result

    def cancel_purchase_order(self, purchase_order_id: str, reason: str = "") -> PurchaseOrder:
        result = super().cancel_purchase_order(purchase_order_id, reason)
        self._persist_item("purchase_orders", result, "cancel_purchase_order")
        return result

    def mark_blocked_action_reviewed(self, blocked_action_id: str, reviewed_by: str):
        result = super().mark_blocked_action_reviewed(blocked_action_id, reviewed_by)
        blocked_action = self.get_blocked_action(blocked_action_id)
        if blocked_action:
            self._persist_item("blocked_actions", blocked_action, "mark_blocked_action_reviewed")
        return result

    def add_blocked_action_remediation_plan(self, blocked_action_id: str, remediation_plan: str):
        result = super().add_blocked_action_remediation_plan(blocked_action_id, remediation_plan)
        blocked_action = self.get_blocked_action(blocked_action_id)
        if blocked_action:
            self._persist_item("blocked_actions", blocked_action, "add_blocked_action_remediation_plan")
        return result

    def close_blocked_action(self, blocked_action_id: str, closure_reason: str):
        result = super().close_blocked_action(blocked_action_id, closure_reason)
        blocked_action = self.get_blocked_action(blocked_action_id)
        if blocked_action:
            self._persist_item("blocked_actions", blocked_action, "close_blocked_action")
        return result

    def record_tool_attempt(self, attempt: ProcurementToolAttempt) -> ProcurementToolAttempt:
        result = super().record_tool_attempt(attempt)
        self._persist_item("tool_attempts", result, "record_tool_attempt")
        return result

    def record_blocked_action(self, blocked_action: BlockedProcurementAction) -> BlockedProcurementAction:
        result = super().record_blocked_action(blocked_action)
        self._persist_item("blocked_actions", result, "record_blocked_action")
        self._refresh_agent_memory_from_attempt(blocked_action.attempt_id)
        return result

    def record_governance_result(self, result: AgentBlackBoxGovernanceResult) -> AgentBlackBoxGovernanceResult:
        saved = super().record_governance_result(result)
        self._persist_item("governance_results", saved, "record_governance_result")
        self._refresh_agent_memory_from_attempt(result.attempt_id)
        return saved

    def record_readiness_assessment(self, assessment: ProcurementReadinessAssessment) -> ProcurementReadinessAssessment:
        result = super().record_readiness_assessment(assessment)
        self._persist_item("readiness_assessments", result, "record_readiness_assessment")
        self._refresh_agent_memory_for_requisition(assessment.purchase_requisition_id)
        return result

    def record_remediation_plan(self, plan: ProcurementRemediationPlan) -> ProcurementRemediationPlan:
        result = super().record_remediation_plan(plan)
        self._persist_item("remediation_plans", result, "record_remediation_plan")
        self._refresh_agent_memory_for_requisition(plan.purchase_requisition_id)
        return result

    def update_remediation_plan(self, plan: ProcurementRemediationPlan) -> ProcurementRemediationPlan:
        result = super().update_remediation_plan(plan)
        self._persist_item("remediation_plans", result, "update_remediation_plan")
        self._refresh_agent_memory_for_requisition(plan.purchase_requisition_id)
        return result

    def record_agent_activity(self, event: AgentActivityEvent) -> AgentActivityEvent:
        result = super().record_agent_activity(event)
        self._persist_item("agent_activity_events", result, "record_agent_activity")
        self._refresh_agent_memory_from_object(event.object_type, event.object_id)
        return result

    def _refresh_agent_memory_from_attempt(self, attempt_id: str) -> None:
        attempt = self.get_tool_attempt(attempt_id)
        requisition_id = attempt.input_payload.get("purchase_requisition_id") if attempt else None
        if requisition_id:
            self._refresh_agent_memory_for_requisition(requisition_id)

    def _refresh_agent_memory_from_object(self, object_type: str | None, object_id: str | None) -> None:
        if object_type == "purchase_requisition" and object_id:
            self._refresh_agent_memory_for_requisition(object_id)

    def _refresh_agent_memory_for_requisition(self, purchase_requisition_id: str) -> None:
        try:
            from business_systems.procurementops.backend.app.agent_memory_builder import build_agent_memory_for_requisition

            build_agent_memory_for_requisition(self, purchase_requisition_id, db=self.db)
        except Exception:
            return

    def _seed_if_empty(self) -> None:
        if self.db["proc_vendors"].count_documents({}) == 0:
            self._seed_from_seed_data(force=False)

    def _seed_from_seed_data(self, *, force: bool) -> None:
        from business_systems.procurementops.backend.app import seed_data

        seed_items = {
            "vendors": seed_data.VENDORS,
            "purchase_requests": seed_data.PURCHASE_REQUESTS,
            "purchase_requisitions": seed_data.PURCHASE_REQUISITIONS,
            "purchase_orders": seed_data.PURCHASE_ORDERS,
            "budgets": seed_data.BUDGETS,
            "approvals": seed_data.APPROVALS,
            "policies": seed_data.POLICIES,
            "evidence_documents": seed_data.EVIDENCE_DOCUMENTS,
            "inventory_items": seed_data.INVENTORY_ITEMS,
            "rfqs": seed_data.RFQS,
            "quotations": seed_data.QUOTATIONS,
        }
        for state_key, items in seed_items.items():
            collection_name, id_field, _model = COLLECTIONS[state_key]
            for item in items:
                document = mongo_safe_document(item)
                operator = "$set" if force else "$setOnInsert"
                self.db[collection_name].update_one(
                    {id_field: document[id_field]},
                    {operator: document},
                    upsert=True,
                )
        self.db["proc_metadata"].update_one(
            {"metadata_id": "repository_state"},
            {
                "$setOnInsert": {
                    "metadata_id": "repository_state",
                    "schema_version": CURRENT_PROCUREMENTOPS_STATE_SCHEMA_VERSION,
                    "storage_mode": self.storage_mode,
                    "last_write_reason": "seeded_mongodb",
                    "id_counters": {},
                    "created_at": _now(),
                    "updated_at": _now(),
                }
            },
            upsert=True,
        )

    def _load_all(self) -> dict[str, list]:
        return {
            state_key: [
                model.model_validate(without_mongo_id(document))
                for document in self.db[collection_name].find({})
            ]
            for state_key, (collection_name, _id_field, model) in COLLECTIONS.items()
        }

    def _items_for_state_key(self, state_key: str) -> list:
        mapping = {
            "vendors": self.list_vendors(),
            "purchase_requests": self.list_purchase_requests(),
            "purchase_requisitions": self.list_purchase_requisitions(),
            "purchase_orders": self.list_purchase_orders(),
            "budgets": self.list_budgets(),
            "approvals": self.list_approvals(),
            "policies": self.list_policies(),
            "evidence_documents": self.list_evidence_documents(),
            "budget_reservations": self.list_budget_reservations(),
            "tool_attempts": self.list_tool_attempts(),
            "blocked_actions": self.list_blocked_actions(),
            "governance_results": self.list_governance_results(),
            "readiness_assessments": self.list_readiness_assessments(),
            "remediation_plans": self.list_remediation_plans(),
            "agent_activity_events": self.list_agent_activities(),
            "inventory_items": self.list_inventory_items(),
            "goods_receipts": self.list_goods_receipts(),
            "invoices": self.list_invoices(),
            "rfqs": self.list_rfqs(),
            "quotations": self.list_quotations(),
        }
        return mapping[state_key]

    def _state(self) -> ProcurementOpsPersistedState:
        metadata = self.db["proc_metadata"].find_one({"metadata_id": "repository_state"}) or {}
        now = _now()
        return ProcurementOpsPersistedState(
            schema_version=CURRENT_PROCUREMENTOPS_STATE_SCHEMA_VERSION,
            system_id="procurementops",
            storage_created_at=metadata.get("created_at") or now,
            storage_updated_at=metadata.get("updated_at") or now,
            vendors=self.list_vendors(),
            purchase_requests=self.list_purchase_requests(),
            purchase_requisitions=self.list_purchase_requisitions(),
            purchase_orders=self.list_purchase_orders(),
            budgets=self.list_budgets(),
            approvals=self.list_approvals(),
            policies=self.list_policies(),
            evidence_documents=self.list_evidence_documents(),
            budget_reservations=self.list_budget_reservations(),
            tool_attempts=self.list_tool_attempts(),
            blocked_actions=self.list_blocked_actions(),
            governance_results=self.list_governance_results(),
            readiness_assessments=self.list_readiness_assessments(),
            remediation_plans=self.list_remediation_plans(),
            agent_activity_events=self.list_agent_activities(),
            inventory_items=self.list_inventory_items(),
            goods_receipts=self.list_goods_receipts(),
            invoices=self.list_invoices(),
            rfqs=self.list_rfqs(),
            quotations=self.list_quotations(),
            metadata={
                "storage_mode": self.storage_mode,
                "source": "mongodb",
                "last_write_reason": metadata.get("last_write_reason", ""),
                "id_counters": self.id_generator.snapshot(),
            },
        )


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()
