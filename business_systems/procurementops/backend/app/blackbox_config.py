"""Agent BlackBox HTTP boundary configuration for ProcurementOps."""

from __future__ import annotations

import os


AGENT_BLACKBOX_BASE_URL = os.environ.get("AGENT_BLACKBOX_BASE_URL", "http://localhost:8000")
AGENT_BLACKBOX_INTEGRATION_MODE = "http"
AGENT_BLACKBOX_TIMEOUT_SECONDS = float(os.environ.get("AGENT_BLACKBOX_TIMEOUT_SECONDS", "10"))
