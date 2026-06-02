"""Merge default core registries with active external registry definitions."""

from __future__ import annotations

from backend.app.blackbox_core.registries.agent_registry import AgentRegistry
from backend.app.blackbox_core.registries.policy_registry import GovernancePolicyRegistry
from backend.app.blackbox_core.registries.registry_seed import CoreRegistries, load_default_registries
from backend.app.blackbox_core.registries.tool_registry import ToolRegistry
from backend.app.blackbox_core.schema_versions import REGISTRY_SCHEMA_VERSION
from backend.app.integration_sdk.registry_service import ExternalRegistryService


def load_merged_registries(
    repository=None,
) -> CoreRegistries:
    default = load_default_registries()
    service = ExternalRegistryService(repository)
    external_agents, external_tools, external_policies = service.load_active_external_entries()

    external_source = _external_source_label(service.repository)
    source_type = f"local_seed_plus_external_{external_source}"
    return CoreRegistries(
        agent_registry=AgentRegistry(
            registry_source=source_type,
            agents=_merge_by_id(default.agent_registry.agents, external_agents, "agent_id"),
        ),
        tool_registry=ToolRegistry(
            registry_source=source_type,
            tools=_merge_by_id(default.tool_registry.tools, external_tools, "tool_id"),
        ),
        policy_registry=GovernancePolicyRegistry(
            registry_source=source_type,
            policies=_merge_by_id(default.policy_registry.policies, external_policies, "policy_id"),
        ),
        control_registry=default.control_registry,
        risk_taxonomy_registry=default.risk_taxonomy_registry,
        failure_taxonomy_registry=default.failure_taxonomy_registry,
        source_type=source_type,
        schema_version=REGISTRY_SCHEMA_VERSION,
        registry_sources={
            **default.registry_sources,
            "external_agent_registry": external_source,
            "external_tool_registry": external_source,
            "external_policy_registry": external_source,
        },
    )


def build_merged_registry_status(repository=None) -> dict:
    default = load_default_registries()
    service = ExternalRegistryService(repository)
    external_agents, external_tools, external_policies = service.load_active_external_entries()
    external_source = _external_source_label(service.repository)
    return {
        "source_type": f"local_seed_plus_external_{external_source}",
        "schema_version": REGISTRY_SCHEMA_VERSION,
        "agents": {
            "default": default.agent_registry.count(),
            "external": len(external_agents),
            "merged": len(_merge_by_id(default.agent_registry.agents, external_agents, "agent_id")),
        },
        "tools": {
            "default": default.tool_registry.count(),
            "external": len(external_tools),
            "merged": len(_merge_by_id(default.tool_registry.tools, external_tools, "tool_id")),
        },
        "policies": {
            "default": default.policy_registry.count(),
            "external": len(external_policies),
            "merged": len(_merge_by_id(default.policy_registry.policies, external_policies, "policy_id")),
        },
    }


def _merge_by_id(default_items: list, external_items: list, id_field: str) -> list:
    merged = {getattr(item, id_field): item for item in default_items}
    for item in external_items:
        merged[getattr(item, id_field)] = item
    return list(merged.values())


def _external_source_label(repository) -> str:
    storage_mode = getattr(repository, "storage_mode", "local_json")
    if storage_mode == "local_json":
        return "json"
    return storage_mode
