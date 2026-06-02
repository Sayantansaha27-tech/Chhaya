"""PRD 25 guardrail: ProcurementOps must use only the public Agent BlackBox boundary."""

from __future__ import annotations

import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[4]
PROCUREMENTOPS_ROOT = ROOT / "business_systems" / "procurementops"


class AgentBlackBoxBoundaryIntegrationTest(unittest.TestCase):
    def test_procurementops_source_does_not_import_agent_blackbox_internals(self) -> None:
        forbidden_text = (
            "/core/",
            "backend.app.blackbox_core",
            "backend.app.integration_sdk",
            "backend.app.api.routes.core",
            "backend.app.api.routes.integrations",
        )
        violations: list[tuple[str, str]] = []

        for file in sorted((PROCUREMENTOPS_ROOT / "backend" / "app").rglob("*.py")):
            text = file.read_text(encoding="utf-8")
            for forbidden in forbidden_text:
                if forbidden in text:
                    violations.append((str(file.relative_to(ROOT)), forbidden))

        self.assertEqual([], violations)

    def test_procurementops_calls_public_integration_endpoint(self) -> None:
        client_file = PROCUREMENTOPS_ROOT / "backend" / "app" / "blackbox_client.py"
        self.assertIn(
            "/integrations/tool-attempts/evaluate",
            client_file.read_text(encoding="utf-8"),
        )


if __name__ == "__main__":
    unittest.main()
