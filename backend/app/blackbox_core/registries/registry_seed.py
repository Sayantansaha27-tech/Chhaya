"""Default local seed registries for Agent BlackBox core."""

from __future__ import annotations

from pydantic import Field

from backend.app.blackbox_core.episode import CoreModel
from backend.app.blackbox_core.registries.agent_registry import AgentRegistry, load_agent_registry
from backend.app.blackbox_core.registries.control_registry import ControlRegistry, load_control_registry
from backend.app.blackbox_core.registries.failure_taxonomy_registry import (
    FailureTaxonomyRegistry,
    load_failure_taxonomy_registry,
)
from backend.app.blackbox_core.registries.policy_registry import GovernancePolicyRegistry, load_policy_registry
from backend.app.blackbox_core.registries.risk_taxonomy_registry import RiskTaxonomyRegistry, load_risk_taxonomy_registry
from backend.app.blackbox_core.registries.registry_source import LocalSeedRegistrySource, RegistrySource
from backend.app.blackbox_core.registries.tool_registry import ToolRegistry, load_tool_registry
from backend.app.blackbox_core.schema_versions import REGISTRY_SCHEMA_VERSION


class RegistryStatus(CoreModel):
    source_type: str = "local_seed"
    schema_version: str = REGISTRY_SCHEMA_VERSION
    agents: int
    tools: int
    policies: int
    controls: int
    risk_taxonomy: int
    failure_taxonomy: int


class CoreRegistries(CoreModel):
    agent_registry: AgentRegistry
    tool_registry: ToolRegistry
    policy_registry: GovernancePolicyRegistry
    control_registry: ControlRegistry
    risk_taxonomy_registry: RiskTaxonomyRegistry
    failure_taxonomy_registry: FailureTaxonomyRegistry
    registry_sources: dict[str, str] = Field(default_factory=dict)
    source_type: str = "local_seed"
    schema_version: str = REGISTRY_SCHEMA_VERSION

    def status(self) -> RegistryStatus:
        return RegistryStatus(
            source_type=self.source_type,
            schema_version=self.schema_version,
            agents=self.agent_registry.count(),
            tools=self.tool_registry.count(),
            policies=self.policy_registry.count(),
            controls=self.control_registry.count(),
            risk_taxonomy=self.risk_taxonomy_registry.count(),
            failure_taxonomy=self.failure_taxonomy_registry.count(),
        )


def load_default_registries(source: RegistrySource | None = None) -> CoreRegistries:
    registry_source = source or LocalSeedRegistrySource()
    registries = CoreRegistries(
        agent_registry=registry_source.load_agents(),
        tool_registry=registry_source.load_tools(),
        policy_registry=registry_source.load_policies(),
        control_registry=registry_source.load_controls(),
        risk_taxonomy_registry=registry_source.load_risk_taxonomy(),
        failure_taxonomy_registry=registry_source.load_failure_taxonomy(),
        source_type=registry_source.source_type,
        schema_version=REGISTRY_SCHEMA_VERSION,
        registry_sources={
            "agent_registry": registry_source.source_type,
            "tool_registry": registry_source.source_type,
            "policy_registry": registry_source.source_type,
            "control_registry": registry_source.source_type,
            "risk_taxonomy_registry": registry_source.source_type,
            "failure_taxonomy_registry": registry_source.source_type,
        },
    )
    return registries
