# Agent BlackBox

Govern every AI-agent action before it becomes a business incident.

Agent BlackBox is a governance runtime and command center for action-taking AI agents. It records tool attempts, evaluates governance policies, detects missing controls, generates safety controls, and produces audit-ready evidence packages.

Agent BlackBox is not a refund app, ERP, CRM, payment processor, scenario runner, or business workflow engine. Business systems connect through the Integration SDK or public APIs.

## Live Demo

- **Hosted console:** https://chhaya-console-159833773363.asia-south1.run.app
- **Agent Console (main demo):** [`/procurementops/agent`](https://chhaya-console-159833773363.asia-south1.run.app/procurementops/agent) — give the Gemini agent a task and watch it act through governed MCP tools: *attempt → BLOCKED (403, segregation of duties) → remediate → commit*, with a live audit trace.
- **Governance Console:** [`/procurementops`](https://chhaya-console-159833773363.asia-south1.run.app/procurementops) — the BLOCK → remediate → ALLOW flow, with MongoDB Atlas Vector Search retrieving similar past cases and a read-only Gemini explanation.
- **Operations Console:** [`/procurementops/ops`](https://chhaya-console-159833773363.asia-south1.run.app/procurementops/ops) — the full procure-to-pay system the agent operates.

**Architecture.** A Gemini (3.1 Pro) + Google ADK agent acts **only** through ~51 governed Model Context Protocol (MCP) tools — no privileged path. Agent BlackBox evaluates every spend commitment before it executes; authentication, role-based access control (segregation of duties), and governance apply to every call. MongoDB Atlas is the agent's semantic memory via Atlas Vector Search, and Gemini explains decisions grounded in it. Shipped as four Google Cloud Run services (FastAPI backends + a Next.js console). *Agents act. Agent BlackBox decides. MongoDB remembers. Gemini explains.*

## Current Platform

- Generic core runtime for agent episodes, tool attempts, context snapshots, policies, risk signals, failure findings, safety controls, replay verification requests, and CoreGovernancePackage artifacts.
- Core registries for agents, tools, policies, controls, risk taxonomy, and failure taxonomy.
- Governance Policy Engine that evaluates generic tool attempts against registered definitions.
- Integration SDK with Business Adapter Mode and Tool Guardrail API Mode.
- Command Center UI for runtime health, registries, attempts, decisions, risks, controls, integrations, and audit evidence.
- Audit Package API for retrieving full CoreGovernancePackage evidence.
- Pre-business-system cleanup hardening: generated runtime IDs, schema versions, storage repository boundary, registry source boundary, strict unknown-tool/no-policy guardrail behavior, and expanded boundary validation.
- External registry persistence for generic agent, tool, and policy registrations under local JSON.
- ProcurementOps standalone system under `business_systems/procurementops/` with procurement seed data, read APIs, local tools, ProcurementAgent behavior, action-attempt logs, blocked-action logs, and governed Agent BlackBox routes through public HTTP APIs.
- ProcurementOps E2E harness for repeat validation of registration, fail-closed unknown tools, local safe/unsafe flows, governed safe/unsafe flows, governance result storage, and audit/evidence retrieval.
- Lean ProcurementOps workflows for vendor review, purchase request lifecycle, evidence attachment, requisition conversion, approvals, budget reservation, PO lifecycle, blocked action review, and governance result enrichment.
- ProcurementOps deterministic readiness/remediation orchestration and local JSON state durability.
- MongoDB persistence mode for Agent BlackBox external registries/governance artifacts and ProcurementOps operational state, with MCP-ready `agent_memory_*` collections.
- Read-only Gemini intelligence layer that explains MongoDB-backed governance memory and stores auditable `agent_memory_intelligence_artifacts`.

## What Is Not Built Yet

- No RefundOps, ClaimsOps, FinanceOps, or other integrated business system.
- ProcurementOps has no frontend and no direct Agent BlackBox code dependency. It integrates only through public `/integrations/*` APIs.
- No scenario engine or scenario UI.
- No Gemini-based execution or governance. Gemini explains stored memory, but Agent BlackBox remains the authority for execution decisions.
- No deployment or authentication.
- No real Odoo, Stripe, payment, ERP, or external API connector.
- The legacy refund proof flow remains in the repo, but it is not the product center.

## Quickstart

Backend commands run from the repo root:

```bash
./venv/bin/python -m backend.app.scripts.run_core_blackbox_smoke
./venv/bin/python -m backend.app.scripts.run_integration_sdk_smoke
./venv/bin/python -m unittest discover backend/tests
./venv/bin/python -m unittest discover business_systems/procurementops/backend/tests
./venv/bin/python scripts/validate_boundaries.py
```

Start the backend API:

```bash
cd backend
../venv/bin/uvicorn app.api.main:app --reload
```

Start the frontend:

```bash
cd frontend
npm run dev
```

Open:

```text
http://localhost:3000
```

Start the standalone ProcurementOps scaffold:

```bash
./venv/bin/python -m uvicorn business_systems.procurementops.backend.app.main:app --reload --port 8010
```

Register and run governed ProcurementOps attempts after the Agent BlackBox backend is running:

```bash
curl -X POST http://localhost:8010/procurementops/blackbox/register
curl -X POST http://localhost:8010/procurementops/blackbox/attempt-unsafe-po
curl -X POST http://localhost:8010/procurementops/blackbox/attempt-safe-po
```

Run the ProcurementOps E2E harness after both services are running:

```bash
./venv/bin/python -m business_systems.procurementops.backend.scripts.run_procurementops_e2e
```

Run MongoDB-backed E2E when `MONGODB_URI` is configured:

```bash
MONGODB_ENABLED=true \
PROCUREMENTOPS_STORAGE_MODE=mongodb \
AGENT_BLACKBOX_STORAGE_MODE=mongodb \
./venv/bin/python -m business_systems.procurementops.backend.scripts.run_procurementops_e2e --verify-mongodb --verify-agent-memory
```

Run live Gemini intelligence over MongoDB memory after the MongoDB E2E has produced `PREQ-002` memory:

```bash
MONGODB_ENABLED=true \
./venv/bin/python -m backend.app.scripts.run_gemini_intelligence_case --object-id PREQ-002 --timeout-seconds 60
```

## API Examples

Run a core governance evaluation:

```bash
curl -X POST http://localhost:8000/core/smoke-run
```

Fetch latest audit package:

```bash
curl http://localhost:8000/core/governance-packages/latest
```

Evaluate a tool attempt through the Integration SDK API:

```bash
bash examples/curl/integration_evaluate_tool_attempt.sh
```

Register external definitions before evaluating real external tools:

```bash
curl -X POST http://localhost:8000/integrations/agents/register
curl -X POST http://localhost:8000/integrations/tools/register
curl -X POST http://localhost:8000/integrations/policies/register
curl http://localhost:8000/integrations/registry/status
```

## Developer Docs

- [Developer Quickstart](docs/developer_quickstart.md)
- [API Cookbook](docs/api_cookbook.md)
- [Integration SDK Cookbook](docs/integration_sdk_cookbook.md)
- [Monorepo Boundaries](docs/monorepo_boundaries.md)
- [Pre-Business-System Cleanup Gate](docs/pre_business_system_cleanup_gate.md)
- [Storage Repository Boundary](docs/storage_repository_boundary.md)
- [Strict Guardrail Semantics](docs/strict_guardrail_semantics.md)
- [External Registry Registration](docs/external_registry_registration.md)
- [Integration Registration Flow](docs/integration_registration_flow.md)
- [ProcurementOps E2E Harness](business_systems/procurementops/docs/procurementops_e2e_harness.md)
- [ProcurementOps Workflows](business_systems/procurementops/docs/procurementops_workflows.md)
- [ProcurementOps Operational API](business_systems/procurementops/docs/procurementops_operational_api.md)
- [ProcurementAgent Orchestration](business_systems/procurementops/docs/procurement_agent_orchestration.md)
- [ProcurementOps Remediation Loop](business_systems/procurementops/docs/procurementops_remediation_loop.md)
- [ProcurementOps Readiness Assessment](business_systems/procurementops/docs/procurementops_readiness_assessment.md)
- [ProcurementAgent Timeline](business_systems/procurementops/docs/procurementops_agent_timeline.md)
- [ProcurementOps Persistence](business_systems/procurementops/docs/procurementops_persistence.md)
- [ProcurementOps State Model](business_systems/procurementops/docs/procurementops_state_model.md)
- [ProcurementOps Admin Storage API](business_systems/procurementops/docs/procurementops_admin_storage_api.md)
- [ProcurementOps Restart Durability](business_systems/procurementops/docs/procurementops_restart_durability.md)
- [MongoDB Architecture](docs/mongodb_architecture.md)
- [MongoDB MCP Readiness](docs/mongodb_mcp_readiness.md)
- [Hackathon MongoDB Alignment](docs/hackathon_mongodb_partner_track_alignment.md)
- [Gemini Intelligence Layer](docs/gemini_intelligence_layer.md)
- [Gemini Prompt Guardrails](docs/gemini_prompt_guardrails.md)
- [Gemini Live Validation](docs/gemini_live_validation.md)
- [Hackathon Gemini + MongoDB + Agent BlackBox Alignment](docs/hackathon_gemini_mongodb_agentblackbox_alignment.md)
- [Intelligence API](backend/docs/intelligence_api.md)
- [Agent BlackBox MongoDB Persistence](backend/docs/agent_blackbox_mongodb_persistence.md)
- [ProcurementOps MongoDB Persistence](business_systems/procurementops/docs/procurementops_mongodb_persistence.md)
- [ProcurementOps Agent Memory](business_systems/procurementops/docs/procurementops_agent_memory.md)
- [ProcurementOps MongoDB E2E](business_systems/procurementops/docs/procurementops_mongodb_e2e.md)
- [Backend API Reference](backend/docs/backend_api.md)
- [Command Center UI](frontend/docs/agent_governance_command_center_ui.md)
- [Audit Evidence View](frontend/docs/audit_evidence_view.md)

## Examples

- `examples/curl/` contains local API cURL examples.
- `examples/python/evaluate_tool_attempt.py` evaluates a synthetic tool attempt.
- `examples/python/fetch_audit_package.py` fetches the latest audit package.
- `examples/adapters/odoo_style_adapter_example.py` shows how an ERP-style adapter normalizes an event.
- `examples/guardrails/stripe_style_guardrail_example.py` shows a pre-execution API guardrail pattern.

These examples are synthetic. They do not call Odoo, Stripe, or any external service.

## Boundary Rule

Agent BlackBox core must remain independent from legacy demos and future business systems:

- `backend/app/blackbox_core/` cannot import legacy agents, simulations, scenarios, or business systems.
- `backend/app/integration_sdk/` cannot import legacy refund demo modules.
- Future business systems must call Agent BlackBox through SDK/API/contracts, not core internals.
- `business_systems/procurementops/` may call Agent BlackBox through public HTTP APIs, but must not import `blackbox_core`, `integration_sdk`, or Agent BlackBox API route internals.
- ProcurementAgent orchestration is deterministic and must not add LLM/model calls.
- ProcurementOps persists only its own state. In MongoDB mode it owns `proc_*` collections and Agent BlackBox owns `abb_*` collections.
- Shared MongoDB utilities live under `shared/mongodb/` and must not import Agent BlackBox or ProcurementOps business logic.
- The Gemini intelligence layer is read-only: it may read MongoDB memory and write intelligence artifacts, but must not mutate ProcurementOps or override Agent BlackBox.
- Frontend calls public `/core/*` and `/integrations/*` APIs.
- Unknown tools must be registered before execution; Agent BlackBox does not silently auto-register them.
- Adapter manifest registration is not tool registration.
- High-risk or side-effect actions without applicable policy context fail closed.

Run:

```bash
./venv/bin/python scripts/validate_boundaries.py
```

## Validation

```bash
./venv/bin/python -m unittest discover backend/tests
./venv/bin/python -m unittest discover business_systems/procurementops/backend/tests
./venv/bin/python -m compileall backend scripts examples business_systems
./venv/bin/python scripts/validate_boundaries.py
./venv/bin/python -m backend.app.scripts.run_core_blackbox_smoke
./venv/bin/python -m backend.app.scripts.run_integration_sdk_smoke
cd frontend && npm run typecheck && npm test && npm run build
```
