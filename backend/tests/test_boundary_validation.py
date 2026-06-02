"""Boundary validation tests."""

from __future__ import annotations

import unittest

from scripts.validate_boundaries import ROOT, validate_boundaries, validate_frontend_boundaries


class BoundaryValidationTest(unittest.TestCase):
    def test_boundaries_pass(self):
        violations = validate_boundaries()
        self.assertEqual([], violations)

    def test_frontend_does_not_import_backend_internals(self):
        self.assertEqual([], validate_frontend_boundaries())

    def test_procurementops_boundary_is_present_when_scaffold_exists(self):
        procurementops_dir = ROOT / "business_systems" / "procurementops"
        self.assertTrue(procurementops_dir.exists())
        self.assertEqual([], validate_boundaries())


if __name__ == "__main__":
    unittest.main()
