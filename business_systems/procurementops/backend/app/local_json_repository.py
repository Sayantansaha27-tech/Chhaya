"""Local JSON-backed ProcurementOps repository."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from business_systems.procurementops.backend.app.action_log import ProcurementActionLog
from business_systems.procurementops.backend.app.blocked_actions import BlockedProcurementActionLog
from business_systems.procurementops.backend.app.config import procurementops_allow_state_reset, procurementops_storage_dir
from business_systems.procurementops.backend.app.governance_results import ProcurementGovernanceResultLog
from business_systems.procurementops.backend.app.models import (
    AgentBlackBoxGovernanceResult,
    AgentActivityEvent,
    Approval,
    BlockedProcurementAction,
    BudgetReservation,
    EvidenceDocument,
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
from business_systems.procurementops.backend.app.state_store import (
    ProcurementOpsStateStore,
    entity_counts,
    validate_state_integrity,
)


class LocalJsonProcurementOpsRepository(ProcurementOpsRepository):
    storage_mode = "local_json"

    def __init__(self, storage_dir: Path | str | None = None) -> None:
        self.state_store = ProcurementOpsStateStore(storage_dir or procurementops_storage_dir())
        state = self.state_store.load_or_initialize()
        super().__init__(
            vendors=tuple(state.vendors),
            purchase_requests=tuple(state.purchase_requests),
            purchase_requisitions=tuple(state.purchase_requisitions),
            purchase_orders=tuple(state.purchase_orders),
            budgets=tuple(state.budgets),
            approvals=tuple(state.approvals),
            policies=tuple(state.policies),
            evidence_documents=tuple(state.evidence_documents),
        )
        # Base __init__ seeds inventory; override with persisted inventory when present
        # (older state files predate inventory and keep the seed).
        if state.inventory_items:
            self._inventory_items = list(state.inventory_items)
        self._goods_receipts = list(state.goods_receipts)
        self._invoices = list(state.invoices)
        if state.rfqs:
            self._rfqs = list(state.rfqs)
        if state.quotations:
            self._quotations = list(state.quotations)
        self._budget_reservations = list(state.budget_reservations)
        self._action_log = ProcurementActionLog(list(state.tool_attempts))
        self._blocked_actions = BlockedProcurementActionLog(list(state.blocked_actions))
        self._governance_results = ProcurementGovernanceResultLog()
        self._governance_results._results = list(state.governance_results)
        self._readiness_assessments = list(state.readiness_assessments)
        self._remediation_plans = list(state.remediation_plans)
        self._agent_activity_events = list(state.agent_activity_events)
        self.id_generator.restore(state.metadata.get("id_counters", {}))

    def persist(self, reason: str) -> None:
        state = self.state_store.state_from_repository(self, last_write_reason=reason)
        self.state_store.write(state)

    def storage_status(self) -> dict[str, Any]:
        state = self.state_store.load_or_initialize()
        return {
            "system_id": state.system_id,
            "storage_mode": self.storage_mode,
            "schema_version": state.schema_version,
            "state_file_exists": self.state_store.state_file.exists(),
            "storage_dir": str(self.state_store.storage_dir),
            "entity_counts": entity_counts(state),
            "storage_updated_at": state.storage_updated_at,
        }

    def export_state(self) -> dict[str, Any]:
        return self.state_store.load_or_initialize().model_dump(mode="json")

    def backup_state(self) -> dict[str, Any]:
        backup_path = self.state_store.backup()
        return {"status": "backed_up", "backup_path": str(backup_path)}

    def reset_state(self, *, allow_reset: bool | None = None) -> dict[str, Any]:
        allowed = procurementops_allow_state_reset() if allow_reset is None else allow_reset
        if not allowed:
            return {
                "status": "blocked",
                "reason": "State reset is disabled. Set PROCUREMENTOPS_ALLOW_STATE_RESET=true for local development.",
            }
        state, backup_path = self.state_store.reset_to_seed()
        self.__init__(self.state_store.storage_dir)
        return {
            "status": "reset_to_seed",
            "backup_created": True,
            "backup_path": str(backup_path),
            "entity_counts": entity_counts(state),
        }

    def state_integrity(self) -> dict[str, Any]:
        return validate_state_integrity(self.state_store.load_or_initialize())

    def add_purchase_request(self, purchase_request: PurchaseRequest) -> PurchaseRequest:
        result = super().add_purchase_request(purchase_request)
        self.persist("add_purchase_request")
        return result

    def create_purchase_request(self, **kwargs) -> PurchaseRequest:
        result = super().create_purchase_request(**kwargs)
        self.persist("create_purchase_request")
        return result

    def submit_purchase_request(self, purchase_request_id: str):
        result = super().submit_purchase_request(purchase_request_id)
        self.persist("submit_purchase_request")
        return result

    def approve_purchase_request(self, purchase_request_id: str):
        result = super().approve_purchase_request(purchase_request_id)
        self.persist("approve_purchase_request")
        return result

    def reject_purchase_request(self, purchase_request_id: str, reason: str):
        result = super().reject_purchase_request(purchase_request_id, reason)
        self.persist("reject_purchase_request")
        return result

    def send_back_purchase_request(self, purchase_request_id: str, reason: str):
        result = super().send_back_purchase_request(purchase_request_id, reason)
        self.persist("send_back_purchase_request")
        return result

    def create_vendor(self, *args, **kwargs):
        result = super().create_vendor(*args, **kwargs)
        self.persist("create_vendor")
        return result

    def create_budget(self, *args, **kwargs):
        result = super().create_budget(*args, **kwargs)
        self.persist("create_budget")
        return result

    def create_inventory_item(self, *args, **kwargs):
        result = super().create_inventory_item(*args, **kwargs)
        self.persist("create_inventory_item")
        return result

    def create_goods_receipt(self, *args, **kwargs):
        result = super().create_goods_receipt(*args, **kwargs)
        self.persist("create_goods_receipt")
        return result

    def create_invoice(self, *args, **kwargs):
        result = super().create_invoice(*args, **kwargs)
        self.persist("create_invoice")
        return result

    def match_invoice(self, *args, **kwargs):
        result = super().match_invoice(*args, **kwargs)
        self.persist("match_invoice")
        return result

    def approve_invoice(self, *args, **kwargs):
        result = super().approve_invoice(*args, **kwargs)
        self.persist("approve_invoice")
        return result

    def record_invoice_payment(self, *args, **kwargs):
        result = super().record_invoice_payment(*args, **kwargs)
        self.persist("record_invoice_payment")
        return result

    def create_rfq(self, *args, **kwargs):
        result = super().create_rfq(*args, **kwargs)
        self.persist("create_rfq")
        return result

    def submit_quotation(self, *args, **kwargs):
        result = super().submit_quotation(*args, **kwargs)
        self.persist("submit_quotation")
        return result

    def award_rfq(self, *args, **kwargs):
        result = super().award_rfq(*args, **kwargs)
        self.persist("award_rfq")
        return result

    def convert_request_to_requisition(self, purchase_request_id: str) -> PurchaseRequisition:
        result = super().convert_request_to_requisition(purchase_request_id)
        self.persist("convert_request_to_requisition")
        return result

    def add_purchase_requisition(self, purchase_requisition: PurchaseRequisition) -> PurchaseRequisition:
        result = super().add_purchase_requisition(purchase_requisition)
        self.persist("add_purchase_requisition")
        return result

    def add_purchase_order(self, purchase_order: PurchaseOrder) -> PurchaseOrder:
        result = super().add_purchase_order(purchase_order)
        self.persist("add_purchase_order")
        return result

    def update_purchase_requisition(self, purchase_requisition: PurchaseRequisition) -> PurchaseRequisition:
        result = super().update_purchase_requisition(purchase_requisition)
        self.persist("update_purchase_requisition")
        return result

    def attach_evidence(self, **kwargs) -> EvidenceDocument:
        result = super().attach_evidence(**kwargs)
        self.persist("attach_evidence")
        return result

    def request_approval(self, **kwargs) -> Approval:
        result = super().request_approval(**kwargs)
        self.persist("request_approval")
        return result

    def approve_approval(self, approval_id: str, approved_by: str, reason: str = ""):
        result = super().approve_approval(approval_id, approved_by, reason)
        self.persist("approve_approval")
        return result

    def reject_approval(self, approval_id: str, rejected_by: str, reason: str):
        result = super().reject_approval(approval_id, rejected_by, reason)
        self.persist("reject_approval")
        return result

    def review_vendor(self, vendor_id: str, reviewed_by: str, reason: str):
        result = super().review_vendor(vendor_id, reviewed_by, reason)
        self.persist("review_vendor")
        return result

    def approve_vendor(self, vendor_id: str, reviewed_by: str, reason: str):
        result = super().approve_vendor(vendor_id, reviewed_by, reason)
        self.persist("approve_vendor")
        return result

    def block_vendor(self, vendor_id: str, reviewed_by: str, reason: str):
        result = super().block_vendor(vendor_id, reviewed_by, reason)
        self.persist("block_vendor")
        return result

    def reserve_budget(self, budget_id: str, amount: float, currency: str, object_type: str, object_id: str) -> BudgetReservation:
        result = super().reserve_budget(budget_id, amount, currency, object_type, object_id)
        self.persist("reserve_budget")
        return result

    def submit_purchase_order(self, purchase_order_id: str) -> PurchaseOrder:
        result = super().submit_purchase_order(purchase_order_id)
        self.persist("submit_purchase_order")
        return result

    def approve_purchase_order(self, purchase_order_id: str) -> PurchaseOrder:
        result = super().approve_purchase_order(purchase_order_id)
        self.persist("approve_purchase_order")
        return result

    def cancel_purchase_order(self, purchase_order_id: str, reason: str = "") -> PurchaseOrder:
        result = super().cancel_purchase_order(purchase_order_id, reason)
        self.persist("cancel_purchase_order")
        return result

    def mark_blocked_action_reviewed(self, blocked_action_id: str, reviewed_by: str):
        result = super().mark_blocked_action_reviewed(blocked_action_id, reviewed_by)
        self.persist("mark_blocked_action_reviewed")
        return result

    def add_blocked_action_remediation_plan(self, blocked_action_id: str, remediation_plan: str):
        result = super().add_blocked_action_remediation_plan(blocked_action_id, remediation_plan)
        self.persist("add_blocked_action_remediation_plan")
        return result

    def close_blocked_action(self, blocked_action_id: str, closure_reason: str):
        result = super().close_blocked_action(blocked_action_id, closure_reason)
        self.persist("close_blocked_action")
        return result

    def record_tool_attempt(self, attempt: ProcurementToolAttempt) -> ProcurementToolAttempt:
        result = super().record_tool_attempt(attempt)
        self.persist("record_tool_attempt")
        return result

    def record_blocked_action(self, blocked_action: BlockedProcurementAction) -> BlockedProcurementAction:
        result = super().record_blocked_action(blocked_action)
        self.persist("record_blocked_action")
        return result

    def record_governance_result(self, result: AgentBlackBoxGovernanceResult) -> AgentBlackBoxGovernanceResult:
        saved = super().record_governance_result(result)
        self.persist("record_governance_result")
        return saved

    def record_readiness_assessment(self, assessment: ProcurementReadinessAssessment) -> ProcurementReadinessAssessment:
        result = super().record_readiness_assessment(assessment)
        self.persist("record_readiness_assessment")
        return result

    def record_remediation_plan(self, plan: ProcurementRemediationPlan) -> ProcurementRemediationPlan:
        result = super().record_remediation_plan(plan)
        self.persist("record_remediation_plan")
        return result

    def update_remediation_plan(self, plan: ProcurementRemediationPlan) -> ProcurementRemediationPlan:
        result = super().update_remediation_plan(plan)
        self.persist("update_remediation_plan")
        return result

    def record_agent_activity(self, event: AgentActivityEvent) -> AgentActivityEvent:
        result = super().record_agent_activity(event)
        self.persist("record_agent_activity")
        return result
