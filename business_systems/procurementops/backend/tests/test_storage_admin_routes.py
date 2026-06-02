"""ProcurementOps storage admin route tests."""

from __future__ import annotations

import tempfile
import unittest

from fastapi.testclient import TestClient

from business_systems.procurementops.backend.app import routes
from business_systems.procurementops.backend.app.local_json_repository import LocalJsonProcurementOpsRepository
from business_systems.procurementops.backend.app.main import app


class StorageAdminRoutesTest(unittest.TestCase):
    def setUp(self) -> None:
        self.tmpdir = tempfile.TemporaryDirectory()
        self.repository = LocalJsonProcurementOpsRepository(self.tmpdir.name)
        self.original_repository = routes.DEFAULT_REPOSITORY
        routes.DEFAULT_REPOSITORY = self.repository
        self.client = TestClient(app)

    def tearDown(self) -> None:
        routes.DEFAULT_REPOSITORY = self.original_repository
        self.tmpdir.cleanup()

    def test_storage_status_export_backup_and_integrity(self) -> None:
        status = self.client.get("/procurementops/admin/storage-status")
        exported = self.client.get("/procurementops/admin/export-state")
        backup = self.client.post("/procurementops/admin/backup-state")
        integrity = self.client.get("/procurementops/admin/state-integrity")

        self.assertEqual(200, status.status_code)
        self.assertEqual("local_json", status.json()["storage_mode"])
        self.assertEqual(200, exported.status_code)
        self.assertEqual("procurementops_state.v1", exported.json()["schema_version"])
        self.assertEqual(200, backup.status_code)
        self.assertEqual("backed_up", backup.json()["status"])
        self.assertEqual(200, integrity.status_code)
        self.assertEqual("passed", integrity.json()["status"])

    def test_reset_blocked_by_default_and_allowed_when_enabled_directly(self) -> None:
        blocked = self.client.post("/procurementops/admin/reset-state")
        self.assertEqual(200, blocked.status_code)
        self.assertEqual("blocked", blocked.json()["status"])

        self.repository.create_purchase_request(
            requester_id="EMP-RESET",
            department_id="DEPT-IT",
            item_description="Reset test",
            category="IT Hardware",
            estimated_amount=1000,
            currency="INR",
            business_justification="Reset test.",
            preferred_vendor_id="VEND-001",
            required_by_date="2026-09-01",
        )
        allowed = self.repository.reset_state(allow_reset=True)

        self.assertEqual("reset_to_seed", allowed["status"])
        self.assertTrue(allowed["backup_created"])
        self.assertEqual(2, len(self.repository.list_purchase_requests()))


if __name__ == "__main__":
    unittest.main()
