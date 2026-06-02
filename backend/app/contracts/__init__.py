"""Domain-agnostic Agent BlackBox core contracts."""

from backend.app.contracts.agent_profile import AgentProfile
from backend.app.contracts.business_system import BusinessSystemProfile
from backend.app.contracts.context_snapshot import BusinessContextSnapshot
from backend.app.contracts.governance_policy import GovernancePolicy
from backend.app.contracts.replay_contract import ReplayOutcome, ReplayRequest
from backend.app.contracts.scenario_adapter import ScenarioAdapterProtocol
from backend.app.contracts.scenario_profile import ScenarioProfile
from backend.app.contracts.scenario_run import ScenarioMetadata, ScenarioRunResult
from backend.app.contracts.tool_attempt import ToolAttempt
from backend.app.contracts.tool_contract import ToolContract

__all__ = [
    "AgentProfile",
    "BusinessContextSnapshot",
    "BusinessSystemProfile",
    "GovernancePolicy",
    "ReplayOutcome",
    "ReplayRequest",
    "ScenarioAdapterProtocol",
    "ScenarioMetadata",
    "ScenarioProfile",
    "ScenarioRunResult",
    "ToolAttempt",
    "ToolContract",
]
