"""Run the domain-agnostic Agent BlackBox core smoke flow."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

if __package__ in {None, ""} or __package__.startswith("app."):
    sys.path.append(str(Path(__file__).resolve().parents[3]))

from backend.app.blackbox_core.runtime import run_core_governance_smoke
from backend.app.blackbox_core.registries.registry_seed import load_default_registries


def _print_summary(package) -> None:
    registry_status = load_default_registries().status()
    decision = package.governance_decision
    print("Agent BlackBox core smoke run completed.")
    print("Registry status:")
    print(f"- agents: {registry_status.agents}")
    print(f"- tools: {registry_status.tools}")
    print(f"- policies: {registry_status.policies}")
    print(f"- controls: {registry_status.controls}")
    print(f"- risk taxonomy: {registry_status.risk_taxonomy}")
    print(f"- failure taxonomy: {registry_status.failure_taxonomy}")
    print(f"Episode: {package.episode.episode_id}")
    print(f"Tool attempt: {package.tool_attempts[0].tool_attempt_id}")
    print(f"Governance decision: {decision.decision if decision else 'not_available'}")
    print(f"Missing controls: {', '.join(decision.missing_controls) if decision else 'none'}")
    print(f"Risks generated: {len(package.risk_signals)}")
    print(f"Failure findings: {len(package.failure_findings)}")
    print(f"Safety controls: {len(package.safety_controls)}")
    print(f"Replay verification request: {package.replay_verification_request.replay_request_id}")
    print(f"Governance package: {package.package_id}")
    print(f"Governance status: {package.governance_status}")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Run the Agent BlackBox generic core smoke flow.")
    parser.add_argument("--json", action="store_true", help="Print machine-readable JSON output.")
    args = parser.parse_args(argv)

    package = run_core_governance_smoke(save=True)
    if args.json:
        print(json.dumps(package.model_dump(mode="json"), indent=2))
    else:
        _print_summary(package)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
