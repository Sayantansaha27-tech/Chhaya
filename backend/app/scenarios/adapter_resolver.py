"""Minimal scenario adapter resolver.

This is intentionally not a full registry. PRD 13 will replace or extend this
with registries for agents, business systems, scenarios, tools, and policies.
"""

from __future__ import annotations

from backend.app.contracts.scenario_adapter import ScenarioAdapterProtocol
from backend.app.scenarios.refundops.refundops_adapter import RefundOpsScenarioAdapter
from backend.app.scenarios.refundops.refundops_constants import SCENARIO_ID


class UnknownScenarioError(ValueError):
    """Raised when no ScenarioAdapter exists for a scenario ID."""


def get_scenario_adapter(scenario_id: str = SCENARIO_ID) -> ScenarioAdapterProtocol:
    if scenario_id == SCENARIO_ID:
        return RefundOpsScenarioAdapter()
    raise UnknownScenarioError(f"No ScenarioAdapter registered for scenario_id={scenario_id}")
