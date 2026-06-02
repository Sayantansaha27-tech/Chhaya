"""External integration registry models."""

from __future__ import annotations

from datetime import datetime
from typing import Literal

from pydantic import Field

from backend.app.blackbox_core.episode import CoreModel
from backend.app.blackbox_core.schema_versions import (
    EXTERNAL_AGENT_REGISTRATION_SCHEMA_VERSION,
    EXTERNAL_POLICY_REGISTRATION_SCHEMA_VERSION,
    EXTERNAL_REGISTRY_STATUS_SCHEMA_VERSION,
    EXTERNAL_TOOL_REGISTRATION_SCHEMA_VERSION,
)


ExternalRegistrationStatus = Literal["active", "inactive", "revoked"]
RiskTier = Literal["low", "medium", "high", "critical"]
Severity = Literal["low", "medium", "high", "critical"]


class ExternalAgentRegistrationRequest(CoreModel):
    source_system_id: str
    agent_id: str
    agent_name: str
    agent_type: str
    owner: str
    risk_tier: RiskTier
    allowed_tool_scopes: list[str] = Field(min_length=1)
    status: ExternalRegistrationStatus = "active"


class ExternalToolRegistrationRequest(CoreModel):
    source_system_id: str
    tool_id: str
    tool_name: str
    action_type: str
    risk_tier: RiskTier
    side_effect: bool
    allowed_agent_ids: list[str] = Field(default_factory=list)
    required_preconditions: list[str] = Field(default_factory=list)
    status: ExternalRegistrationStatus = "active"


class ExternalPolicyRegistrationRequest(CoreModel):
    source_system_id: str
    policy_id: str
    policy_name: str
    policy_type: str
    applies_to_action_types: list[str] = Field(default_factory=list)
    applies_to_tool_ids: list[str] = Field(default_factory=list)
    applies_to_tool_risk_tiers: list[RiskTier] = Field(default_factory=list)
    required_controls: list[str] = Field(min_length=1)
    severity_if_violated: Severity
    status: ExternalRegistrationStatus = "active"


class ExternalAgentRegistration(ExternalAgentRegistrationRequest):
    schema_version: str = EXTERNAL_AGENT_REGISTRATION_SCHEMA_VERSION
    registration_id: str
    created_at: datetime
    updated_at: datetime


class ExternalToolRegistration(ExternalToolRegistrationRequest):
    schema_version: str = EXTERNAL_TOOL_REGISTRATION_SCHEMA_VERSION
    registration_id: str
    created_at: datetime
    updated_at: datetime


class ExternalPolicyRegistration(ExternalPolicyRegistrationRequest):
    schema_version: str = EXTERNAL_POLICY_REGISTRATION_SCHEMA_VERSION
    registration_id: str
    created_at: datetime
    updated_at: datetime


class RegisterExternalAgentResponse(CoreModel):
    stored: bool
    registration_id: str
    source_system_id: str
    agent_id: str
    status: ExternalRegistrationStatus
    schema_version: str = EXTERNAL_AGENT_REGISTRATION_SCHEMA_VERSION


class RegisterExternalToolResponse(CoreModel):
    stored: bool
    registration_id: str
    source_system_id: str
    tool_id: str
    status: ExternalRegistrationStatus
    schema_version: str = EXTERNAL_TOOL_REGISTRATION_SCHEMA_VERSION


class RegisterExternalPolicyResponse(CoreModel):
    stored: bool
    registration_id: str
    source_system_id: str
    policy_id: str
    status: ExternalRegistrationStatus
    schema_version: str = EXTERNAL_POLICY_REGISTRATION_SCHEMA_VERSION


class ExternalRegistryBucketStatus(CoreModel):
    external: int
    active: int


class ExternalRegistryStatusResponse(CoreModel):
    status: Literal["ok"] = "ok"
    storage_mode: Literal["local_json", "mongodb"] = "local_json"
    schema_version: str = EXTERNAL_REGISTRY_STATUS_SCHEMA_VERSION
    agents: ExternalRegistryBucketStatus
    tools: ExternalRegistryBucketStatus
    policies: ExternalRegistryBucketStatus


class ExternalRegistryListResponse(CoreModel):
    schema_version: str = EXTERNAL_REGISTRY_STATUS_SCHEMA_VERSION
    count: int
    items: list[dict]
