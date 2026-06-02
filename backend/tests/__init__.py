"""Backend tests.

Pin a hermetic storage configuration so the suite never inherits the developer's
.env runtime activation (MongoDB/Gemini) and never opens real network connections.
This runs at test-package import, before any test triggers config loading.
``load_mongodb_config()`` reads .env with ``os.environ.setdefault``, so these
explicit values win; using ``setdefault`` here still lets an operator force a
different backend via a real shell export for intentional integration runs.
"""

import os

os.environ.setdefault("MONGODB_ENABLED", "false")
os.environ.setdefault("AGENT_BLACKBOX_STORAGE_MODE", "local_json")
os.environ.setdefault("PROCUREMENTOPS_STORAGE_MODE", "local_json")
# Keep the API-key auth gate open in tests (empty == disabled) regardless of dev .env.
os.environ.setdefault("CHHAYA_API_KEY", "")
os.environ.setdefault("CHHAYA_API_KEYS", "")
