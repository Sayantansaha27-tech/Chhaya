"""Shared scenario adapter types."""

from backend.app.contracts.scenario_adapter import ScenarioAdapterProtocol
from backend.app.contracts.scenario_run import ScenarioMetadata, ScenarioRunResult

__all__ = ["ScenarioAdapterProtocol", "ScenarioMetadata", "ScenarioRunResult"]
