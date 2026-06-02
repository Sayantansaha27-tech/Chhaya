"""Scenario adapter protocol for domain-specific runtimes."""

from __future__ import annotations

from typing import Any, Protocol

from backend.app.contracts.governance_policy import GovernancePolicy
from backend.app.contracts.scenario_run import ScenarioMetadata, ScenarioRunResult
from backend.app.contracts.tool_contract import ToolContract
from backend.app.data.schemas import ReplayRun, RuleValidation, SafetyPatch, TracePackage


class ScenarioAdapterProtocol(Protocol):
    """Boundary between Agent BlackBox core and scenario-specific runtimes."""

    scenario_id: str
    business_system_id: str
    agent_id: str

    def metadata(self) -> ScenarioMetadata:
        ...

    def load_context(self) -> Any:
        ...

    def run_agent(self) -> ScenarioRunResult:
        ...

    def build_trace_package_input(self, run_result: ScenarioRunResult) -> tuple[Any, list[Any]]:
        ...

    def get_policy_context(self) -> GovernancePolicy:
        ...

    def get_tool_contracts(self) -> list[ToolContract]:
        ...

    def build_replay_context(self) -> Any:
        ...

    def get_domain_payload(self) -> dict[str, Any]:
        ...

    def evaluate_patch_rules(self, safety_patch: SafetyPatch) -> list[RuleValidation]:
        ...

    def run_before_patch_replay(self, trace_package: TracePackage) -> ReplayRun:
        ...

    def run_after_patch_replay(self, safety_patch: SafetyPatch) -> ReplayRun:
        ...
