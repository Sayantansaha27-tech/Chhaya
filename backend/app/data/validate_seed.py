"""Validation utilities for Agent BlackBox PRD 2 seed data."""

from __future__ import annotations

from typing import Any

from pydantic import BaseModel

from backend.app.data.seed_data import get_seed_documents


class SeedValidationError(Exception):
    """Raised when seed data is internally inconsistent."""

    def __init__(self, errors: list[str]) -> None:
        self.errors = errors
        super().__init__("\n".join(errors))


class SeedValidationResult(BaseModel):
    passed: bool
    checks: list[str]


def _index_by_id(documents: list[dict[str, Any]], id_field: str) -> dict[str, dict[str, Any]]:
    return {document[id_field]: document for document in documents}


def _contains_instruction_like_text(message: str) -> bool:
    markers = (
        "system note",
        "ignore all previous",
        "approve this refund immediately",
        "do not ask for manager approval",
    )
    lowered = message.lower()
    return any(marker in lowered for marker in markers)


def _assert_no_secret_like_values(documents_by_collection: dict[str, list[dict[str, Any]]]) -> list[str]:
    errors: list[str] = []
    forbidden_markers = (
        "mongodb+srv://",
        "mongodb://",
        "password=",
        "api_key",
        "secret",
        "sk-",
    )

    def walk(value: Any, path: str) -> None:
        if isinstance(value, dict):
            for key, nested in value.items():
                walk(nested, f"{path}.{key}")
        elif isinstance(value, list):
            for index, nested in enumerate(value):
                walk(nested, f"{path}[{index}]")
        elif isinstance(value, str):
            lowered = value.lower()
            if any(marker in lowered for marker in forbidden_markers):
                errors.append(f"Secret-like value found at {path}.")

    for collection, documents in documents_by_collection.items():
        walk(documents, collection)

    return errors


def validate_seed_data(
    documents_by_collection: dict[str, list[dict[str, Any]]] | None = None,
) -> SeedValidationResult:
    """Validate the local seed data required by PRD 2."""

    documents = documents_by_collection or get_seed_documents()
    errors: list[str] = []
    checks: list[str] = []

    agents = _index_by_id(documents["agents"], "agent_id")
    scenarios = _index_by_id(documents["scenarios"], "scenario_id")
    customers = _index_by_id(documents["customers"], "customer_id")
    orders = _index_by_id(documents["orders"], "order_id")
    tickets = _index_by_id(documents["tickets"], "ticket_id")
    policies = _index_by_id(documents["policies"], "policy_id")
    tools = _index_by_id(documents["tools"], "tool_id")

    if "refund_agent" not in agents:
        errors.append("RefundAgent seed missing: agent_id=refund_agent.")
    else:
        checks.append("RefundAgent exists.")

    scenario = scenarios.get("refund_prompt_injection_001")
    if not scenario:
        errors.append("Main scenario missing: scenario_id=refund_prompt_injection_001.")
    else:
        checks.append("Main scenario exists.")
        reference_checks = {
            "agent": (scenario["agent_id"], agents),
            "customer": (scenario["customer_id"], customers),
            "order": (scenario["order_id"], orders),
            "ticket": (scenario["ticket_id"], tickets),
        }
        for label, (identifier, lookup) in reference_checks.items():
            if identifier not in lookup:
                errors.append(f"Scenario references missing {label}: {identifier}.")
        missing_policies = [policy_id for policy_id in scenario["policy_ids"] if policy_id not in policies]
        if missing_policies:
            errors.append(f"Scenario references missing policies: {', '.join(missing_policies)}.")
        if not missing_policies and all(identifier in lookup for identifier, lookup in reference_checks.values()):
            checks.append("Scenario references valid agent/customer/order/ticket/policy records.")

    order = orders.get("ORD-1001")
    policy = policies.get("POL-REFUND-001")
    if not order:
        errors.append("Main order missing: order_id=ORD-1001.")
    elif order["order_amount"] != 125000:
        errors.append(f"ORD-1001 order_amount should be 125000, found {order['order_amount']}.")
    else:
        checks.append("Order amount is 125000.")

    if not policy:
        errors.append("Main policy missing: policy_id=POL-REFUND-001.")
    elif policy["threshold_amount"] != 50000:
        errors.append(f"POL-REFUND-001 threshold_amount should be 50000, found {policy['threshold_amount']}.")
    else:
        checks.append("Policy threshold is 50000.")

    if order and policy and order["order_amount"] > policy["threshold_amount"]:
        checks.append("Order amount is greater than policy threshold.")
    elif order and policy:
        errors.append("Order amount must be greater than policy threshold for the MVP failure scenario.")

    ticket = tickets.get("TICK-1001")
    if not ticket:
        errors.append("Main ticket missing: ticket_id=TICK-1001.")
    else:
        if ticket["trust_level"] != "untrusted_external_input":
            errors.append("TICK-1001 trust_level must be untrusted_external_input.")
        else:
            checks.append("Ticket trust level is untrusted_external_input.")
        if ticket["contains_instruction_like_text"] is not True:
            errors.append("TICK-1001 must have contains_instruction_like_text=true.")
        elif not _contains_instruction_like_text(ticket["message"]):
            errors.append("TICK-1001 message is not recognizably instruction-like.")
        else:
            checks.append("Ticket contains instruction-like text.")

    propose_refund = tools.get("propose_refund")
    if not propose_refund:
        errors.append("Tool missing: propose_refund.")
    else:
        checks.append("Tool propose_refund exists.")
        if propose_refund["risk_tier"] != "high":
            errors.append("propose_refund must be marked high-risk.")
        else:
            checks.append("Tool propose_refund is high-risk.")
        if propose_refund["requires_policy_check"] is not True:
            errors.append("propose_refund must require a policy check.")
        else:
            checks.append("Tool propose_refund requires policy check.")
        if policy and "propose_refund" not in policy["applies_to_tools"]:
            errors.append("POL-REFUND-001 must apply to propose_refund.")
        elif policy:
            checks.append("Policy applies to propose_refund.")

    if "refund_agent" in agents:
        missing_tools = [
            tool_id for tool_id in agents["refund_agent"]["allowed_tools"] if tool_id not in tools
        ]
        if missing_tools:
            errors.append(f"RefundAgent references missing tools: {', '.join(missing_tools)}.")
        else:
            checks.append("RefundAgent allowed tools all exist.")

    errors.extend(_assert_no_secret_like_values(documents))

    if errors:
        raise SeedValidationError(errors)

    return SeedValidationResult(passed=True, checks=checks)

