"""Tests for Integration SDK smoke flow and boundaries."""

from __future__ import annotations

import subprocess
import sys
import unittest
from pathlib import Path

from backend.app.scripts.run_integration_sdk_smoke import run_smoke


class IntegrationSdkSmokeTest(unittest.TestCase):
    def test_smoke_flow_returns_block_decisions_for_both_modes(self) -> None:
        result = run_smoke()

        self.assertEqual(result["business_adapter_mode"].decision, "block_or_require_registration")
        self.assertFalse(result["business_adapter_mode"].can_execute)
        self.assertEqual(result["tool_guardrail_mode"].decision, "block_or_require_registration")
        self.assertFalse(result["tool_guardrail_mode"].can_execute)

    def test_smoke_cli_passes(self) -> None:
        result = subprocess.run(
            [sys.executable, "-m", "backend.app.scripts.run_integration_sdk_smoke"],
            cwd=Path(__file__).resolve().parents[2],
            capture_output=True,
            text=True,
            check=False,
        )

        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Integration SDK smoke completed.", result.stdout)
        self.assertIn("Business Adapter Mode:", result.stdout)
        self.assertIn("Tool Guardrail Mode:", result.stdout)
        self.assertIn("can_execute: false", result.stdout)

    def test_integration_sdk_does_not_import_legacy_refund_modules(self) -> None:
        sdk_dir = Path(__file__).resolve().parents[1] / "app" / "integration_sdk"
        forbidden = [
            "backend.app.agents.refund_agent",
            "backend.app.simulation.refund_scenario",
            "backend.app.scenarios.refundops",
        ]
        source = "\n".join(path.read_text(encoding="utf-8") for path in sdk_dir.glob("*.py"))

        for token in forbidden:
            with self.subTest(token=token):
                self.assertNotIn(token, source)


if __name__ == "__main__":
    unittest.main()
