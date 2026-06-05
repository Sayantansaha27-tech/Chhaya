"""Tests for Phase 35 onboarding: vendor/budget/inventory creation, provisioning, status."""

from __future__ import annotations

import unittest

from business_systems.procurementops.backend.app.repository import ProcurementOpsRepository


def _empty_repo() -> ProcurementOpsRepository:
    return ProcurementOpsRepository(
        vendors=(), purchase_requests=(), purchase_requisitions=(), purchase_orders=(),
        budgets=(), approvals=(), policies=(), evidence_documents=(), inventory_items=(),
        rfqs=(), quotations=(),
    )


class CreateEntitiesTest(unittest.TestCase):
    def setUp(self) -> None:
        self.repo = ProcurementOpsRepository()

    def test_create_vendor_generates_sequential_id(self) -> None:
        vendor = self.repo.create_vendor(vendor_name="Acme Traders")
        self.assertTrue(vendor.vendor_id.startswith("VEND-"))
        self.assertIsNotNone(self.repo.get_vendor(vendor.vendor_id))
        self.assertEqual("pending", vendor.compliance_status)  # not approved on create

    def test_create_vendor_approved_status_sets_compliance(self) -> None:
        vendor = self.repo.create_vendor(vendor_name="Trusted Co", vendor_status="approved")
        self.assertEqual("approved", vendor.vendor_status)
        self.assertEqual("compliant", vendor.compliance_status)

    def test_create_vendor_duplicate_explicit_id_raises(self) -> None:
        with self.assertRaises(ValueError):
            self.repo.create_vendor(vendor_id="VEND-001", vendor_name="dupe")

    def test_create_budget_sets_available_to_allocated(self) -> None:
        budget = self.repo.create_budget(department_id="DEPT-STORE", category="Groceries", allocated_amount=200000)
        self.assertEqual(budget.allocated_amount, budget.available_amount)
        self.assertEqual(0.0, budget.committed_amount)
        self.assertIsNotNone(self.repo.get_budget_by_id(budget.budget_id))

    def test_create_budget_rejects_nonpositive(self) -> None:
        with self.assertRaises(ValueError):
            self.repo.create_budget(department_id="D", category="C", allocated_amount=0)

    def test_create_inventory_item(self) -> None:
        item = self.repo.create_inventory_item(name="Sugar (50kg)", category="Operations", sku="ITEM-SUGAR", current_stock=12)
        self.assertEqual("ITEM-SUGAR", item.sku)
        self.assertEqual(12, self.repo.get_inventory_item("ITEM-SUGAR").current_stock)


class ProvisionAndStatusTest(unittest.TestCase):
    def test_empty_repo_is_not_ready(self) -> None:
        status = _empty_repo().onboarding_status()
        self.assertFalse(status["ready"])
        self.assertFalse(status["checklist"]["has_vendors"])
        self.assertTrue(len(status["next_steps"]) >= 1)

    def test_provision_creates_and_skips_existing(self) -> None:
        repo = ProcurementOpsRepository()
        result = repo.provision_organization(
            organization={"name": "Sayan Store"},
            vendors=[
                {"vendor_id": "VEND-001", "vendor_name": "already there"},  # seeded → skipped
                {"vendor_id": "VEND-STORE", "vendor_name": "Store Supplier", "vendor_status": "approved"},
            ],
            budgets=[{"budget_id": "BUD-STORE", "department_id": "DEPT-STORE", "category": "Groceries", "allocated_amount": 150000}],
            inventory_items=[{"sku": "ITEM-ATTA", "name": "Atta (10kg)", "category": "Operations"}],
        )
        self.assertIn("VEND-STORE", result["created"]["vendors"])
        self.assertIn("VEND-001", result["skipped"]["vendors"])
        self.assertIn("BUD-STORE", result["created"]["budgets"])
        self.assertIn("ITEM-ATTA", result["created"]["inventory_items"])
        self.assertIsNotNone(repo.get_vendor("VEND-STORE"))

    def test_provision_makes_empty_repo_ready(self) -> None:
        repo = _empty_repo()
        result = repo.provision_organization(
            vendors=[{"vendor_name": "Supplier A", "vendor_status": "approved"}],
            budgets=[{"department_id": "DEPT-STORE", "category": "Groceries", "allocated_amount": 100000}],
            inventory_items=[{"name": "Rice", "category": "Operations"}],
        )
        # policies are still empty, so not fully ready, but the three core checks pass
        checklist = result["status"]["checklist"]
        self.assertTrue(checklist["has_vendors"])
        self.assertTrue(checklist["has_approved_vendor"])
        self.assertTrue(checklist["has_budget"])
        self.assertTrue(checklist["has_inventory"])


class OnboardingKeysTest(unittest.TestCase):
    def test_format_role_keys_round_trips_through_loader(self) -> None:
        import os
        from unittest import mock

        from shared.auth import format_role_keys, load_role_keys

        mapping = {"k-req": ["requester"], "k-fin": ["finance"]}
        raw = format_role_keys(mapping)
        with mock.patch.dict(os.environ, {"CHHAYA_API_KEYS": raw}, clear=True):
            loaded = load_role_keys()
        self.assertEqual(frozenset(["requester"]), loaded["k-req"])
        self.assertEqual(frozenset(["finance"]), loaded["k-fin"])

    def test_build_onboarding_keys_issues_role_and_agent_keys(self) -> None:
        from scripts.onboard import build_onboarding_keys, env_block

        bundle = build_onboarding_keys(agent_role="requester")
        # one key per role + a distinct agent key
        self.assertEqual(len(set(bundle["role_keys"])), len(bundle["role_keys"]))
        self.assertIn(bundle["agent_key"], bundle["role_keys"])
        self.assertEqual(["requester"], bundle["role_keys"][bundle["agent_key"]])
        self.assertNotEqual(bundle["superkey"], bundle["agent_key"])
        block = env_block(bundle)
        self.assertIn(f"CHHAYA_API_KEY={bundle['superkey']}", block)
        self.assertIn(f"CHHAYA_MCP_API_KEY={bundle['agent_key']}", block)
        self.assertIn("CHHAYA_API_KEYS=", block)


if __name__ == "__main__":
    unittest.main()
