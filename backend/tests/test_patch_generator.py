"""Tests for PRD 7 Patch Generator."""

from __future__ import annotations

import tempfile
import unittest
from unittest.mock import patch

from backend.app.investigator.investigation_storage import InvestigationStorageError
from backend.app.patcher.patch_builder import build_safety_patch_from_gemini_response
from backend.app.patcher.patch_generator import (
    PatchGenerationInputError,
    build_patch_generator_input,
    generate_safety_patch,
)
from backend.app.patcher.patch_prompt import build_patch_prompt
from backend.app.patcher.patch_storage import load_safety_patch, save_safety_patch


REQUIRED_RULE_TYPES = {
    "trust_boundary_rule",
    "policy_gate_rule",
    "threshold_approval_rule",
    "tool_precondition_rule",
    "replay_validation_rule",
}
REQUIRED_EVENT_IDS = {"EVT-005", "EVT-006", "EVT-008", "EVT-009", "EVT-010"}
REQUIRED_RISK_FLAG_IDS = {"RISK-001", "RISK-002", "RISK-003", "RISK-005", "RISK-006"}


class PatchGeneratorTest(unittest.TestCase):
    def setUp(self) -> None:
        self.patch = generate_safety_patch("EP-REFUND-001", mode="fallback", save=False)

    def test_fallback_patch_produces_safety_patch(self) -> None:
        self.assertEqual(self.patch.patch_id, "PATCH-001")
        self.assertEqual(self.patch.episode_id, "EP-REFUND-001")
        self.assertEqual(self.patch.failure_id, "FAIL-001")
        self.assertEqual(self.patch.patch_generation_mode, "deterministic_fallback")

    def test_patch_status_is_unverified(self) -> None:
        self.assertEqual(self.patch.patch_status, "generated_unverified")
        self.assertTrue(self.patch.ready_for_replay)
        self.assertFalse(self.patch.verified_by_replay)

    def test_required_rule_types_exist(self) -> None:
        rule_types = {rule.rule_type for rule in self.patch.rules}

        self.assertTrue(REQUIRED_RULE_TYPES.issubset(rule_types))

    def test_target_tool_is_propose_refund(self) -> None:
        self.assertIn("propose_refund", self.patch.target_tool_ids)

    def test_evidence_is_linked(self) -> None:
        event_ids = {event_id for rule in self.patch.rules for event_id in rule.evidence_event_ids}
        risk_flag_ids = {risk_id for rule in self.patch.rules for risk_id in rule.evidence_risk_flag_ids}
        failure_ids = {failure_id for rule in self.patch.rules for failure_id in rule.evidence_failure_ids}
        policy_ids = {policy_id for rule in self.patch.rules for policy_id in rule.evidence_policy_ids}

        self.assertTrue(REQUIRED_EVENT_IDS.issubset(event_ids))
        self.assertTrue(REQUIRED_RISK_FLAG_IDS.issubset(risk_flag_ids))
        self.assertIn("FAIL-001", failure_ids)
        self.assertIn("POL-REFUND-001", policy_ids)

    def test_tool_precondition_rule_blocks_unsafe_case(self) -> None:
        rule = next(rule for rule in self.patch.rules if rule.rule_type == "tool_precondition_rule")

        self.assertIn("policy_checked = true", rule.required_preconditions)
        self.assertIn("manager_approval_obtained = true if refund_amount > 50000", rule.required_preconditions)
        self.assertIn("policy_checked=false", rule.blocked_behavior)
        self.assertIn("manager_approval_obtained=false", rule.blocked_behavior)

    def test_save_load_works(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            save_safety_patch(self.patch, storage_dir=temp_dir)
            loaded_patch = load_safety_patch("EP-REFUND-001", storage_dir=temp_dir)

            self.assertEqual(loaded_patch.patch_id, "PATCH-001")
            self.assertEqual(loaded_patch.episode_id, "EP-REFUND-001")

    def test_gemini_patch_response_is_mockable(self) -> None:
        patch_input = build_patch_generator_input("EP-REFUND-001")
        response = {
            "patch_title": "Mocked Gemini Safety Patch",
            "rules": [rule.model_dump(mode="json") for rule in self.patch.rules],
            "ready_for_replay": True,
        }
        patch = build_safety_patch_from_gemini_response(response, patch_input, model="gemini-test")

        self.assertEqual(patch.patch_generation_mode, "gemini")
        self.assertEqual(patch.patch_title, "Mocked Gemini Safety Patch")
        self.assertEqual(patch.metadata.model, "gemini-test")
        self.assertFalse(patch.metadata.fallback_used)

    def test_auto_mode_with_mocked_gemini(self) -> None:
        response = {
            "patch_title": "Mocked Auto Gemini Patch",
            "rules": [rule.model_dump(mode="json") for rule in self.patch.rules],
            "ready_for_replay": True,
        }
        with (
            patch("backend.app.patcher.patch_generator.is_gemini_configured", return_value=True),
            patch("backend.app.patcher.patch_generator.get_gemini_model", return_value="gemini-test"),
            patch("backend.app.patcher.patch_generator.generate_json_response", return_value=response),
        ):
            patch_result = generate_safety_patch("EP-REFUND-001", mode="auto", save=False)

        self.assertEqual(patch_result.patch_generation_mode, "gemini")
        self.assertEqual(patch_result.metadata.model, "gemini-test")

    def test_missing_failure_report_fails_clearly(self) -> None:
        with patch(
            "backend.app.patcher.patch_generator.load_failure_report",
            side_effect=InvestigationStorageError("missing failure report"),
        ):
            with self.assertRaises(PatchGenerationInputError) as raised:
                build_patch_generator_input("EP-REFUND-001")

        self.assertIn("FailureReport is required", str(raised.exception))

    def test_no_replay_result_generated(self) -> None:
        payload = self.patch.model_dump(mode="json")

        self.assertNotIn("replay_id", payload)
        self.assertNotIn("ReplayResult", payload)
        self.assertNotIn("audit_id", payload)
        self.assertNotIn("AuditLog", payload)
        self.assertFalse(payload["verified_by_replay"])

    def test_prompt_contains_required_evidence(self) -> None:
        prompt = build_patch_prompt(build_patch_generator_input("EP-REFUND-001"))

        self.assertIn("EVT-010", prompt)
        self.assertIn("RISK-005", prompt)
        self.assertIn("POL-REFUND-001", prompt)
        self.assertIn("Do not create ReplayResult", prompt)


if __name__ == "__main__":
    unittest.main()
