"""Example script import and dry-run tests."""

from __future__ import annotations

import subprocess
import sys
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]


class ExampleScriptsTest(unittest.TestCase):
    def run_example(self, relative_path: str):
        result = subprocess.run(
            [sys.executable, relative_path, "--dry-run"],
            cwd=ROOT,
            text=True,
            capture_output=True,
            check=False,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        return result.stdout

    def test_python_evaluate_tool_attempt_dry_run(self):
        output = self.run_example("examples/python/evaluate_tool_attempt.py")
        self.assertIn("Decision: block_or_require_registration", output)
        self.assertIn("Can execute: false", output)

    def test_python_fetch_audit_package_dry_run(self):
        output = self.run_example("examples/python/fetch_audit_package.py")
        self.assertRegex(output, r"Package ID: GBP-\d{8}-[A-F0-9]{6}")
        self.assertIn("Risk count: 6", output)

    def test_odoo_style_adapter_example_dry_run(self):
        output = self.run_example("examples/adapters/odoo_style_adapter_example.py")
        self.assertIn("Odoo-style adapter example", output)
        self.assertIn("External call made: false", output)

    def test_stripe_style_guardrail_example_dry_run(self):
        output = self.run_example("examples/guardrails/stripe_style_guardrail_example.py")
        self.assertIn("Stripe-style guardrail example", output)
        self.assertIn("External call made: false", output)

    def test_examples_do_not_import_real_external_sdks(self):
        example_files = [
            ROOT / "examples/adapters/odoo_style_adapter_example.py",
            ROOT / "examples/guardrails/stripe_style_guardrail_example.py",
        ]
        for path in example_files:
            source = path.read_text(encoding="utf-8")
            self.assertNotIn("import odoo", source)
            self.assertNotIn("import stripe", source)
            self.assertNotIn("xmlrpc", source.lower())

    def test_curl_examples_exist(self):
        expected = [
            "core_health.sh",
            "core_smoke_run.sh",
            "latest_governance_package.sh",
            "evidence_summary.sh",
            "integration_evaluate_tool_attempt.sh",
        ]
        for filename in expected:
            path = ROOT / "examples" / "curl" / filename
            self.assertTrue(path.exists(), filename)
            source = path.read_text(encoding="utf-8")
            self.assertIn("localhost:8000", source)


if __name__ == "__main__":
    unittest.main()
