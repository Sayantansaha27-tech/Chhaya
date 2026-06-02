"""Integration SDK API routes."""

from __future__ import annotations

from fastapi import APIRouter

from backend.app.api.routes.serialization import public_payload
from backend.app.integration_sdk.client import BlackBoxClient
from backend.app.integration_sdk.examples import odoo_example_payload, stripe_example_payload
from backend.app.integration_sdk.models import AdapterRegistrationRequest, GuardrailEvaluationRequest
from backend.app.integration_sdk.registry_merge import build_merged_registry_status
from backend.app.integration_sdk.registry_models import (
    ExternalAgentRegistrationRequest,
    ExternalPolicyRegistrationRequest,
    ExternalRegistryListResponse,
    ExternalToolRegistrationRequest,
)
from backend.app.integration_sdk.registry_service import ExternalRegistryService


router = APIRouter(prefix="/integrations")


@router.get("/health")
def integrations_health() -> dict:
    return {
        "status": "ok",
        "service": "agent-blackbox-integration-sdk",
        "supported_modes": ["business_adapter", "tool_guardrail"],
        "core_runtime_available": True,
    }


@router.post("/tool-attempts/evaluate")
def evaluate_tool_attempt(request: GuardrailEvaluationRequest):
    response = BlackBoxClient().evaluate_tool_attempt(request)
    return public_payload(response)


@router.post("/adapters/register")
def register_adapter(request: AdapterRegistrationRequest):
    response = BlackBoxClient().register_adapter(request)
    return public_payload(response)


@router.post("/agents/register")
def register_external_agent(request: ExternalAgentRegistrationRequest):
    response = ExternalRegistryService().register_external_agent(request)
    return public_payload(response)


@router.post("/tools/register")
def register_external_tool(request: ExternalToolRegistrationRequest):
    response = ExternalRegistryService().register_external_tool(request)
    return public_payload(response)


@router.post("/policies/register")
def register_external_policy(request: ExternalPolicyRegistrationRequest):
    response = ExternalRegistryService().register_external_policy(request)
    return public_payload(response)


@router.get("/registry/status")
def external_registry_status():
    service = ExternalRegistryService()
    payload = service.get_external_registry_status().model_dump(mode="json")
    payload["merged_registries"] = build_merged_registry_status()
    return public_payload(payload)


@router.get("/registry/agents")
def list_external_agents():
    agents = [agent.model_dump(mode="json") for agent in ExternalRegistryService().list_external_agents()]
    return public_payload(ExternalRegistryListResponse(count=len(agents), items=agents))


@router.get("/registry/tools")
def list_external_tools():
    tools = [tool.model_dump(mode="json") for tool in ExternalRegistryService().list_external_tools()]
    return public_payload(ExternalRegistryListResponse(count=len(tools), items=tools))


@router.get("/registry/policies")
def list_external_policies():
    policies = [policy.model_dump(mode="json") for policy in ExternalRegistryService().list_external_policies()]
    return public_payload(ExternalRegistryListResponse(count=len(policies), items=policies))


@router.get("/examples/odoo")
def odoo_example() -> dict:
    return public_payload(odoo_example_payload())


@router.get("/examples/stripe")
def stripe_example() -> dict:
    return public_payload(stripe_example_payload())
