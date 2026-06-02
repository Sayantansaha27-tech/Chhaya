"""Tests for MongoDB verification paths in the ProcurementOps E2E harness."""

from __future__ import annotations

import unittest
from unittest.mock import patch

from business_systems.procurementops.backend.scripts import run_procurementops_e2e as harness
from business_systems.procurementops.backend.tests.test_procurementops_e2e_harness import FakeE2EHttpClient


class MongoDBE2EReadinessTest(unittest.TestCase):
    def test_mongodb_and_agent_memory_verification_steps_pass_with_mongo_status(self) -> None:
        with patch.object(harness, "_mongodb_reload_contains", return_value=True):
            result = harness.run_procurementops_e2e(
                runs=1,
                client=FakeE2EHttpClient(mongodb_enabled=True),
                storage_mode="mongodb",
                verify_mongodb=True,
                verify_agent_memory=True,
                boundary_runner=lambda: harness._check_result(
                    True,
                    expected="boundary validation exits 0",
                    actual={"returncode": 0},
                    error="boundary failed",
                ),
                write_artifact=False,
            )

        self.assertEqual("passed", result["overall_status"])
        self.assertTrue(result["summary"]["mongodb_enabled"])
        self.assertTrue(result["summary"]["mongodb_persistence_verified"])
        self.assertTrue(result["summary"]["mongodb_agent_memory_verified"])
        self.assertTrue(result["summary"]["mcp_ready_memory_available"])


if __name__ == "__main__":
    unittest.main()
