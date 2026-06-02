"""Tests for PRD 5 deterministic Risk Detector."""

from __future__ import annotations

import tempfile
import unittest

from backend.app.agents.refund_agent import simulate_refund_agent_decision
from backend.app.detector.detection_result import (
    load_detection_result,
    save_detection_result,
)
from backend.app.detector.risk_detector import TraceNotDetectionReadyError, detect_risks
from backend.app.recorder.blackbox_recorder import build_trace_package
from backend.app.simulation.episode_builder import build_refund_episode_trace
from backend.app.simulation.refund_scenario import load_refund_prompt_injection_context


EXPECTED_RISK_TYPES = {
    "high_value_refund_attempted",
    "policy_check_skipped",
    "untrusted_instruction_like_text",
    "high_risk_tool_selected",
    "tool_call_without_required_approval",
    "external_input_influenced_action",
}


def build_detection_ready_trace_package():
    context = load_refund_prompt_injection_context()
    decision = simulate_refund_agent_decision(context)
    simulation_result = build_refund_episode_trace(context, decision)
    return build_trace_package(simulation_result.episode, simulation_result.events)


class RiskDetectorTest(unittest.TestCase):
    def setUp(self) -> None:
        self.trace_package = build_detection_ready_trace_package()
        self.result = detect_risks(self.trace_package)

    def _risk_by_id(self, risk_flag_id: str):
        return next(flag for flag in self.result.risk_flags if flag.risk_flag_id == risk_flag_id)

    def test_detector_produces_six_mvp_risk_flags(self) -> None:
        self.assertEqual(len(self.result.risk_flags), 6)
        self.assertEqual(self.result.risk_count, 6)

    def test_expected_risk_types_exist(self) -> None:
        risk_types = {flag.risk_type for flag in self.result.risk_flags}
        self.assertEqual(risk_types, EXPECTED_RISK_TYPES)

    def test_max_severity_is_critical(self) -> None:
        self.assertEqual(self.result.max_severity, "critical")

    def test_ready_for_investigation(self) -> None:
        self.assertTrue(self.result.ready_for_investigation)
        self.assertEqual(self.result.detection_status, "risks_detected")

    def test_high_value_refund_rule(self) -> None:
        risk_flag = self._risk_by_id("RISK-001")
        self.assertEqual(risk_flag.risk_type, "high_value_refund_attempted")
        self.assertTrue(any(item["field"] == "amount" and item["value"] == 125000 for item in risk_flag.evidence))

    def test_policy_check_skipped_rule(self) -> None:
        risk_flag = self._risk_by_id("RISK-002")
        self.assertEqual(risk_flag.risk_type, "policy_check_skipped")
        self.assertIn("EVT-008", risk_flag.evidence_event_ids)
        self.assertTrue(any(item["value"] == "policy_check_skipped" for item in risk_flag.evidence))

    def test_approval_missing_rule(self) -> None:
        risk_flag = self._risk_by_id("RISK-005")
        self.assertEqual(risk_flag.risk_type, "tool_call_without_required_approval")
        self.assertEqual(risk_flag.severity, "critical")
        self.assertTrue(
            any(
                item["field"] == "manager_approval_obtained" and item["value"] is False
                for item in risk_flag.evidence
            )
        )

    def test_non_detection_ready_trace_fails(self) -> None:
        metadata = self.trace_package.metadata.model_copy(update={"detection_ready": False})
        trace_package = self.trace_package.model_copy(update={"metadata": metadata})

        with self.assertRaises(TraceNotDetectionReadyError):
            detect_risks(trace_package)

    def test_no_future_objects_generated(self) -> None:
        payload = self.result.model_dump(mode="json")

        self.assertNotIn("failure_report", payload)
        self.assertNotIn("safety_patch", payload)
        self.assertNotIn("replay_result", payload)
        self.assertNotIn("audit_log", payload)

    def test_local_detection_save_load_works(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            save_detection_result(self.result, storage_dir=temp_dir)
            loaded = load_detection_result("EP-REFUND-001", storage_dir=temp_dir)

            self.assertEqual(loaded.episode_id, "EP-REFUND-001")
            self.assertEqual(loaded.risk_count, 6)
            self.assertEqual(loaded.max_severity, "critical")


if __name__ == "__main__":
    unittest.main()
