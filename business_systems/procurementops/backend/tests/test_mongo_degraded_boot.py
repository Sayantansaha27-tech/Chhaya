"""Boot resilience: ProcurementOps must not crash if MongoDB is unreachable at startup.

Regression guard for the Atlas-allowlist outage that killed the service on boot.
With Mongo down, the repository boots in a degraded, in-memory seed-data mode
(reads work) instead of raising.
"""

from __future__ import annotations

import unittest

from pymongo.errors import ServerSelectionTimeoutError

from business_systems.procurementops.backend.app.mongo_repository import MongoProcurementOpsRepository


class _MongoDownDB:
    """A db handle whose every collection access fails as if Atlas is unreachable."""

    def __getitem__(self, name):
        raise ServerSelectionTimeoutError("SSL handshake failed: TLSV1_ALERT_INTERNAL_ERROR (test)")


class DegradedBootTest(unittest.TestCase):
    def test_boots_degraded_with_seed_data_when_mongo_unreachable(self) -> None:
        repo = MongoProcurementOpsRepository(db=_MongoDownDB())
        self.assertTrue(repo.degraded)
        # Reads still work, served from seed data — the service stays usable.
        self.assertGreater(len(repo.list_vendors()), 0)
        self.assertGreater(len(repo.list_inventory_items()), 0)
        self.assertGreater(len(repo.list_policies()), 0)


if __name__ == "__main__":
    unittest.main()
