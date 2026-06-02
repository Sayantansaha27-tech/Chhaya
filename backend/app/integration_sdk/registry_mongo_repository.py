"""MongoDB repository for external integration registry definitions."""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

from shared.mongodb.client import get_mongo_database
from shared.mongodb.indexes import ensure_agent_blackbox_indexes
from shared.mongodb.serialization import mongo_safe_document, without_mongo_id

from backend.app.integration_sdk.registry_models import (
    ExternalAgentRegistration,
    ExternalPolicyRegistration,
    ExternalRegistryBucketStatus,
    ExternalRegistryStatusResponse,
    ExternalToolRegistration,
)


class MongoExternalRegistryRepository:
    storage_mode = "mongodb"

    def __init__(self, db=None) -> None:
        self.db = db if db is not None else get_mongo_database()
        ensure_agent_blackbox_indexes(self.db)
        self.agents = self.db["abb_external_agents"]
        self.tools = self.db["abb_external_tools"]
        self.policies = self.db["abb_external_policies"]
        self.events = self.db["abb_registry_events"]

    def save_agent(self, agent_registration: ExternalAgentRegistration) -> ExternalAgentRegistration:
        return self._save(
            self.agents,
            agent_registration,
            ExternalAgentRegistration,
            key={"source_system_id": agent_registration.source_system_id, "agent_id": agent_registration.agent_id},
            event_type="agent_registered",
            entity_id=agent_registration.agent_id,
        )

    def save_tool(self, tool_registration: ExternalToolRegistration) -> ExternalToolRegistration:
        return self._save(
            self.tools,
            tool_registration,
            ExternalToolRegistration,
            key={"source_system_id": tool_registration.source_system_id, "tool_id": tool_registration.tool_id},
            event_type="tool_registered",
            entity_id=tool_registration.tool_id,
        )

    def save_policy(self, policy_registration: ExternalPolicyRegistration) -> ExternalPolicyRegistration:
        return self._save(
            self.policies,
            policy_registration,
            ExternalPolicyRegistration,
            key={"source_system_id": policy_registration.source_system_id, "policy_id": policy_registration.policy_id},
            event_type="policy_registered",
            entity_id=policy_registration.policy_id,
        )

    def list_agents(self) -> list[ExternalAgentRegistration]:
        return self._list(self.agents, ExternalAgentRegistration)

    def list_tools(self) -> list[ExternalToolRegistration]:
        return self._list(self.tools, ExternalToolRegistration)

    def list_policies(self) -> list[ExternalPolicyRegistration]:
        return self._list(self.policies, ExternalPolicyRegistration)

    def get_agent(self, agent_id: str) -> ExternalAgentRegistration | None:
        document = self.agents.find_one({"agent_id": agent_id})
        return ExternalAgentRegistration.model_validate(without_mongo_id(document)) if document else None

    def get_tool(self, tool_id: str) -> ExternalToolRegistration | None:
        document = self.tools.find_one({"tool_id": tool_id})
        return ExternalToolRegistration.model_validate(without_mongo_id(document)) if document else None

    def get_policy(self, policy_id: str) -> ExternalPolicyRegistration | None:
        document = self.policies.find_one({"policy_id": policy_id})
        return ExternalPolicyRegistration.model_validate(without_mongo_id(document)) if document else None

    def status(self) -> ExternalRegistryStatusResponse:
        agents = self.list_agents()
        tools = self.list_tools()
        policies = self.list_policies()
        return ExternalRegistryStatusResponse(
            storage_mode="mongodb",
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

    def _save(self, collection, registration, model_class, *, key: dict[str, str], event_type: str, entity_id: str):
        existing = collection.find_one(key)
        document = mongo_safe_document(registration)
        if existing:
            document["registration_id"] = existing["registration_id"]
            document["created_at"] = existing["created_at"]
        collection.update_one(key, {"$set": document}, upsert=True)
        self.events.insert_one(
            {
                "event_type": event_type,
                "source_system_id": registration.source_system_id,
                "entity_id": entity_id,
                "created_at": datetime.now(timezone.utc).isoformat(),
            }
        )
        saved = collection.find_one(key)
        return model_class.model_validate(without_mongo_id(saved))

    def _list(self, collection, model_class) -> list:
        return [
            model_class.model_validate(without_mongo_id(document))
            for document in collection.find({})
        ]
