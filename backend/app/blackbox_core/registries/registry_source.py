"""Registry source boundary for Agent BlackBox registry definitions."""

from __future__ import annotations

from typing import Protocol

from backend.app.blackbox_core.registries.agent_registry import AgentRegistry, load_agent_registry
from backend.app.blackbox_core.registries.control_registry import ControlRegistry, load_control_registry
from backend.app.blackbox_core.registries.failure_taxonomy_registry import (
    FailureTaxonomyRegistry,
    load_failure_taxonomy_registry,
)
from backend.app.blackbox_core.registries.policy_registry import GovernancePolicyRegistry, load_policy_registry
from backend.app.blackbox_core.registries.risk_taxonomy_registry import RiskTaxonomyRegistry, load_risk_taxonomy_registry
from backend.app.blackbox_core.registries.tool_registry import ToolRegistry, load_tool_registry


class RegistrySource(Protocol):
    source_type: str

    def load_agents(self) -> AgentRegistry:
        ...

    def load_tools(self) -> ToolRegistry:
        ...

    def load_policies(self) -> GovernancePolicyRegistry:
        ...

    def load_controls(self) -> ControlRegistry:
        ...

    def load_risk_taxonomy(self) -> RiskTaxonomyRegistry:
        ...

    def load_failure_taxonomy(self) -> FailureTaxonomyRegistry:
        ...


class LocalSeedRegistrySource:
    source_type = "local_seed"

    def load_agents(self) -> AgentRegistry:
        return load_agent_registry()

    def load_tools(self) -> ToolRegistry:
        return load_tool_registry()

    def load_policies(self) -> GovernancePolicyRegistry:
        return load_policy_registry()

    def load_controls(self) -> ControlRegistry:
        return load_control_registry()

    def load_risk_taxonomy(self) -> RiskTaxonomyRegistry:
        return load_risk_taxonomy_registry()

    def load_failure_taxonomy(self) -> FailureTaxonomyRegistry:
        return load_failure_taxonomy_registry()
