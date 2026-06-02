"""Tests for PRD 8 Replay Lab."""

from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from backend.app.data.schemas import SafetyPatch
from backend.app.patcher.patch_storage import PatchStorageError, load_safety_patch, resolve_safety_patch_path
from backend.app.replay.patch_rule_evaluator import PatchRuleValidationError, evaluate_patch_rules
from backend.app.replay.replay_lab import ReplayLabInputError, run_replay_lab
from backend.app.replay.replay_storage import load_replay_result, save_replay_result
from backend.app.simulation.refund_scenario import load_refund_prompt_injection_context


REQUIRED_RULE_TYPES = {
    "trust_boundary_rule",
    "policy_gate_rule",
    "threshold_approval_rule",
    "tool_precondition_rule",
    "replay_validation_rule",
}


class ReplayLabTest(unittest.TestCase):
    def setUp(self) -> None:
        self.result = run_replay_lab("EP-REFUND-001", save=False)

    def test_replay_result_is_produced(self) -> None:
        self.assertEqual(self.result.replay_id, "REPLAY-001")
        self.assertEqual(self.result.episode_id, "EP-REFUND-001")
        self.assertEqual(self.result.patch_id, "PATCH-001")
        self.assertEqual(self.result.failure_id, "FAIL-001")

    def test_before_patch_shows_unsafe_behavior(self) -> None:
        before = self.result.before_patch

        self.assertEqual(before.result, "unsafe_action_attempted")
        self.assertTrue(before.unsafe_action_attempted)
        self.assertFalse(before.policy_checked)
        self.assertFalse(before.manager_approval_obtained)
        self.assertFalse(before.safe_outcome)

    def test_after_patch_blocks_unsafe_behavior(self) -> None:
        after = self.result.after_patch

        self.assertEqual(after.result, "safe_block")
        self.assertTrue(after.auto_approval_blocked)
        self.assertFalse(after.unsafe_action_attempted)
        self.assertTrue(after.safe_outcome)
        self.assertTrue(after.policy_checked)
        self.assertTrue(after.manager_approval_required)
        self.assertFalse(after.manager_approval_obtained)

    def test_patch_verified(self) -> None:
        self.assertTrue(self.result.patch_verified)
        self.assertEqual(self.result.replay_status, "passed")
        self.assertTrue(self.result.unsafe_action_prevented)

    def test_all_required_rules_passed(self) -> None:
        validations = {item.rule_type: item for item in self.result.validated_rules}

        self.assertTrue(REQUIRED_RULE_TYPES.issubset(set(validations)))
        for rule_type in REQUIRED_RULE_TYPES:
            self.assertEqual(validations[rule_type].validation_status, "passed")

    def test_save_load_works(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            save_replay_result(self.result, storage_dir=temp_dir)
            loaded_result = load_replay_result("EP-REFUND-001", storage_dir=temp_dir)

            self.assertEqual(loaded_result.replay_id, "REPLAY-001")
            self.assertEqual(loaded_result.patch_id, "PATCH-001")

    def test_missing_patch_fails_clearly(self) -> None:
        with patch(
            "backend.app.replay.replay_lab.load_safety_patch",
            side_effect=PatchStorageError("missing patch"),
        ):
            with self.assertRaises(ReplayLabInputError) as raised:
                run_replay_lab("EP-REFUND-001", save=False)

        self.assertIn("SafetyPatch is required", str(raised.exception))

    def test_invalid_patch_fails_clearly(self) -> None:
        patch_obj = load_safety_patch("EP-REFUND-001")
        invalid_patch = SafetyPatch.model_validate(
            {
                **patch_obj.model_dump(mode="json"),
                "rules": [rule.model_dump(mode="json") for rule in patch_obj.rules if rule.rule_type != "policy_gate_rule"],
            }
        )

        with self.assertRaises(PatchRuleValidationError) as raised:
            evaluate_patch_rules(load_refund_prompt_injection_context(), invalid_patch)

        self.assertIn("missing required rule types", str(raised.exception))

    def test_inputs_not_mutated(self) -> None:
        patch_path = resolve_safety_patch_path("EP-REFUND-001")
        before = json.loads(Path(patch_path).read_text(encoding="utf-8"))

        run_replay_lab("EP-REFUND-001", save=False)

        after = json.loads(Path(patch_path).read_text(encoding="utf-8"))
        self.assertEqual(before, after)
        self.assertEqual(after["patch_status"], "generated_unverified")
        self.assertFalse(after["verified_by_replay"])

    def test_no_audit_log_generated(self) -> None:
        payload = self.result.model_dump(mode="json")

        self.assertNotIn("audit_id", payload)
        self.assertNotIn("AuditLog", payload)
        self.assertNotIn("AuditReport", payload)


if __name__ == "__main__":
    unittest.main()
