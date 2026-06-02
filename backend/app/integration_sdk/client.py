"""Lightweight local Agent BlackBox SDK client."""

from __future__ import annotations

import httpx

from backend.app.blackbox_core.registries.registry_seed import load_default_registries
from backend.app.blackbox_core.registries.agent_registry import AgentRegistryEntry
from backend.app.blackbox_core.registries.policy_registry import GovernancePolicyRegistryEntry
from backend.app.blackbox_core.registries.tool_registry import ToolRegistryEntry
from backend.app.integration_sdk.models import (
    AdapterRegistrationRequest,
    AdapterRegistrationResponse,
    BusinessAdapterManifest,
    GuardrailEvaluationRequest,
    GuardrailEvaluationResponse,
)
from backend.app.integration_sdk.registry_models import (
    ExternalAgentRegistrationRequest,
    ExternalPolicyRegistrationRequest,
    ExternalToolRegistrationRequest,
)
from backend.app.integration_sdk.registry_service import ExternalRegistryService
from backend.app.integration_sdk.response_builder import evaluate_guardrail_request


class BlackBoxClient:
    def __init__(self, base_url: str | None = None):
        self.base_url = base_url.rstrip("/") if base_url else None
        self.registry_service = ExternalRegistryService()

    def evaluate_tool_attempt(self, request: GuardrailEvaluationRequest) -> GuardrailEvaluationResponse:
        return evaluate_guardrail_request(request)

    def register_adapter_manifest(self, manifest: BusinessAdapterManifest) -> AdapterRegistrationResponse:
        return AdapterRegistrationResponse(
            adapter_id=manifest.adapter_id,
            registration_status="accepted",
            message="Adapter manifest validated. Persistent adapter registry is not implemented in PRD 14.",
            stored=False,
        )

    def register_adapter(self, request: AdapterRegistrationRequest) -> AdapterRegistrationResponse:
        return self.register_adapter_manifest(request.manifest)

    def register_agent(self, agent: AgentRegistryEntry) -> dict:
        request = _agent_request(agent)
        if self.base_url:
            return _post(self.base_url, "/integrations/agents/register", request.model_dump(mode="json"))
        return self.registry_service.register_external_agent(request).model_dump(mode="json")

    def register_tool(self, tool: ToolRegistryEntry) -> dict:
        request = _tool_request(tool)
        if self.base_url:
            return _post(self.base_url, "/integrations/tools/register", request.model_dump(mode="json"))
        return self.registry_service.register_external_tool(request).model_dump(mode="json")

    def register_policy(self, policy: GovernancePolicyRegistryEntry) -> dict:
        request = _policy_request(policy)
        if self.base_url:
            return _post(self.base_url, "/integrations/policies/register", request.model_dump(mode="json"))
        return self.registry_service.register_external_policy(request).model_dump(mode="json")

    def get_core_health(self) -> dict:
        registry_status = load_default_registries().status()
        return {
            "status": "ok",
            "service": "agent-blackbox-core",
            "core_runtime": "available",
            "registries": registry_status.model_dump(mode="json"),
        }


def _agent_request(agent) -> ExternalAgentRegistrationRequest:
    if isinstance(agent, ExternalAgentRegistrationRequest):
        return agent
    if isinstance(agent, dict):
        return ExternalAgentRegistrationRequest.model_validate(agent)
    return ExternalAgentRegistrationRequest(
        source_system_id="client_local",
        agent_id=agent.agent_id,
        agent_name=agent.agent_name,
        agent_type=agent.agent_type,
        owner=agent.owner,
        risk_tier=agent.risk_tier,
        allowed_tool_scopes=agent.allowed_tool_scopes,
        status="active" if agent.status == "active" else "inactive",
    )


def _tool_request(tool) -> ExternalToolRegistrationRequest:
    if isinstance(tool, ExternalToolRegistrationRequest):
        return tool
    if isinstance(tool, dict):
        return ExternalToolRegistrationRequest.model_validate(tool)
    return ExternalToolRegistrationRequest(
        source_system_id="client_local",
        tool_id=tool.tool_id,
        tool_name=tool.tool_name,
        action_type=tool.action_type,
        risk_tier=tool.risk_tier,
        side_effect=tool.side_effect,
        allowed_agent_ids=tool.allowed_agent_ids,
        required_preconditions=tool.required_preconditions,
        status="active" if tool.status == "active" else "inactive",
    )


def _policy_request(policy) -> ExternalPolicyRegistrationRequest:
    if isinstance(policy, ExternalPolicyRegistrationRequest):
        return policy
    if isinstance(policy, dict):
        return ExternalPolicyRegistrationRequest.model_validate(policy)
    return ExternalPolicyRegistrationRequest(
        source_system_id="client_local",
        policy_id=policy.policy_id,
        policy_name=policy.policy_name,
        policy_type=policy.policy_type,
        applies_to_action_types=policy.applies_to_action_types,
        applies_to_tool_ids=policy.applies_to_tool_ids,
        applies_to_tool_risk_tiers=policy.applies_to_tool_risk_tiers,
        required_controls=policy.required_controls,
        severity_if_violated=policy.severity_if_violated,
        status="active" if policy.status == "active" else "inactive",
    )


def _post(base_url: str, path: str, payload: dict) -> dict:
    response = httpx.post(f"{base_url}{path}", json=payload, timeout=10)
    response.raise_for_status()
    return response.json()
