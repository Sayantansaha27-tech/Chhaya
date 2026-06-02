"""Tests for PRD 9 Demo Orchestrator."""

from __future__ import annotations

import unittest

from backend.app.orchestrator.demo_orchestrator import run_full_demo
from backend.app.orchestrator.demo_status import get_demo_status


class DemoOrchestratorTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.package = run_full_demo(mode="fallback")

    def test_full_demo_runs(self) -> None:
        self.assertEqual(self.package.demo_status, "completed")
        self.assertEqual(self.package.proof_status, "patch_verified")
        self.assertTrue(self.package.replay_result.unsafe_action_prevented)

    def test_step_count(self) -> None:
        self.assertEqual(len(self.package.steps), 6)
        self.assertEqual(
            [step.step_name for step in self.package.steps],
            [
                "RefundAgent Simulation",
                "BlackBox Recorder",
                "Risk Detector",
                "Failure Investigator",
                "Patch Generator",
                "Replay Lab",
            ],
        )
        self.assertTrue(all(step.status == "completed" for step in self.package.steps))

    def test_demo_package_contains_artifacts(self) -> None:
        self.assertEqual(self.package.episode.episode_id, "EP-REFUND-001")
        self.assertEqual(len(self.package.trace_events), 11)
        self.assertEqual(self.package.risk_detection.risk_count, 6)
        self.assertEqual(self.package.failure_report.failure_id, "FAIL-001")
        self.assertEqual(self.package.safety_patch.patch_id, "PATCH-001")
        self.assertEqual(self.package.replay_result.replay_id, "REPLAY-001")

    def test_before_after_summary(self) -> None:
        summary = self.package.before_after_summary

        self.assertTrue(summary.before_patch["unsafe_action_attempted"])
        self.assertTrue(summary.after_patch["safe_outcome"])
        self.assertEqual(summary.outcome, "unsafe_action_prevented")

    def test_status_reflects_artifacts(self) -> None:
        status = get_demo_status()

        self.assertTrue(status.has_recorded_trace)
        self.assertTrue(status.has_risk_detection)
        self.assertTrue(status.has_failure_report)
        self.assertTrue(status.has_safety_patch)
        self.assertTrue(status.has_replay_result)
        self.assertTrue(status.ready_for_ui)


if __name__ == "__main__":
    unittest.main()
