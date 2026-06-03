"""ProcurementOps persisted state models."""

from __future__ import annotations

from typing import Any

from pydantic import BaseModel, Field

from business_systems.procurementops.backend.app.constants import SYSTEM_ID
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
    ProcurementReadinessAssessment,
    ProcurementRemediationPlan,
    ProcurementPolicy,
    ProcurementToolAttempt,
    PurchaseOrder,
    PurchaseRequest,
    PurchaseRequisition,
    Vendor,
)
from business_systems.procurementops.backend.app.state_migrations import CURRENT_PROCUREMENTOPS_STATE_SCHEMA_VERSION


class ProcurementOpsPersistedState(BaseModel):
    schema_version: str = CURRENT_PROCUREMENTOPS_STATE_SCHEMA_VERSION
    system_id: str = SYSTEM_ID
    storage_created_at: str
    storage_updated_at: str
    vendors: list[Vendor]
    purchase_requests: list[PurchaseRequest]
    purchase_requisitions: list[PurchaseRequisition]
    purchase_orders: list[PurchaseOrder]
    budgets: list[Budget]
    approvals: list[Approval]
    policies: list[ProcurementPolicy]
    evidence_documents: list[EvidenceDocument]
    budget_reservations: list[BudgetReservation] = Field(default_factory=list)
    tool_attempts: list[ProcurementToolAttempt] = Field(default_factory=list)
    blocked_actions: list[BlockedProcurementAction] = Field(default_factory=list)
    governance_results: list[AgentBlackBoxGovernanceResult] = Field(default_factory=list)
    readiness_assessments: list[ProcurementReadinessAssessment] = Field(default_factory=list)
    remediation_plans: list[ProcurementRemediationPlan] = Field(default_factory=list)
    agent_activity_events: list[AgentActivityEvent] = Field(default_factory=list)
    inventory_items: list[InventoryItem] = Field(default_factory=list)
    goods_receipts: list[GoodsReceipt] = Field(default_factory=list)
    invoices: list[Invoice] = Field(default_factory=list)
    rfqs: list[RFQ] = Field(default_factory=list)
    quotations: list[Quotation] = Field(default_factory=list)
    metadata: dict[str, Any] = Field(default_factory=dict)
