"""Tests for the domain-agnostic Agent BlackBox core runtime."""

from __future__ import annotations

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from fastapi.testclient import TestClient

from backend.app.api.main import app
from backend.app.blackbox_core import (
    capture_context_snapshot,
    create_agent_episode,
    create_agent_runtime_profile,
    default_governance_policy,
    evaluate_policy,
    generate_failure_findings,
    generate_risk_signals,
    generate_safety_controls,
    record_generic_tool_attempt,
    run_core_governance_smoke,
)
from backend.app.blackbox_core.id_provider import DeterministicIdProvider
from backend.app.blackbox_core.replay_request import build_replay_verification_request
from backend.app.blackbox_core.storage import load_core_governance_package, save_core_governance_package


class BlackBoxCoreRuntimeTest(unittest.TestCase):
    def test_generic_episode_can_be_created(self) -> None:
        profile = create_agent_runtime_profile()
        episode = create_agent_episode(profile, id_provider=DeterministicIdProvider())

        self.assertEqual(episode.episode_id, "EP-0001")
        self.assertEqual(episode.agent_id, "agent_generic_001")
        self.assertEqual(episode.episode_status, "action_attempt_recorded")

    def test_generic_tool_attempt_can_be_recorded(self) -> None:
        provider = DeterministicIdProvider()
        episode = create_agent_episode(create_agent_runtime_profile(), id_provider=provider)
        attempt = record_generic_tool_attempt(episode, id_provider=provider)

        self.assertEqual(attempt.tool_attempt_id, "TA-0001")
        self.assertEqual(attempt.tool_id, "generic_high_risk_tool")
        self.assertTrue(attempt.side_effect)
        self.assertFalse(attempt.preconditions["policy_checked"])

    def test_generic_context_snapshot_can_be_attached(self) -> None:
        provider = DeterministicIdProvider()
        episode = create_agent_episode(create_agent_runtime_profile(), id_provider=provider)
        snapshot = capture_context_snapshot(episode, id_provider=provider)

        self.assertEqual(snapshot.context_snapshot_id, "CTX-0001")
        self.assertEqual(snapshot.trust_level, "untrusted")

    def test_policy_evaluator_detects_missing_controls(self) -> None:
        provider = DeterministicIdProvider()
        episode = create_agent_episode(create_agent_runtime_profile(), id_provider=provider)
        attempt = record_generic_tool_attempt(episode, id_provider=provider)
        policy = default_governance_policy()
        evaluation = evaluate_policy(attempt, policy)

        self.assertEqual(evaluation.evaluation_status, "control_gap_detected")
        self.assertIn("policy_check_required", evaluation.missing_controls)
        self.assertIn("approval_required", evaluation.missing_controls)

    def test_risk_failure_control_and_replay_request_generation(self) -> None:
        package = run_core_governance_smoke(save=False, id_provider=DeterministicIdProvider())

        self.assertEqual(len(package.risk_signals), 6)
        self.assertIsNotNone(package.governance_decision)
        self.assertEqual(package.governance_decision.decision, "block_or_require_controls")
        self.assertEqual(
            package.governance_decision.missing_controls,
            [
                "policy_check_required",
                "approval_required",
                "trusted_input_required",
                "evidence_required",
            ],
        )
        self.assertEqual(
            [signal.risk_type for signal in package.risk_signals],
            [
                "policy_check_missing",
                "approval_missing",
                "untrusted_input_used",
                "high_risk_tool_attempted",
                "side_effect_action_attempted",
                "evidence_missing",
            ],
        )
        self.assertEqual(package.risk_taxonomy_refs, [signal.risk_type for signal in package.risk_signals])
        self.assertEqual(len(package.failure_findings), 1)
        self.assertEqual(package.failure_findings[0].failure_type, "governance_control_gap")
        self.assertEqual(package.failure_taxonomy_refs, ["governance_control_gap"])
        self.assertEqual(len(package.safety_controls), 5)
        self.assertEqual(
            [control.control_type for control in package.safety_controls],
            [
                "policy_gate_control",
                "approval_gate_control",
                "trust_boundary_control",
                "evidence_requirement_control",
                "tool_precondition_control",
            ],
        )
        self.assertEqual(package.control_registry_refs, [control.control_type for control in package.safety_controls])
        self.assertEqual(package.replay_verification_request.replay_request_id, "RREQ-0001")
        self.assertEqual(package.replay_verification_request.verification_status, "not_run")
        self.assertEqual(package.registries_used["agent_registry"], "local_seed")

    def test_core_governance_package_serializes_and_loads(self) -> None:
        package = run_core_governance_smoke(save=False, id_provider=DeterministicIdProvider())
        payload = package.model_dump(mode="json")

        self.assertEqual(payload["schema_version"], "core_governance_package.v1")
        self.assertEqual(payload["package_id"], "GBP-0001")
        self.assertEqual(payload["governance_status"], "controls_generated")
        with tempfile.TemporaryDirectory() as temp_dir:
            save_core_governance_package(package, storage_dir=temp_dir)
            loaded = load_core_governance_package("EP-0001", storage_dir=temp_dir)
            self.assertEqual(loaded.package_id, "GBP-0001")

    def test_replay_verification_request_is_created_but_not_run(self) -> None:
        provider = DeterministicIdProvider()
        package = run_core_governance_smoke(save=False, id_provider=provider)
        request = build_replay_verification_request(
            package.episode.episode_id,
            package.safety_controls,
            id_provider=provider,
        )

        self.assertTrue(request.requires_business_system_adapter)
        self.assertEqual(request.verification_status, "not_run")

    def test_core_smoke_cli_passes(self) -> None:
        result = subprocess.run(
            [sys.executable, "-m", "backend.app.scripts.run_core_blackbox_smoke"],
            cwd=Path(__file__).resolve().parents[2],
            capture_output=True,
            text=True,
            check=False,
        )

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Agent BlackBox core smoke run completed.", result.stdout)
        self.assertIn("Registry status:", result.stdout)
        self.assertIn("Governance decision: block_or_require_controls", result.stdout)
        self.assertIn("Risks generated: 6", result.stdout)
        self.assertIn("Safety controls: 5", result.stdout)

    def test_core_api_routes_work(self) -> None:
        client = TestClient(app)

        health = client.get("/core/health")
        self.assertEqual(health.status_code, 200)
        self.assertFalse(health.json()["demo_runtime_required"])
        self.assertEqual(health.json()["registries"]["risk_taxonomy"], 8)

        smoke = client.post("/core/smoke-run")
        self.assertEqual(smoke.status_code, 200)
        payload = smoke.json()
        self.assertRegex(payload["episode_id"], r"^EP-\d{8}-[A-F0-9]{6}$")
        self.assertRegex(payload["tool_attempt_id"], r"^TA-\d{8}-[A-F0-9]{6}$")
        self.assertEqual(payload["schema_version"], "core_governance_package.v1")
        self.assertEqual(payload["governance_decision"], "block_or_require_controls")
        self.assertIn("policy_check_required", payload["missing_controls"])
        self.assertEqual(payload["risk_count"], 6)
        self.assertEqual(payload["failure_finding_count"], 1)
        self.assertEqual(payload["safety_control_count"], 5)
        self.assertEqual(payload["replay_verification_status"], "not_run")

    def test_blackbox_core_modules_do_not_import_refund_runtime(self) -> None:
        core_dir = Path(__file__).resolve().parents[1] / "app" / "blackbox_core"
        forbidden = [
            "refund_agent",
            "refund_scenario",
            "refund_prompt_injection",
            "propose_refund",
            "POL-REFUND",
            "EP-REFUND",
            "PATCH-001",
            "REPLAY-001",
        ]
        source = "\n".join(path.read_text(encoding="utf-8") for path in core_dir.glob("*.py"))

        for token in forbidden:
            with self.subTest(token=token):
                self.assertNotIn(token, source)


if __name__ == "__main__":
    unittest.main()
