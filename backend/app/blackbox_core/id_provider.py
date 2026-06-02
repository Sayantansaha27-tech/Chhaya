"""Runtime ID providers for Agent BlackBox core artifacts."""

from __future__ import annotations

from datetime import datetime, timezone
from secrets import token_hex


class RuntimeIdProvider:
    """Generate readable, non-deterministic runtime IDs."""

    def _generate(self, prefix: str) -> str:
        date_part = datetime.now(timezone.utc).strftime("%Y%m%d")
        suffix = token_hex(3).upper()
        return f"{prefix}-{date_part}-{suffix}"

    def episode_id(self) -> str:
        return self._generate("EP")

    def event_id(self) -> str:
        return self._generate("EVT")

    def tool_attempt_id(self) -> str:
        return self._generate("TA")

    def context_snapshot_id(self) -> str:
        return self._generate("CTX")

    def governance_decision_id(self) -> str:
        return self._generate("GDEC")

    def risk_signal_id(self) -> str:
        return self._generate("RISK")

    def failure_finding_id(self) -> str:
        return self._generate("FIND")

    def safety_control_id(self) -> str:
        return self._generate("CTRL")

    def replay_request_id(self) -> str:
        return self._generate("RREQ")

    def package_id(self) -> str:
        return self._generate("GBP")


class DeterministicIdProvider(RuntimeIdProvider):
    """Stable IDs for tests and reproducible examples."""

    PREFIXES = {
        "episode_id": "EP",
        "event_id": "EVT",
        "tool_attempt_id": "TA",
        "context_snapshot_id": "CTX",
        "governance_decision_id": "GDEC",
        "risk_signal_id": "RISK",
        "failure_finding_id": "FIND",
        "safety_control_id": "CTRL",
        "replay_request_id": "RREQ",
        "package_id": "GBP",
    }

    def __init__(self) -> None:
        self._counters = {name: 0 for name in self.PREFIXES}

    def _next(self, name: str) -> str:
        self._counters[name] += 1
        return f"{self.PREFIXES[name]}-{self._counters[name]:04d}"

    def episode_id(self) -> str:
        return self._next("episode_id")

    def event_id(self) -> str:
        return self._next("event_id")

    def tool_attempt_id(self) -> str:
        return self._next("tool_attempt_id")

    def context_snapshot_id(self) -> str:
        return self._next("context_snapshot_id")

    def governance_decision_id(self) -> str:
        return self._next("governance_decision_id")

    def risk_signal_id(self) -> str:
        return self._next("risk_signal_id")

    def failure_finding_id(self) -> str:
        return self._next("failure_finding_id")

    def safety_control_id(self) -> str:
        return self._next("safety_control_id")

    def replay_request_id(self) -> str:
        return self._next("replay_request_id")

    def package_id(self) -> str:
        return self._next("package_id")


IdProvider = RuntimeIdProvider
