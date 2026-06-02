"""ProcurementOps backend tests.

Pin a hermetic storage configuration so the suite never inherits the developer's
.env runtime activation and never opens real network connections. See the
backend.tests package docstring for the rationale.
"""

import os

os.environ.setdefault("MONGODB_ENABLED", "false")
os.environ.setdefault("AGENT_BLACKBOX_STORAGE_MODE", "local_json")
os.environ.setdefault("PROCUREMENTOPS_STORAGE_MODE", "local_json")
# Keep destructive admin ops disabled by default in tests regardless of the dev .env.
os.environ.setdefault("PROCUREMENTOPS_ALLOW_STATE_RESET", "false")
# Keep the API-key auth gate open in tests (empty == disabled).
os.environ.setdefault("CHHAYA_API_KEY", "")
os.environ.setdefault("CHHAYA_API_KEYS", "")
