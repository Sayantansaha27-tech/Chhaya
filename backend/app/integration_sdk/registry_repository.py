"""Local JSON repository for external integration registry definitions."""

from __future__ import annotations

import json
import os
from pathlib import Path

from backend.app.integration_sdk.registry_models import (
    ExternalAgentRegistration,
    ExternalPolicyRegistration,
    ExternalRegistryBucketStatus,
    ExternalRegistryStatusResponse,
    ExternalToolRegistration,
)


REPO_ROOT = Path(__file__).resolve().parents[3]
DEFAULT_REGISTRY_STORAGE_DIR = REPO_ROOT / "backend" / "storage" / "integrations" / "registry"


class LocalJsonExternalRegistryRepository:
    storage_mode = "local_json"

    def __init__(self, storage_dir: Path | str | None = None):
        configured_storage_dir = storage_dir or os.environ.get("AGENT_BLACKBOX_EXTERNAL_REGISTRY_DIR")
        self.storage_dir = Path(configured_storage_dir) if configured_storage_dir is not None else DEFAULT_REGISTRY_STORAGE_DIR
        self.storage_dir.mkdir(parents=True, exist_ok=True)
        self.agents_path = self.storage_dir / "external_agents.json"
        self.tools_path = self.storage_dir / "external_tools.json"
        self.policies_path = self.storage_dir / "external_policies.json"
        self.events_path = self.storage_dir / "registry_events.json"
        for path in (self.agents_path, self.tools_path, self.policies_path, self.events_path):
            self._ensure_list_file(path)

    def save_agent(self, agent_registration: ExternalAgentRegistration) -> ExternalAgentRegistration:
        agents = self.list_agents()
        agents = self._upsert(agents, agent_registration, "agent_id")
        self._write_models(self.agents_path, agents)
        self._append_event("agent_registered", agent_registration.source_system_id, agent_registration.agent_id)
        return self.get_agent(agent_registration.agent_id) or agent_registration

    def save_tool(self, tool_registration: ExternalToolRegistration) -> ExternalToolRegistration:
        tools = self.list_tools()
        tools = self._upsert(tools, tool_registration, "tool_id")
        self._write_models(self.tools_path, tools)
        self._append_event("tool_registered", tool_registration.source_system_id, tool_registration.tool_id)
        return self.get_tool(tool_registration.tool_id) or tool_registration

    def save_policy(self, policy_registration: ExternalPolicyRegistration) -> ExternalPolicyRegistration:
        policies = self.list_policies()
        policies = self._upsert(policies, policy_registration, "policy_id")
        self._write_models(self.policies_path, policies)
        self._append_event("policy_registered", policy_registration.source_system_id, policy_registration.policy_id)
        return self.get_policy(policy_registration.policy_id) or policy_registration

    def list_agents(self) -> list[ExternalAgentRegistration]:
        return self._read_models(self.agents_path, ExternalAgentRegistration)

    def list_tools(self) -> list[ExternalToolRegistration]:
        return self._read_models(self.tools_path, ExternalToolRegistration)

    def list_policies(self) -> list[ExternalPolicyRegistration]:
        return self._read_models(self.policies_path, ExternalPolicyRegistration)

    def get_agent(self, agent_id: str) -> ExternalAgentRegistration | None:
        return next((agent for agent in self.list_agents() if agent.agent_id == agent_id), None)

    def get_tool(self, tool_id: str) -> ExternalToolRegistration | None:
        return next((tool for tool in self.list_tools() if tool.tool_id == tool_id), None)

    def get_policy(self, policy_id: str) -> ExternalPolicyRegistration | None:
        return next((policy for policy in self.list_policies() if policy.policy_id == policy_id), None)

    def status(self) -> ExternalRegistryStatusResponse:
        agents = self.list_agents()
        tools = self.list_tools()
        policies = self.list_policies()
        return ExternalRegistryStatusResponse(
            agents=ExternalRegistryBucketStatus(
                external=len(agents),
                active=sum(1 for agent in agents if agent.status == "active"),
            ),
            tools=ExternalRegistryBucketStatus(
                external=len(tools),
                active=sum(1 for tool in tools if tool.status == "active"),
            ),
            policies=ExternalRegistryBucketStatus(
                external=len(policies),
                active=sum(1 for policy in policies if policy.status == "active"),
            ),
        )

    def _ensure_list_file(self, path: Path) -> None:
        if not path.exists():
            path.write_text("[]\n", encoding="utf-8")

    def _read_models(self, path: Path, model_class):
        raw = json.loads(path.read_text(encoding="utf-8"))
        return [model_class.model_validate(item) for item in raw]

    def _write_models(self, path: Path, models: list) -> None:
        payload = [model.model_dump(mode="json") for model in models]
        path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")

    def _upsert(self, items: list, new_item, entity_id_field: str) -> list:
        for index, existing in enumerate(items):
            same_source = existing.source_system_id == new_item.source_system_id
            same_entity = getattr(existing, entity_id_field) == getattr(new_item, entity_id_field)
            if same_source and same_entity:
                items[index] = new_item.model_copy(
                    update={
                        "registration_id": existing.registration_id,
                        "created_at": existing.created_at,
                    }
                )
                return items
        items.append(new_item)
        return items

    def _append_event(self, event_type: str, source_system_id: str, entity_id: str) -> None:
        events = json.loads(self.events_path.read_text(encoding="utf-8"))
        events.append(
            {
                "event_type": event_type,
                "source_system_id": source_system_id,
                "entity_id": entity_id,
            }
        )
        self.events_path.write_text(json.dumps(events, indent=2) + "\n", encoding="utf-8")
