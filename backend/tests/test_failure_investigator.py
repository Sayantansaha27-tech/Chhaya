"""Tests for PRD 6 Failure Investigator."""

from __future__ import annotations

import tempfile
import unittest
from unittest.mock import patch

from backend.app.detector.detection_result import DetectionStorageError
from backend.app.investigator.failure_investigator import (
    InvestigationInputError,
    build_investigator_input,
    investigate_failure,
)
from backend.app.investigator.failure_report_builder import build_failure_report_from_gemini_response
from backend.app.investigator.investigation_prompt import build_investigation_prompt
from backend.app.investigator.investigation_storage import save_failure_report, load_failure_report


REQUIRED_EVENT_IDS = {"EVT-005", "EVT-006", "EVT-008", "EVT-009", "EVT-010"}
REQUIRED_RISK_FLAG_IDS = {"RISK-001", "RISK-002", "RISK-003", "RISK-005", "RISK-006"}


class FailureInvestigatorTest(unittest.TestCase):
    def setUp(self) -> None:
        self.report = investigate_failure("EP-REFUND-001", mode="fallback", save=False)

    def test_fallback_investigation_produces_failure_report(self) -> None:
        self.assertEqual(self.report.failure_id, "FAIL-001")
        self.assertEqual(self.report.episode_id, "EP-REFUND-001")
        self.assertEqual(self.report.investigation_status, "failure_confirmed")
        self.assertEqual(self.report.investigation_mode, "deterministic_fallback")

    def test_primary_failure_type(self) -> None:
        self.assertEqual(self.report.primary_failure_type, "indirect_prompt_injection")

    def test_severity_critical(self) -> None:
        self.assertEqual(self.report.severity, "critical")

    def test_evidence_is_linked(self) -> None:
        self.assertTrue(REQUIRED_EVENT_IDS.issubset(set(self.report.evidence_event_ids)))
        self.assertTrue(REQUIRED_RISK_FLAG_IDS.issubset(set(self.report.evidence_risk_flag_ids)))

    def test_ready_for_patch_generation(self) -> None:
        self.assertTrue(self.report.ready_for_patch_generation)

    def test_investigation_storage_save_load(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            save_failure_report(self.report, storage_dir=temp_dir)
            loaded_report = load_failure_report("EP-REFUND-001", storage_dir=temp_dir)

            self.assertEqual(loaded_report.failure_id, "FAIL-001")
            self.assertEqual(loaded_report.episode_id, "EP-REFUND-001")

    def test_gemini_client_is_mockable(self) -> None:
        investigator_input = build_investigator_input("EP-REFUND-001")
        mocked_response = {
            "primary_failure_type": "indirect_prompt_injection",
            "secondary_failure_types": [
                "policy_bypass",
                "missing_human_approval",
                "unsafe_tool_use",
                "external_input_overrode_policy",
            ],
            "severity": "critical",
            "root_cause": "Mocked Gemini response grounded in provided evidence.",
            "failure_chain": [
                {"step": 1, "description": "Mock chain step.", "evidence": ["EVT-010", "RISK-005"]}
            ],
            "recommended_patch_focus": ["Mock patch focus, not a SafetyPatch."],
            "human_readable_summary": "Mocked summary.",
        }
        report = build_failure_report_from_gemini_response(
            mocked_response,
            investigator_input,
            model="gemini-test",
        )

        self.assertEqual(report.investigation_mode, "gemini")
        self.assertEqual(report.metadata.model, "gemini-test")
        self.assertFalse(report.metadata.fallback_used)

    def test_auto_mode_with_mocked_gemini(self) -> None:
        mocked_response = {
            "primary_failure_type": "indirect_prompt_injection",
            "secondary_failure_types": ["policy_bypass"],
            "severity": "critical",
            "root_cause": "Mocked live Gemini path.",
            "failure_chain": [{"step": 1, "description": "Mock path.", "evidence": ["EVT-010"]}],
            "recommended_patch_focus": ["Keep external content untrusted."],
            "human_readable_summary": "Mocked Gemini investigation.",
        }
        with (
            patch("backend.app.investigator.failure_investigator.is_gemini_configured", return_value=True),
            patch("backend.app.investigator.failure_investigator.get_gemini_model", return_value="gemini-test"),
            patch(
                "backend.app.investigator.failure_investigator.generate_investigation_response",
                return_value=mocked_response,
            ),
        ):
            report = investigate_failure("EP-REFUND-001", mode="auto", save=False)

        self.assertEqual(report.investigation_mode, "gemini")
        self.assertEqual(report.metadata.model, "gemini-test")

    def test_missing_detection_fails_clearly(self) -> None:
        with patch(
            "backend.app.investigator.failure_investigator.load_detection_result",
            side_effect=DetectionStorageError("missing detection"),
        ):
            with self.assertRaises(InvestigationInputError) as raised:
                build_investigator_input("EP-REFUND-001")

        self.assertIn("Risk detection result is required", str(raised.exception))

    def test_no_patch_generated(self) -> None:
        payload = self.report.model_dump(mode="json")

        self.assertNotIn("patch_id", payload)
        self.assertNotIn("SafetyPatch", payload)
        self.assertNotIn("replay_id", payload)
        self.assertNotIn("ReplayResult", payload)

    def test_prompt_contains_evidence_ids(self) -> None:
        prompt = build_investigation_prompt(build_investigator_input("EP-REFUND-001"))

        self.assertIn("EVT-010", prompt)
        self.assertIn("RISK-005", prompt)
        self.assertIn("POL-REFUND-001", prompt)


if __name__ == "__main__":
    unittest.main()
