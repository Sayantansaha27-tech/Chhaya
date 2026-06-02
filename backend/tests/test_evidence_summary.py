"""Tests for CoreGovernancePackage evidence summaries."""

from __future__ import annotations

import tempfile
import unittest

from backend.app.blackbox_core.evidence_summary import build_evidence_summary
from backend.app.blackbox_core.id_provider import DeterministicIdProvider
from backend.app.blackbox_core.runtime import run_core_governance_smoke
from backend.app.blackbox_core.storage import (
    CoreStorageError,
    list_core_governance_packages,
    load_core_governance_package,
    load_latest_core_governance_package,
    package_exists,
    save_core_governance_package,
)


class EvidenceSummaryTest(unittest.TestCase):
    def test_evidence_summary_contains_ui_sections(self) -> None:
        package = run_core_governance_smoke(save=False, id_provider=DeterministicIdProvider())
        summary = build_evidence_summary(package)

        self.assertEqual(summary.schema_version, "evidence_summary.v1")
        self.assertEqual(summary.episode_id, "EP-0001")
        self.assertEqual(summary.package_id, "GBP-0001")
        self.assertIsNotNone(summary.attempt_summary)
        self.assertEqual(summary.attempt_summary.tool_attempt_id, "TA-0001")
        self.assertIsNotNone(summary.decision_summary)
        self.assertEqual(summary.decision_summary.decision, "block_or_require_controls")
        self.assertFalse(summary.decision_summary.can_execute)
        self.assertEqual(summary.decision_summary.missing_control_count, 4)
        self.assertEqual(summary.risk_summary.risk_count, 6)
        self.assertEqual(summary.risk_summary.highest_severity, "high")
        self.assertEqual(summary.control_summary.control_count, 5)
        self.assertTrue(summary.audit_readiness.package_available)
        self.assertTrue(summary.audit_readiness.raw_json_available)
        self.assertTrue(summary.audit_readiness.replay_request_created)
        self.assertFalse(summary.audit_readiness.replay_verified)

    def test_storage_load_latest_and_missing_package(self) -> None:
        package = run_core_governance_smoke(save=False, id_provider=DeterministicIdProvider())

        with tempfile.TemporaryDirectory() as temp_dir:
            self.assertFalse(package_exists("EP-0001", storage_dir=temp_dir))
            save_core_governance_package(package, storage_dir=temp_dir)

            self.assertTrue(package_exists("EP-0001", storage_dir=temp_dir))
            loaded = load_core_governance_package("EP-0001", storage_dir=temp_dir)
            latest = load_latest_core_governance_package(storage_dir=temp_dir)
            listed = list_core_governance_packages(storage_dir=temp_dir)

            self.assertEqual(loaded.package_id, "GBP-0001")
            self.assertEqual(latest.episode.episode_id, "EP-0001")
            self.assertEqual(len(listed), 1)

            with self.assertRaises(CoreStorageError):
                load_core_governance_package("EP-MISSING", storage_dir=temp_dir)


if __name__ == "__main__":
    unittest.main()
