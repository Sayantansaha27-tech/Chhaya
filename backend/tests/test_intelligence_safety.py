"""Tests for intelligence output safety checks."""

from __future__ import annotations

import unittest

from backend.app.intelligence.intelligence_models import MemoryContextBundle
from backend.app.intelligence.intelligence_safety import validate_structured_output


class IntelligenceSafetyTest(unittest.TestCase):
    def test_detects_fabricated_controls_and_execution_mismatch(self) -> None:
        bundle = MemoryContextBundle(
            business_system_id="procurementops",
            object_type="purchase_requisition",
            object_id="PREQ-002",
            context_summary={
                "latest_decision": "block_or_require_controls",
                "latest_can_execute": False,
                "missing_controls": ["approval_required"],
            },
        )

        result = validate_structured_output(
            {
                "agent_blackbox_decision": "block_or_require_controls",
                "can_execute": True,
                "missing_controls": ["approval_required", "invented_control"],
            },
            bundle,
        )

        self.assertFalse(result.passed)
        self.assertTrue(any("can_execute mismatch" in warning for warning in result.warnings))
        self.assertTrue(any("invented_control" in warning for warning in result.warnings))


if __name__ == "__main__":
    unittest.main()

