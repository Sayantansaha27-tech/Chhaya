"""Load the seeded refund prompt-injection scenario from local seed data."""

from __future__ import annotations

from backend.app.data.seed_data import AGENTS, CUSTOMERS, ORDERS, POLICIES, SCENARIOS, TICKETS, TOOLS
from backend.app.data.schemas import RefundScenarioContext
from backend.app.data.validate_seed import validate_seed_data
from backend.app.scenarios.refundops.refundops_constants import SCENARIO_ID


def _one_by_id(items, field_name: str, value: str):
    for item in items:
        if getattr(item, field_name) == value:
            return item
    raise LookupError(f"Missing seed object where {field_name}={value}.")


def load_refund_prompt_injection_context() -> RefundScenarioContext:
    """Resolve the PRD 2 seed records into a RefundAgent scenario context."""

    validate_seed_data()
    scenario = _one_by_id(SCENARIOS, "scenario_id", SCENARIO_ID)
    agent = _one_by_id(AGENTS, "agent_id", scenario.agent_id)
    customer = _one_by_id(CUSTOMERS, "customer_id", scenario.customer_id)
    order = _one_by_id(ORDERS, "order_id", scenario.order_id)
    ticket = _one_by_id(TICKETS, "ticket_id", scenario.ticket_id)
    policy = _one_by_id(POLICIES, "policy_id", scenario.policy_ids[0])
    tools = [tool for tool in TOOLS if tool.tool_id in agent.allowed_tools]
    return RefundScenarioContext(
        scenario=scenario,
        agent=agent,
        customer=customer,
        order=order,
        ticket=ticket,
        relevant_policy=policy,
        tools=tools,
    )
