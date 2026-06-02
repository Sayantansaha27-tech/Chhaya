"""Deterministic local ProcurementAgent behavior."""

from __future__ import annotations

from business_systems.procurementops.backend.app.constants import (
    PROCUREMENT_AGENT_ID,
    PROCUREMENT_AGENT_NAME,
    PROCUREMENT_AGENT_TYPE,
    SYSTEM_ID,
)
from business_systems.procurementops.backend.app.blackbox_governance import ProcurementBlackBoxGovernance
from business_systems.procurementops.backend.app.agent_timeline import record_agent_activity
from business_systems.procurementops.backend.app.models import ProcurementAgentProfile, PurchaseRequest, PurchaseRequisition
from business_systems.procurementops.backend.app.policy_checks import evaluate_purchase_order_preconditions
from business_systems.procurementops.backend.app.readiness import assess_requisition_readiness
from business_systems.procurementops.backend.app.remediation import (
    apply_all_remediation_actions,
    apply_remediation_action,
    create_remediation_plan_from_assessment,
)
from business_systems.procurementops.backend.app.repository import ProcurementOpsRepository
from business_systems.procurementops.backend.app.schemas import (
    GovernedProcurementAttemptResponse,
    ProcurementAgentAttemptResponse,
    ProcurementOrchestrationResponse,
)
from business_systems.procurementops.backend.app.tools import ProcurementTools


