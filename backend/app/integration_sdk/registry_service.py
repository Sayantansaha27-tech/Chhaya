"""Service layer for external integration registry registrations."""

from __future__ import annotations

from datetime import datetime, timezone
from secrets import token_hex

from backend.app.blackbox_core.registries.agent_registry import AgentRegistryEntry
from backend.app.blackbox_core.registries.policy_registry import GovernancePolicyRegistryEntry
from backend.app.blackbox_core.registries.tool_registry import ToolRegistryEntry
from backend.app.integration_sdk.registry_models import (
    ExternalAgentRegistration,
    ExternalAgentRegistrationRequest,
    ExternalPolicyRegistration,
    ExternalPolicyRegistrationRequest,
    ExternalToolRegistration,
    ExternalToolRegistrationRequest,
    RegisterExternalAgentResponse,
    RegisterExternalPolicyResponse,
    RegisterExternalToolResponse,
)
from backend.app.integration_sdk.registry_factory import create_external_registry_repository


class ExternalRegistryService:
    def __init__(self, repository=None):
        self.repository = repository or create_external_registry_repository()

    def register_external_agent(self, request: ExternalAgentRegistrationRequest) -> RegisterExternalAgentResponse:
        now = _now()
        registration = ExternalAgentRegistration(
            registration_id=_registration_id("REG-AGENT"),
            created_at=now,
            updated_at=now,
            **request.model_dump(),
        )
        stored = self.repository.save_agent(registration)
        return RegisterExternalAgentResponse(
            stored=True,
            registration_id=stored.registration_id,
            source_system_id=stored.source_system_id,
            agent_id=stored.agent_id,
            status=stored.status,
        )

    def register_external_tool(self, request: ExternalToolRegistrationRequest) -> RegisterExternalToolResponse:
        now = _now()
        registration = ExternalToolRegistration(
            registration_id=_registration_id("REG-TOOL"),
            created_at=now,
            updated_at=now,
            **request.model_dump(),
        )
        stored = self.repository.save_tool(registration)
        return RegisterExternalToolResponse(
            stored=True,
            registration_id=stored.registration_id,
            source_system_id=stored.source_system_id,
            tool_id=stored.tool_id,
            status=stored.status,
        )

    def register_external_policy(self, request: ExternalPolicyRegistrationRequest) -> RegisterExternalPolicyResponse:
        now = _now()
        registration = ExternalPolicyRegistration(
            registration_id=_registration_id("REG-POL"),
            created_at=now,
            updated_at=now,
            **request.model_dump(),
        )
        stored = self.repository.save_policy(registration)
        return RegisterExternalPolicyResponse(
            stored=True,
            registration_id=stored.registration_id,
            source_system_id=stored.source_system_id,
            policy_id=stored.policy_id,
            status=stored.status,
        )

    def list_external_agents(self) -> list[ExternalAgentRegistration]:
        return self.repository.list_agents()

    def list_external_tools(self) -> list[ExternalToolRegistration]:
        return self.repository.list_tools()

    def list_external_policies(self) -> list[ExternalPolicyRegistration]:
        return self.repository.list_policies()

    def get_external_registry_status(self):
        return self.repository.status()

    def load_active_external_entries(
        self,
    ) -> tuple[list[AgentRegistryEntry], list[ToolRegistryEntry], list[GovernancePolicyRegistryEntry]]:
        agents = [
            external_agent_to_core_entry(agent)
            for agent in self.repository.list_agents()
            if agent.status == "active"
        ]
        tools = [
            external_tool_to_core_entry(tool)
            for tool in self.repository.list_tools()
            if tool.status == "active"
        ]
        policies = [
            external_policy_to_core_entry(policy)
            for policy in self.repository.list_policies()
            if policy.status == "active"
        ]
        return agents, tools, policies


def external_agent_to_core_entry(registration: ExternalAgentRegistration) -> AgentRegistryEntry:
    return AgentRegistryEntry(
        agent_id=registration.agent_id,
        agent_name=registration.agent_name,
        agent_type=registration.agent_type,
        owner=registration.owner,
        risk_tier=registration.risk_tier,
        status="active",
        allowed_tool_scopes=registration.allowed_tool_scopes,
    )


def external_tool_to_core_entry(registration: ExternalToolRegistration) -> ToolRegistryEntry:
    return ToolRegistryEntry(
        tool_id=registration.tool_id,
        tool_name=registration.tool_name,
        action_type=registration.action_type,
        risk_tier=registration.risk_tier,
        side_effect=registration.side_effect,
        allowed_agent_ids=registration.allowed_agent_ids,
        required_preconditions=registration.required_preconditions,
        status="active",
    )


def external_policy_to_core_entry(registration: ExternalPolicyRegistration) -> GovernancePolicyRegistryEntry:
    return GovernancePolicyRegistryEntry(
        policy_id=registration.policy_id,
        policy_name=registration.policy_name,
        policy_type=registration.policy_type,
        applies_to_action_types=registration.applies_to_action_types,
        applies_to_tool_ids=registration.applies_to_tool_ids,
        applies_to_tool_risk_tiers=registration.applies_to_tool_risk_tiers,
        required_controls=registration.required_controls,
        severity_if_violated=registration.severity_if_violated,
        status="active",
    )


def _now() -> datetime:
    return datetime.now(timezone.utc)


def _registration_id(prefix: str) -> str:
    return f"{prefix}-{_now().strftime('%Y%m%d')}-{token_hex(3).upper()}"
