PYTHON ?= ./venv/bin/python

ENV_FILE ?= .env

.PHONY: backend-test frontend-test core-smoke integration-smoke boundary-check compileall test-all examples-dry-run backend-run procurementops-test procurementops-run procurementops-e2e semantic-memory seed-demo-memory scenario-suite procurementops-mcp procurementops-mcp-http mcp-handshake procurement-agent onboard

backend-test:
	$(PYTHON) -m unittest discover backend/tests

procurementops-test:
	$(PYTHON) -m unittest discover business_systems/procurementops/backend/tests

# --env-file loads .env into the process before the app imports, so MongoDB/Gemini
# activation env (MONGODB_ENABLED, *_STORAGE_MODE, GEMINI_API_KEY, ...) is applied
# at runtime without polluting test/import contexts. Cloud Run injects env directly.
backend-run:
	$(PYTHON) -m uvicorn backend.app.api.main:app --reload --port 8000 --env-file $(ENV_FILE)

procurementops-run:
	$(PYTHON) -m uvicorn business_systems.procurementops.backend.app.main:app --reload --port 8010 --env-file $(ENV_FILE)

semantic-memory:
	$(PYTHON) -m scripts.build_semantic_memory

seed-demo-memory:
	$(PYTHON) -m scripts.seed_demo_memory

# Live scenario suite over the audited surfaces (needs ABB :8000 + ProcurementOps :8010 running).
scenario-suite:
	$(PYTHON) -m scripts.run_scenario_suite

procurementops-e2e:
	$(PYTHON) -m business_systems.procurementops.backend.scripts.run_procurementops_e2e

# ProcurementOps MCP server (Phase 33). Proxies the governed ProcurementOps API
# as MCP tools. stdio is for local agents / Claude Desktop; --http for ADK/remote.
# Needs the ProcurementOps backend running (procurementops-run) + .env loaded so
# the tools can authenticate (CHHAYA_API_KEY) and reach :8010.
procurementops-mcp:
	$(PYTHON) -m business_systems.procurementops.mcp.server

procurementops-mcp-http:
	$(PYTHON) -m business_systems.procurementops.mcp.server --http

# Live MCP connectivity proof: spawns the server over stdio, handshakes, lists
# tools, and exercises a read + the governed PO attempt against the running API.
mcp-handshake:
	$(PYTHON) -m scripts.mcp_handshake

# Gemini + ADK procurement agent (Phase 34). Operates ProcurementOps through the
# MCP tools (governed). Needs: backend (procurementops-run), MCP HTTP server
# (procurementops-mcp-http), GEMINI_API_KEY, and CHHAYA_API_KEY. Pass a task:
#   make procurement-agent TASK="Check the dashboard and tell me what needs attention."
procurement-agent:
	$(PYTHON) -m scripts.run_procurement_agent "$(TASK)"

# Onboarding (Phase 35): issue role-scoped API keys (incl. the agent's) + setup steps.
#   make onboard                         # print key bundle + .env block + next steps
#   make onboard ARGS="--agent-role requester"
#   make onboard ARGS="--sample-world"   # print a sample provision payload
onboard:
	$(PYTHON) -m scripts.onboard $(ARGS)

# Agent Console backend: HTTP service around the Gemini + ADK agent (:8030).
# Needs ProcurementOps (:8010) + the MCP server (:8020) running, or set
# AGENT_SPAWN_MCP=true to have the service spawn the MCP server itself.
agent-service-run:
	$(PYTHON) -m uvicorn business_systems.procurementops.agent.service:app --port 8030 --env-file $(ENV_FILE)

frontend-test:
	cd frontend && npm run typecheck && npm test && npm run build

core-smoke:
	$(PYTHON) -m backend.app.scripts.run_core_blackbox_smoke

integration-smoke:
	$(PYTHON) -m backend.app.scripts.run_integration_sdk_smoke

boundary-check:
	$(PYTHON) scripts/validate_boundaries.py

compileall:
	$(PYTHON) -m compileall backend scripts examples business_systems

examples-dry-run:
	$(PYTHON) examples/python/evaluate_tool_attempt.py --dry-run
	$(PYTHON) examples/python/fetch_audit_package.py --dry-run
	$(PYTHON) examples/adapters/odoo_style_adapter_example.py --dry-run
	$(PYTHON) examples/guardrails/stripe_style_guardrail_example.py --dry-run

test-all: backend-test procurementops-test compileall boundary-check core-smoke integration-smoke examples-dry-run frontend-test