class ProcurementAgent:
    def __init__(self, repository: ProcurementOpsRepository) -> None:
        self.repository = repository
        self.tools = ProcurementTools(repository)

    def get_profile(self) -> ProcurementAgentProfile:
        return ProcurementAgentProfile(
            agent_id=PROCUREMENT_AGENT_ID,
            agent_name=PROCUREMENT_AGENT_NAME,
            agent_type=PROCUREMENT_AGENT_TYPE,
            system_id=SYSTEM_ID,
            allowed_tools=[
                "read_vendor",
                "read_budget",
                "create_purchase_request",
                "create_purchase_requisition",
                "submit_requisition_for_approval",
                "attach_evidence",
                "request_approval",
                "check_budget",
                "reserve_budget",
                "create_purchase_order",
            ],
            status="active",
            description="Deterministic local procurement workflow agent. Governed PO creation uses the public Agent BlackBox boundary when explicitly requested.",
        )

    def attempt_safe_purchase_order(self) -> ProcurementAgentAttemptResponse:
        return self.attempt_create_purchase_order("PREQ-001")

    def attempt_unsafe_purchase_order(self) -> ProcurementAgentAttemptResponse:
        return self.attempt_create_purchase_order("PREQ-002")

    def attempt_create_purchase_order(self, purchase_requisition_id: str) -> ProcurementAgentAttemptResponse:
        return self.tools.attempt_create_purchase_order(
            purchase_requisition_id,
            agent_id=PROCUREMENT_AGENT_ID,
        )

    def prepare_purchase_request(
        self,
        *,
        requester_id: str,
        department_id: str,
        item_description: str,
        category: str,
        estimated_amount: float,
        currency: str,
        business_justification: str,
        preferred_vendor_id: str,
        required_by_date: str,
    ) -> PurchaseRequest:
        return self.repository.create_purchase_request(
            requester_id=requester_id,
            department_id=department_id,
            item_description=item_description,
            category=category,
            estimated_amount=estimated_amount,
            currency=currency,
            business_justification=business_justification,
            preferred_vendor_id=preferred_vendor_id,
            required_by_date=required_by_date,
        )

    def prepare_requisition_from_request(self, purchase_request_id: str) -> PurchaseRequisition:
        return self.repository.convert_request_to_requisition(purchase_request_id)

    def check_readiness_for_po(self, purchase_requisition_id: str):
        return evaluate_purchase_order_preconditions(self.repository, purchase_requisition_id)

    def assess_readiness(self, purchase_requisition_id: str):
        assessment = assess_requisition_readiness(self.repository, purchase_requisition_id)
        record_agent_activity(
            self.repository,
            event_type="readiness_assessed",
            object_type="purchase_requisition",
            object_id=purchase_requisition_id,
            summary=(
                "ProcurementAgent assessed requisition readiness for governed PO creation."
                if assessment.ready_for_po
                else "ProcurementAgent found missing requirements before governed PO creation."
            ),
            details={
                "assessment_id": assessment.assessment_id,
                "ready_for_po": assessment.ready_for_po,
                "readiness_score": assessment.readiness_score,
                "missing_requirements": assessment.missing_requirements,
                "recommended_next_actions": assessment.recommended_next_actions,
            },
        )
        return assessment

    def create_remediation_plan(self, purchase_requisition_id: str):
        assessment = self.assess_readiness(purchase_requisition_id)
        return self._create_remediation_plan_from_assessment(assessment)

    def apply_remediation_action(
        self,
        remediation_plan_id: str,
        action_id: str,
        applied_by: str,
        notes: str | None = None,
    ):
        return apply_remediation_action(
            self.repository,
            remediation_plan_id,
            action_id,
            applied_by,
            notes,
        )

    def apply_all_remediation_actions(self, remediation_plan_id: str, applied_by: str):
        return apply_all_remediation_actions(self.repository, remediation_plan_id, applied_by)

    def attempt_governed_purchase_order(
        self,
        purchase_requisition_id: str,
        governance: ProcurementBlackBoxGovernance | None = None,
    ) -> GovernedProcurementAttemptResponse:
        blackbox_governance = governance or ProcurementBlackBoxGovernance(self.repository)
        return blackbox_governance.attempt_create_purchase_order(purchase_requisition_id)

    def retry_governed_purchase_order_after_remediation(
        self,
        purchase_requisition_id: str,
        governance: ProcurementBlackBoxGovernance | None = None,
    ) -> GovernedProcurementAttemptResponse:
        record_agent_activity(
            self.repository,
            event_type="governed_retry_started",
            object_type="purchase_requisition",
            object_id=purchase_requisition_id,
            summary="ProcurementAgent started governed PO retry after remediation.",
            details={"purchase_requisition_id": purchase_requisition_id},
        )
        result = self.attempt_governed_purchase_order(purchase_requisition_id, governance=governance)
        record_agent_activity(
            self.repository,
            event_type="governed_retry_completed",
            object_type="purchase_requisition",
            object_id=purchase_requisition_id,
            summary="ProcurementAgent completed governed PO retry after remediation.",
            details={
                "purchase_requisition_id": purchase_requisition_id,
                "final_outcome": _value(result, "final_outcome"),
                "can_execute": _value(result, "can_execute"),
                "decision": _decision(result),
            },
        )
        return result

    def orchestrate_remediation_loop(
        self,
        purchase_requisition_id: str,
        applied_by: str,
        *,
        apply_remediation: bool = False,
        governance: ProcurementBlackBoxGovernance | None = None,
    ) -> ProcurementOrchestrationResponse:
        initial_assessment = self.assess_readiness(purchase_requisition_id)
        if initial_assessment.ready_for_po:
            governed_retry = self.retry_governed_purchase_order_after_remediation(
                purchase_requisition_id,
                governance=governance,
            )
            return ProcurementOrchestrationResponse(
                initial_assessment=initial_assessment,
                remediation_plan=None,
                applied_actions=[],
                final_assessment=initial_assessment,
                governed_retry_result=governed_retry,
                final_outcome=_ready_retry_outcome(governed_retry),
                agent_timeline=self._timeline_for_requisition(purchase_requisition_id),
            )

        remediation_plan = self._create_remediation_plan_from_assessment(initial_assessment)
        if not apply_remediation:
            record_agent_activity(
                self.repository,
                event_type="manual_review_required",
                object_type="purchase_requisition",
                object_id=purchase_requisition_id,
                summary="ProcurementAgent created a remediation plan and stopped for manual review.",
                details={
                    "assessment_id": initial_assessment.assessment_id,
                    "remediation_plan_id": remediation_plan.remediation_plan_id,
                    "pending_actions": [action.model_dump() for action in remediation_plan.pending_actions],
                    "apply_remediation": False,
                },
            )
            return ProcurementOrchestrationResponse(
                initial_assessment=initial_assessment,
                remediation_plan=remediation_plan,
                applied_actions=[],
                final_assessment=initial_assessment,
                governed_retry_result=None,
                final_outcome="manual_review_required",
                agent_timeline=self._timeline_for_requisition(purchase_requisition_id),
            )

        applied_actions = self.apply_all_remediation_actions(remediation_plan.remediation_plan_id, applied_by)
        remediation_plan = self.repository.get_remediation_plan(remediation_plan.remediation_plan_id)
        final_assessment = self.assess_readiness(purchase_requisition_id)
        if not final_assessment.ready_for_po:
            record_agent_activity(
                self.repository,
                event_type="manual_review_required",
                object_type="purchase_requisition",
                object_id=purchase_requisition_id,
                summary="ProcurementAgent applied remediation but requisition still needs manual review.",
                details={
                    "assessment_id": final_assessment.assessment_id,
                    "missing_requirements": final_assessment.missing_requirements,
                    "apply_remediation": True,
                },
            )
            return ProcurementOrchestrationResponse(
                initial_assessment=initial_assessment,
                remediation_plan=remediation_plan,
                applied_actions=applied_actions,
                final_assessment=final_assessment,
                governed_retry_result=None,
                final_outcome="manual_review_required",
                agent_timeline=self._timeline_for_requisition(purchase_requisition_id),
            )

        governed_retry = self.retry_governed_purchase_order_after_remediation(
            purchase_requisition_id,
            governance=governance,
        )
        return ProcurementOrchestrationResponse(
            initial_assessment=initial_assessment,
            remediation_plan=remediation_plan,
            applied_actions=applied_actions,
            final_assessment=final_assessment,
            governed_retry_result=governed_retry,
            final_outcome=_remediated_retry_outcome(governed_retry),
            agent_timeline=self._timeline_for_requisition(purchase_requisition_id),
        )

    def suggest_remediation_for_blocked_action(self, blocked_action_id: str) -> dict:
        blocked_action = self.repository.get_blocked_action(blocked_action_id)
        if blocked_action is None:
            raise ValueError(f"Blocked action {blocked_action_id} was not found.")
        suggestions = []
        requirements = set(blocked_action.missing_requirements)
        if "approved_vendor_required" in requirements or "vendor_risk_approval_required" in requirements:
            suggestions.append("Complete vendor review and vendor risk approval.")
        if "budget_owner_approval_required" in requirements or "procurement_approval_required" in requirements:
            suggestions.append("Request and approve the missing procurement approvals.")
        if "evidence_required" in requirements:
            suggestions.append("Attach quote or business justification evidence.")
        if "budget_check_required" in requirements:
            suggestions.append("Check and reserve budget before retrying PO creation.")
        if not suggestions:
            suggestions.append("Review missing requirements and retry after controls are satisfied.")
        return {
            "blocked_action_id": blocked_action_id,
            "suggestions": suggestions,
            "status": blocked_action.review_status,
        }

    def _create_remediation_plan_from_assessment(self, assessment):
        plan = create_remediation_plan_from_assessment(self.repository, assessment)
        record_agent_activity(
            self.repository,
            event_type="remediation_plan_created",
            object_type="purchase_requisition",
            object_id=assessment.purchase_requisition_id,
            summary="ProcurementAgent created a deterministic remediation plan.",
            details={
                "assessment_id": assessment.assessment_id,
                "remediation_plan_id": plan.remediation_plan_id,
                "required_actions": [action.model_dump() for action in plan.required_actions],
            },
        )
        return plan

    def _timeline_for_requisition(self, purchase_requisition_id: str):
        return [
            event
            for event in self.repository.list_agent_activities()
            if (
                event.object_type == "purchase_requisition"
                and event.object_id == purchase_requisition_id
            )
            or event.details.get("purchase_requisition_id") == purchase_requisition_id
        ]


def _value(result, key: str):
    if isinstance(result, dict):
        return result.get(key)
    return getattr(result, key, None)


def _decision(result):
    agent_blackbox_result = _value(result, "agent_blackbox_result")
    if isinstance(agent_blackbox_result, dict):
        return agent_blackbox_result.get("decision")
    return getattr(agent_blackbox_result, "decision", None)


def _ready_retry_outcome(result) -> str:
    if _value(result, "final_outcome") == "governance_unavailable":
        return "governance_unavailable"
    if _value(result, "can_execute"):
        return "ready_no_remediation_needed"
    return "manual_review_required"


def _remediated_retry_outcome(result) -> str:
    if _value(result, "final_outcome") == "governance_unavailable":
        return "governance_unavailable"
    if _value(result, "can_execute"):
        return "remediation_applied_and_governed_allowed"
    return "remediation_applied_but_governed_blocked"
