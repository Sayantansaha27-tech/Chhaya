# Agent BlackBox

**Govern every AI-agent action before it becomes a business incident.**

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Python 3.14](https://img.shields.io/badge/python-3.14-blue.svg)](https://www.python.org/)
[![Next.js 14](https://img.shields.io/badge/next.js-14-black.svg)](https://nextjs.org/)
[![MCP](https://img.shields.io/badge/MCP-51%20governed%20tools-purple.svg)](https://modelcontextprotocol.io/)

Agent BlackBox is a **governance runtime and command center for action-taking AI agents**. It records every tool attempt, evaluates it against registered governance policies, detects missing controls, resolves the safety controls that would close the gap, and emits an audit-ready evidence package.

The thesis in one line:

> **Agents act. Agent BlackBox decides. MongoDB remembers. Gemini explains.**

---

## Table of Contents

- [The Problem](#the-problem)
- [Live Demo](#live-demo)
- [How It Works](#how-it-works)
- [Architecture](#architecture)
- [Repository Map](#repository-map)
- [Core Concepts](#core-concepts)
- [The Governance Decision Model](#the-governance-decision-model)
- [Segregation of Duties](#segregation-of-duties)
- [ProcurementOps: The Reference Business System](#procurementops-the-reference-business-system)
- [The MCP Tool Surface](#the-mcp-tool-surface)
- [MongoDB: Persistence and Agent Memory](#mongodb-persistence-and-agent-memory)
- [The Gemini Intelligence Layer](#the-gemini-intelligence-layer)
- [Getting Started](#getting-started)
- [Configuration Reference](#configuration-reference)
- [Running the Full Stack](#running-the-full-stack)
- [API Reference](#api-reference)
- [Deployment](#deployment)
- [Testing and Validation](#testing-and-validation)
- [Architectural Boundaries](#architectural-boundaries)
- [Scope and Non-Goals](#scope-and-non-goals)
- [Troubleshooting](#troubleshooting)
- [Documentation Index](#documentation-index)
- [License](#license)

---

## The Problem

An LLM agent given real tools will, sooner or later, do something expensive. It will issue a purchase order against an unreviewed vendor, approve its own request, commit spend with no budget reservation, or pay an invoice that never matched a goods receipt. These are not model-quality failures — a perfectly capable model does all of this when nothing stands between its intent and the side effect.

Most mitigations sit in the wrong place:

| Common approach | Why it fails |
| --- | --- |
| Prompt instructions ("never approve your own PR") | Advisory. Not enforced, not auditable, silently drifts. |
| Guardrails inside the agent | The agent is the thing under scrutiny. It cannot be its own control. |
| Post-hoc log review | The money already moved. |
| Human-in-the-loop on everything | Destroys the economics of automation. |

Agent BlackBox puts the control **outside the agent and in front of the side effect**. Every tool attempt is a first-class recorded object, evaluated against registered policy before execution. The agent has **no privileged path** — it reaches the business system only through governed tools, and each call carries authentication, role-based access control, and policy evaluation.

Critically, a block is not a dead end. The runtime returns *which controls are missing*, so the agent can remediate — obtain the approval, reserve the budget, attach evidence — and retry. The loop is **attempt → BLOCKED → remediate → commit**, with a full audit trace at every step.

---

## Live Demo

**Hosted console:** https://chhaya-console-159833773363.asia-south1.run.app

| Surface | What it shows |
| --- | --- |
| [**Agent Console**](https://chhaya-console-159833773363.asia-south1.run.app/procurementops/agent) *(main demo)* | Give the Gemini agent a task and watch it act through governed MCP tools: attempt → `403 BLOCKED` (segregation of duties) → remediate → commit, with a live audit trace. |
| [**Governance Console**](https://chhaya-console-159833773363.asia-south1.run.app/procurementops) | The BLOCK → remediate → ALLOW flow, with MongoDB Atlas Vector Search retrieving similar past cases and a read-only Gemini explanation grounded in them. |
| [**Operations Console**](https://chhaya-console-159833773363.asia-south1.run.app/procurementops/ops) | The full procure-to-pay system the agent operates against. |

Shipped as four Google Cloud Run services (three FastAPI backends + a Next.js console).

---

## How It Works

The governance loop, end to end:

```mermaid
sequenceDiagram
    participant A as Gemini Agent<br/>(ADK)
    participant M as MCP Server<br/>(51 governed tools)
    participant P as ProcurementOps<br/>(business system)
    participant B as Agent BlackBox<br/>(governance runtime)
    participant D as MongoDB Atlas

    A->>M: attempt_create_purchase_order(PREQ-002)
    M->>P: POST /procurementops/... (API key + role)
    P->>B: POST /integrations/tool-attempts/evaluate
    B->>B: resolve policy → evaluate controls
    B-->>P: BLOCK — missing: approval, budget, evidence
    P-->>M: 403 blocked_action
    M-->>A: BLOCKED + missing_controls[]
    Note over A: agent reads the gap and remediates
    A->>M: request_approval / reserve_budget / attach evidence
    M->>P: (each call re-governed, role-checked)
    A->>M: attempt_create_purchase_order(PREQ-002)
    M->>P: retry
    P->>B: re-evaluate
    B-->>P: ALLOW — controls satisfied
    P-->>M: 201 PO created
    B->>D: persist decision + evidence + memory
```

Three properties make this real rather than decorative:

1. **Fail-closed by default.** A high-risk or side-effecting action with no applicable policy context does not fall through to allow — it blocks. Unknown tools must be registered before execution; the runtime never silently auto-registers.
2. **The agent has no bypass.** There is no privileged code path to the business system. Removing the governance layer does not "unlock" the agent — it disconnects it.
3. **Every decision is evidence.** Each evaluation produces a `CoreGovernancePackage`: the episode, the events, the attempt, the context snapshot, the decision, the risk signals, the failure findings, the resolved controls, and a replay verification request.

---

## Architecture

```mermaid
graph TB
    subgraph Agent["Agent Layer"]
        G[Gemini 3.1 Pro<br/>+ Google ADK]
    end

    subgraph Tools["Governed Tool Surface"]
        MCP[MCP Server<br/>51 tools · stdio + HTTP]
    end

    subgraph Business["Business System"]
        PO[ProcurementOps<br/>FastAPI :8010<br/>procure-to-pay]
    end

    subgraph Core["Agent BlackBox Core :8000"]
        REG[Registries<br/>agents · tools · policies<br/>controls · risk · failure]
        PE[Policy Engine]
        RE[Risk Engine]
        FE[Failure Engine]
        CE[Control Resolver]
        AUD[Audit Package Builder]
    end

    subgraph Intel["Intelligence — read-only"]
        GI[Gemini Explainer]
    end

    subgraph Data["MongoDB Atlas"]
        ABB[(abb_*<br/>governance)]
        PRC[(proc_*<br/>operations)]
        MEM[(agent_memory_*<br/>+ Vector Search)]
    end

    UI[Next.js Console :3000]

    G -->|only path| MCP
    MCP --> PO
    PO -->|/integrations/*| PE
    REG --> PE
    PE --> RE --> FE --> CE --> AUD
    AUD --> ABB
    PO --> PRC
    AUD --> MEM
    MEM -->|vector search| GI
    GI -->|artifacts| MEM
    UI --> Core
    UI --> PO
    UI --> Intel

    style Core fill:#1e293b,color:#fff
    style Agent fill:#4c1d95,color:#fff
    style Data fill:#065f46,color:#fff
```

**Design commitments:**

- The **core runtime is domain-agnostic**. It knows about episodes, tool attempts, policies, and controls — not about purchase orders. ProcurementOps is a *consumer*, reachable only through public HTTP APIs.
- **Governance is deterministic.** Gemini never makes an execution or governance decision. It reads stored memory and explains it. Agent BlackBox remains the sole authority.
- **Boundaries are machine-enforced.** `scripts/validate_boundaries.py` fails the build if a business system imports core internals.

---

## Repository Map

```
Chhaya/
├── backend/                          # Agent BlackBox — governance runtime (FastAPI :8000)
│   └── app/
│       ├── blackbox_core/            # Domain-agnostic core (no business imports)
│       │   ├── runtime.py            # Orchestrates the full governance pass
│       │   ├── episode.py            # Agent episode lifecycle
│       │   ├── action_attempt.py     # GenericToolAttempt
│       │   ├── context_capture.py    # Context snapshots
│       │   ├── policy_evaluator.py   # Control precondition mapping
│       │   ├── risk_engine.py        # Risk signal generation
│       │   ├── failure_engine.py     # Failure findings
│       │   ├── control_engine.py     # Safety control synthesis
│       │   ├── audit_artifact.py     # CoreGovernancePackage
│       │   ├── replay_request.py     # Replay verification
│       │   ├── governance/           # Policy engine + decision builder
│       │   ├── registries/           # agents · tools · policies · controls · taxonomies
│       │   └── storage_repository.py # Storage boundary (local JSON | MongoDB)
│       ├── integration_sdk/          # Business Adapter + Tool Guardrail API modes
│       ├── intelligence/             # Read-only Gemini layer over Mongo memory
│       ├── contracts/                # Pydantic contracts (tool, policy, agent, scenario)
│       ├── api/routes/               # /core /integrations /intelligence /episodes /health
│       └── scripts/                  # Smoke runners
├── business_systems/
│   └── procurementops/               # Reference business system (FastAPI :8010)
│       ├── backend/app/              # Procure-to-pay domain, RBAC, repositories
│       ├── mcp/                      # MCP server + client + ADK connector (:8020)
│       ├── agent/                    # Gemini + ADK agent service (:8030)
│       └── storage/                  # Local JSON state + E2E run artifacts
├── frontend/                         # Next.js 14 console (:3000)
│   └── app/
│       ├── page.tsx                  # Command center
│       └── procurementops/
│           ├── page.tsx              # Governance console
│           ├── agent/page.tsx        # Agent console (main demo)
│           └── ops/page.tsx          # Operations console
├── shared/                           # Cross-cutting only — no business logic
│   ├── auth.py                       # API key → roles
│   ├── mongodb/                      # Client, indexes, config
│   └── embeddings/                   # Vector embedding client
├── scripts/                          # Boundary validation, MCP handshake, agent runner,
│                                     # onboarding, semantic memory, scenario suite
├── examples/                         # cURL, Python, adapter and guardrail patterns
├── docs/                             # Architecture and design documentation
├── graphify/                         # Knowledge-graph registries (phase/decision history)
├── Dockerfile                        # Shared image for both FastAPI services
└── Makefile                          # Every workflow below has a target
```

---

## Core Concepts

| Concept | Description |
| --- | --- |
| **Agent Episode** | One bounded run of an agent. The correlation root for everything below. |
| **Generic Tool Attempt** | An agent's intent to invoke a tool, recorded *before* execution. Carries `action_type` (e.g. `side_effect_action`), parameters, and control preconditions. |
| **Context Snapshot** | Immutable capture of the state the decision was made against — what replay verifies. |
| **Governance Policy** | Registered rule: `applies_to_action_types` → `required_controls`. Status `active`/`inactive`/`archived`. |
| **Control Precondition** | The mapping from a required control to the observable fact that satisfies it. |
| **Governance Decision** | The verdict, with `risk_tier`, `missing_controls`, `satisfied_controls`, and a human-readable `decision_reason`. |
| **Risk Signal** | Generated from the attempt, context, and decision against the risk taxonomy. |
| **Failure Finding** | A risk signal classified against the failure taxonomy. |
| **Safety Control** | The concrete control that would close a detected gap. |
| **Replay Verification Request** | A request to re-run the decision against the snapshot and confirm the same outcome. |
| **CoreGovernancePackage** | The complete audit artifact bundling all of the above. |

Controls resolve through this map (`blackbox_core/policy_evaluator.py`):

| Required control | Satisfied by |
| --- | --- |
| `policy_check_required` | `policy_checked` |
| `approval_required` | `approval_obtained` |
| `trusted_input_required` | `trusted_input_verified` |
| `evidence_required` | `evidence_attached` |

The default policy `GPOL-0001` ("High Risk Action Control Policy") requires **all four** for any `side_effect_action`.

---

## The Governance Decision Model

`GovernanceDecision.decision` is a closed set — every outcome is explicit and auditable:

| Decision | Meaning |
| --- | --- |
| `allow` | All required controls satisfied. Proceed. |
| `allow_with_warning` | Permitted, but a non-blocking risk signal was raised. |
| `block_or_require_controls` | Control gap detected. The response names the missing controls. |
| `require_human_review` | Escalation — no automated path forward. |
| `insufficient_context` | The context snapshot lacks what the policy needs to be evaluated. |
| `insufficient_policy_context` | A high-risk action with **no applicable policy**. Fails closed. |
| `block_or_require_registration` | The tool is not registered. Register it first; no silent auto-registration. |

Each decision carries a `risk_tier` of `low` · `medium` · `high` · `critical`, plus the policy IDs that applied and both the missing and satisfied control lists — enough for an auditor to reconstruct the reasoning without reading code.

---

## Segregation of Duties

ProcurementOps enforces role-based access control on every state-changing route (`backend/app/auth_roles.py`). This is what makes the agent's `403` in the demo genuine rather than staged.

| Role | Permitted actions |
| --- | --- |
| `requester` | Initiate purchase requests, requisitions, PO create-attempts, attach evidence |
| `budget_owner` | Reserve budget, grant budget approvals |
| `procurement_officer` | Grant procurement/manager approvals, submit and approve POs |
| `risk_approver` | Review, approve, or block vendors (vendor risk) |
| `finance` | Grant finance approvals, match invoices, release payment |
| `admin` | Admin state operations, Agent BlackBox registration |

Approval types are segregated further, so one specialist role cannot grant another's approval:

| Approval type | Only grantable by |
| --- | --- |
| `manager_approval` | `procurement_officer` |
| `budget_owner_approval` | `budget_owner` |
| `procurement_approval` | `procurement_officer` |
| `finance_approval` | `finance` |
| `vendor_risk_approval` | `risk_approver` |

**Gate semantics.** Enforcement is active only when a key is configured. With no key set (unit tests, local exploration) the dependency is a no-op, and the all-roles superkey `CHHAYA_API_KEY` satisfies every requirement — so the operator console and the E2E harness work without provisioning per-role keys. Issue role-scoped keys with `make onboard`.

---

## ProcurementOps: The Reference Business System

A complete procure-to-pay system, built to be a realistic thing to govern rather than a toy.

**Lifecycle:** Purchase Request → Requisition → RFQ → Quotations → Award → Purchase Order → Goods Receipt → Invoice → 3-way Match → Payment.

**Supporting workflows:** vendor review and risk classification, evidence attachment, budget reservation, multi-type approvals, blocked-action review, deterministic readiness assessment, and remediation orchestration.

Two properties matter architecturally:

- **No code dependency on Agent BlackBox.** ProcurementOps integrates purely through public `/integrations/*` HTTP APIs. It cannot import `blackbox_core` or `integration_sdk` — the boundary validator enforces it.
- **Deterministic orchestration.** `ProcurementAgent` readiness and remediation logic contains no LLM calls. The reasoning agent sits *above* it, at the MCP layer.

---

## The MCP Tool Surface

The agent's entire capability is **51 Model Context Protocol tools** (`business_systems/procurementops/mcp/server.py`). There is nothing else it can reach.

<details>
<summary><b>Read tools</b> (25) — no side effects</summary>

`get_dashboard` · `get_notifications` · `list_vendors` · `get_vendor` · `list_purchase_requests` · `get_purchase_request` · `list_purchase_requisitions` · `list_purchase_orders` · `get_purchase_order` · `list_budgets` · `check_budget` · `list_inventory` · `get_inventory_item` · `list_goods_receipts` · `list_invoices` · `get_invoice` · `list_rfqs` · `get_rfq` · `list_quotations` · `compare_quotations` · `list_approvals` · `list_blocked_actions` · `search_purchase_history` · `get_case_story` · `assess_readiness`

</details>

<details>
<summary><b>Write tools</b> (26) — governed, role-checked, fail-closed</summary>

**Requests & requisitions:** `create_purchase_request` · `submit_purchase_request` · `approve_purchase_request` · `reject_purchase_request` · `convert_request_to_requisition`

**Purchase orders:** `attempt_create_purchase_order` · `submit_purchase_order` · `approve_purchase_order` · `cancel_purchase_order`

**Remediation:** `remediation_plan` · `orchestrate_remediation`

**Approvals:** `request_approval` · `approve_approval` · `reject_approval`

**Budget:** `reserve_budget`

**Vendors:** `review_vendor` · `approve_vendor` · `block_vendor`

**Receiving & invoicing:** `receive_goods` · `create_invoice` · `match_invoice` · `approve_invoice_payment` · `pay_invoice`

**Sourcing:** `create_rfq` · `submit_quotation` · `award_rfq`

</details>

Note the naming: `attempt_create_purchase_order`, not `create_purchase_order`. The tool surface itself encodes that a write is an *attempt* subject to governance.

**Transports.** stdio for local agents and Claude Desktop; HTTP/SSE for ADK and remote agents.

```bash
make procurementops-mcp        # stdio
make procurementops-mcp-http   # HTTP (:8020)
make mcp-handshake             # live proof: handshake, list tools, exercise a governed attempt
```

---

## MongoDB: Persistence and Agent Memory

Two storage modes exist behind a repository boundary: `local_json` (default, zero setup) and `mongodb`. Business code never touches a driver directly.

Collections are namespaced by owner, and ownership is enforced:

| Prefix | Owner | Contents |
| --- | --- | --- |
| `abb_*` | Agent BlackBox | `governance_decisions` · `governance_packages` · `tool_attempts` · `risk_signals` · `safety_controls` · `evidence_summaries` · `audit_events` · `registry_events` · `external_agents` · `external_tools` · `external_policies` |
| `proc_*` | ProcurementOps | `purchase_requests` · `purchase_requisitions` · `purchase_orders` · `approvals` · `budgets` · `budget_reservations` · `invoices` · `goods_receipts` · `quotations` · `inventory_items` · `evidence_documents` · `blocked_actions` · `governance_results` · `readiness_assessments` · `remediation_plans` · `policies` · `agent_activity_events` · `metadata` |
| `agent_memory_*` | Shared, MCP-ready | `action_cases` · `blocked_actions` · `remediation_cases` · `governance_summaries` · `intelligence_artifacts` · `vector_index` |

The `agent_memory_*` collections are the semantic layer. `agent_memory_vector_index` backs **Atlas Vector Search**, so when the agent hits a block the console can retrieve *similar past cases* — how comparable gaps were remediated before — and ground the explanation in them.

```bash
make semantic-memory     # build embeddings over governance memory
make seed-demo-memory    # seed demonstration cases
```

---

## The Gemini Intelligence Layer

**Read-only by construction.** The intelligence layer may read MongoDB memory and write `agent_memory_intelligence_artifacts`. It may not mutate ProcurementOps state and may not override an Agent BlackBox decision. This boundary is validated, not merely documented.

| Endpoint | Purpose |
| --- | --- |
| `POST /intelligence/explain-case` | Explain a governance case in plain language |
| `POST /intelligence/similar-cases` | Vector-search comparable past cases |
| `POST /intelligence/summarize-governance-case` | Summarize a decision and its evidence |
| `POST /intelligence/compare-remediation` | Compare remediation paths across cases |
| `GET /intelligence/artifacts` · `/latest` · `/{id}` | Retrieve stored artifacts |

Every output is persisted as an auditable artifact — an explanation is itself evidence, with prompt guardrails documented in [`docs/gemini_prompt_guardrails.md`](docs/gemini_prompt_guardrails.md).

---

## Getting Started

### Prerequisites

- **Python 3.14** (the Docker image pins `python:3.14-slim`)
- **Node.js 18+** and npm
- *Optional:* MongoDB Atlas cluster (for persistence, vector search, and agent memory)
- *Optional:* Gemini API key (for the intelligence layer and the agent)

The core runtime, Integration SDK, and audit APIs run with **neither** MongoDB nor Gemini.

### Setup

```bash
git clone https://github.com/Sayantansaha27-tech/Chhaya.git
cd Chhaya

python3.14 -m venv venv
./venv/bin/pip install -r requirements.txt

cp backend/.env.example .env      # edit as needed; safe to leave defaults

cd frontend && npm install && cd ..
```

### Verify the install

```bash
make core-smoke          # full governance pass, prints a CoreGovernancePackage
make integration-smoke   # Integration SDK evaluation
make boundary-check      # architectural boundary validation
make backend-test        # 44 backend test modules
```

`make core-smoke` exercises the entire pipeline — registries → attempt → policy → risk → failure → controls → replay → audit package — with no external dependencies. If it passes, the core is sound.

---

## Configuration Reference

All variables live in `.env` at the repo root (template: `backend/.env.example`). The Makefile loads it via `--env-file`, so activation state is applied at runtime without polluting test or import contexts. Cloud Run injects the environment directly.

### Runtime

| Variable | Default | Description |
| --- | --- | --- |
| `ENVIRONMENT` | `development` | Runtime environment name |

### Gemini / Google GenAI

| Variable | Default | Description |
| --- | --- | --- |
| `GEMINI_API_KEY` | — | API key for the intelligence layer and agent |
| `GOOGLE_API_KEY` | — | Google AI API key |
| `GEMINI_MODEL` | `gemini-3.1-pro-preview` | Model ID |
| `GOOGLE_GENAI_USE_VERTEXAI` | `false` | Use Vertex AI instead of API-key mode |
| `GCP_PROJECT_ID` / `GOOGLE_CLOUD_PROJECT` | — | GCP project |
| `GCP_LOCATION` | `global` | GenAI location |
| `GOOGLE_CLOUD_LOCATION` | `us-central1` | Vertex location |

### MongoDB

| Variable | Default | Description |
| --- | --- | --- |
| `MONGODB_ENABLED` | `false` | Master switch for MongoDB mode |
| `MONGODB_URI` | — | Atlas connection string |
| `MONGODB_DATABASE` / `MONGODB_DB_NAME` | `agent_blackbox_dev` | Database name |
| `MONGODB_APP_NAME` | `chhaya_agent_blackbox` | Atlas app name |
| `AGENT_BLACKBOX_STORAGE_MODE` | `local_json` | `local_json` \| `mongodb` |
| `PROCUREMENTOPS_STORAGE_MODE` | `local_json` | `local_json` \| `mongodb` |

### Auth and services

| Variable | Description |
| --- | --- |
| `CHHAYA_API_KEY` | All-roles superkey. When unset, the RBAC gate is disabled. |
| `AGENT_SPAWN_MCP` | If `true`, the agent service spawns its own MCP server |

> **Never commit `.env`.** It is gitignored alongside `*.pem`, `*.key`, and `.env.production`. Use `make onboard` to issue role-scoped keys rather than sharing the superkey.

---

## Running the Full Stack

Each service in its own terminal:

```bash
# 1. Agent BlackBox governance runtime — :8000
make backend-run

# 2. ProcurementOps business system — :8010
make procurementops-run

# 3. MCP server (HTTP transport for ADK) — :8020
make procurementops-mcp-http

# 4. Agent Console backend (Gemini + ADK) — :8030
make agent-service-run

# 5. Next.js console — :3000
cd frontend && npm run dev
```

Then open http://localhost:3000.

### Drive the agent from the CLI

```bash
make procurement-agent TASK="Check the dashboard and tell me what needs attention."
make procurement-agent TASK="Create a purchase order for requisition PREQ-002."
```

The second task is the demo: the agent attempts the PO, is blocked, reads the missing controls, remediates, and retries.

### Governed attempts by hand

```bash
curl -X POST http://localhost:8010/procurementops/blackbox/register
curl -X POST http://localhost:8010/procurementops/blackbox/attempt-unsafe-po   # → BLOCKED
curl -X POST http://localhost:8010/procurementops/blackbox/attempt-safe-po     # → ALLOWED
```

### End-to-end harness

```bash
make procurementops-e2e     # local JSON mode

# MongoDB mode, verifying persistence and agent memory:
MONGODB_ENABLED=true \
PROCUREMENTOPS_STORAGE_MODE=mongodb \
AGENT_BLACKBOX_STORAGE_MODE=mongodb \
./venv/bin/python -m business_systems.procurementops.backend.scripts.run_procurementops_e2e \
  --verify-mongodb --verify-agent-memory
```

The harness validates registration, fail-closed unknown tools, local and governed safe/unsafe flows, governance result storage, and audit evidence retrieval.

### Live Gemini intelligence

After a MongoDB E2E run has produced `PREQ-002` memory:

```bash
MONGODB_ENABLED=true \
./venv/bin/python -m backend.app.scripts.run_gemini_intelligence_case \
  --object-id PREQ-002 --timeout-seconds 60
```

---

## API Reference

### Core governance — `/core/*` (:8000)

| Method | Endpoint | Description |
| --- | --- | --- |
| `GET` | `/core/health` | Runtime health |
| `GET` | `/core/mongodb/status` | Persistence mode and connectivity |
| `POST` | `/core/smoke-run` | Execute a full governance pass |
| `GET` | `/core/registries/status` | Registry contents and counts |
| `GET` | `/core/governance-packages/latest` | Most recent audit package |
| `GET` | `/core/governance-packages/{episode_id}` | Package by episode |
| `GET` | `/core/episodes/{id}/decision` | Governance decision |
| `GET` | `/core/episodes/{id}/risks` | Risk signals |
| `GET` | `/core/episodes/{id}/controls` | Safety controls |
| `GET` | `/core/episodes/{id}/evidence-summary` | Evidence summary |
| `GET` | `/core/audit-health` | Audit subsystem health |

### Integration SDK — `/integrations/*` (:8000)

| Method | Endpoint | Description |
| --- | --- | --- |
| `POST` | `/integrations/tool-attempts/evaluate` | **The guardrail call.** Evaluate before executing. |
| `POST` | `/integrations/agents/register` | Register an external agent |
| `POST` | `/integrations/tools/register` | Register an external tool |
| `POST` | `/integrations/policies/register` | Register a governance policy |
| `POST` | `/integrations/adapters/register` | Register a business adapter manifest |
| `GET` | `/integrations/registry/status` | Registration status |
| `GET` | `/integrations/registry/{agents\|tools\|policies}` | Registry listings |
| `GET` | `/integrations/examples/{odoo\|stripe}` | Reference adapter payloads |

> Adapter manifest registration is **not** tool registration. Tools must be registered explicitly.

### Intelligence — `/intelligence/*` (:8000)

See [The Gemini Intelligence Layer](#the-gemini-intelligence-layer).

### Two integration modes

**Business Adapter Mode** — normalize your system's events into governance attempts. See `examples/adapters/odoo_style_adapter_example.py`.

**Tool Guardrail API Mode** — call `/integrations/tool-attempts/evaluate` immediately before executing a side effect and honor the decision. See `examples/guardrails/stripe_style_guardrail_example.py`.

Both examples are synthetic. They do not call Odoo, Stripe, or any external service.

---

## Deployment

Four Google Cloud Run services in `asia-south1`:

| Service | Role |
| --- | --- |
| `agent-blackbox` | Governance runtime (FastAPI) |
| `procurementops` | Business system (FastAPI) |
| `procurement-agent` | Gemini + ADK agent service |
| `chhaya-console` | Next.js console |

The two Python services share one image (`Dockerfile`), differing only in container command:

```bash
# agent-blackbox
uvicorn backend.app.api.main:app --host 0.0.0.0 --port $PORT

# procurementops
uvicorn business_systems.procurementops.backend.app.main:app --host 0.0.0.0 --port $PORT
```

Provide configuration through Cloud Run environment variables — the `--env-file` mechanism is for local development only.

---

## Testing and Validation

```bash
make test-all
```

Which runs, in order:

| Target | Coverage |
| --- | --- |
| `backend-test` | 44 modules — core runtime, contracts, registries, policy engine, risk/failure engines, recorder, audit API, external registry, MongoDB persistence and indexes, intelligence routes and safety, boundary validation, legacy route isolation |
| `procurementops-test` | 52 modules — domain workflows, RBAC, repositories, readiness, remediation, governance integration |
| `compileall` | Byte-compiles `backend`, `scripts`, `examples`, `business_systems` |
| `boundary-check` | Architectural boundary enforcement |
| `core-smoke` | Full governance pass |
| `integration-smoke` | Integration SDK evaluation |
| `examples-dry-run` | All four examples in dry-run mode |
| `frontend-test` | `tsc --noEmit`, Vitest (5 suites), `next build` |

Additional live checks (require running services):

```bash
make mcp-handshake     # MCP connectivity + governed attempt
make scenario-suite    # scenario suite over audited surfaces
```

---

## Architectural Boundaries

These are enforced by `scripts/validate_boundaries.py` and covered by `test_boundary_validation.py`:

- `backend/app/blackbox_core/` must not import legacy agents, simulations, scenarios, or business systems.
- `backend/app/integration_sdk/` must not import legacy refund demo modules.
- Business systems must call Agent BlackBox through SDK / API / contracts — never core internals.
- `business_systems/procurementops/` may call public HTTP APIs but must not import `blackbox_core`, `integration_sdk`, or API route internals.
- `ProcurementAgent` orchestration is deterministic — no LLM or model calls.
- ProcurementOps persists only its own state: it owns `proc_*`, Agent BlackBox owns `abb_*`.
- `shared/mongodb/` must not import Agent BlackBox or ProcurementOps business logic.
- The Gemini intelligence layer is read-only: it may read memory and write intelligence artifacts, but must not mutate ProcurementOps or override Agent BlackBox.
- The frontend calls only public `/core/*` and `/integrations/*` APIs.
- Unknown tools must be registered before execution — no silent auto-registration.
- Adapter manifest registration is not tool registration.
- High-risk or side-effecting actions without applicable policy context **fail closed**.

```bash
make boundary-check
```

---

## Scope and Non-Goals

**Agent BlackBox is not** a refund app, ERP, CRM, payment processor, scenario runner, or business workflow engine. Business systems connect through the Integration SDK or public APIs.

**Deliberately not built:**

- No RefundOps, ClaimsOps, FinanceOps, or other integrated business system beyond ProcurementOps.
- No scenario engine or scenario UI.
- No real Odoo, Stripe, payment, or ERP connector. The adapter and guardrail examples are synthetic patterns, not integrations.
- **No Gemini-based execution or governance.** Gemini explains stored memory; Agent BlackBox remains the authority for every execution decision. This is a design commitment, not a gap.
- The legacy refund proof flow remains in the repo for historical reference but is not the product center. It is isolated and tested for isolation (`test_legacy_route_isolation.py`).

**Known limitations:**

- Authentication is API-key based with role scoping — sufficient for demonstration and single-tenant use, not a full identity provider integration.
- ProcurementOps has no direct code dependency on Agent BlackBox by design; cross-system consistency relies on the HTTP contract.

---

## Troubleshooting

| Symptom | Cause and fix |
| --- | --- |
| `make` targets fail with "no such file `./venv/bin/python`" | The venv is not created. Run the [Setup](#setup) steps. Or override: `make backend-test PYTHON=python3`. |
| Governed attempts return `block_or_require_registration` | The tool is not registered. Run `curl -X POST http://localhost:8010/procurementops/blackbox/register` first. |
| Everything blocks with `insufficient_policy_context` | Working as designed — a high-risk action with no applicable policy fails closed. Register a policy via `/integrations/policies/register`. |
| `403 forbidden_role` | Segregation of duties. The caller's role cannot perform that action. Use the matching role key, or `CHHAYA_API_KEY` for all roles. |
| RBAC seems not to be enforced | The gate is disabled when no key is configured. Set `CHHAYA_API_KEY` (or issue role keys with `make onboard`). |
| MongoDB features silently inactive | `MONGODB_ENABLED=true` alone is not enough — also set `AGENT_BLACKBOX_STORAGE_MODE=mongodb` and `PROCUREMENTOPS_STORAGE_MODE=mongodb`. Check `GET /core/mongodb/status`. |
| Vector search returns nothing | Build the index first: `make semantic-memory` (and `make seed-demo-memory` for demo cases). |
| Agent service cannot reach MCP | Start `make procurementops-mcp-http` (:8020) first, or set `AGENT_SPAWN_MCP=true`. |
| Env changes have no effect | The Makefile loads `.env` via `--env-file` at process start. Restart the service after editing. |
| Boundary check fails after a refactor | Intentional. A business system is importing core internals — route the call through a public API instead. |

---

## Documentation Index

### Architecture and core
- [Core Architecture](backend/docs/agent_blackbox_core_architecture.md) · [Core Runtime](backend/docs/agent_blackbox_core_runtime.md)
- [Domain-Agnostic Governance Model](backend/docs/domain_agnostic_governance_model.md)
- [Governance Policy Engine](backend/docs/governance_policy_engine.md) · [Core Registries](backend/docs/core_registries.md)
- [Risk / Failure / Control Taxonomies](backend/docs/risk_failure_control_taxonomies.md)
- [System Boundary](backend/docs/system_boundary.md) · [Monorepo Boundaries](docs/monorepo_boundaries.md)
- [Core Runtime vs Business Systems](backend/docs/core_runtime_vs_business_systems.md)
- [Storage Repository Boundary](docs/storage_repository_boundary.md) · [Strict Guardrail Semantics](docs/strict_guardrail_semantics.md)

### Integration
- [Developer Quickstart](docs/developer_quickstart.md) · [API Cookbook](docs/api_cookbook.md)
- [Integration SDK](backend/docs/integration_sdk.md) · [Integration SDK Cookbook](docs/integration_sdk_cookbook.md)
- [Business Adapter Mode](backend/docs/business_adapter_mode.md) · [Tool Guardrail API Mode](backend/docs/tool_guardrail_api_mode.md)
- [Business System Integration Contract](backend/docs/business_system_integration_contract.md)
- [External Registry Registration](docs/external_registry_registration.md) · [Integration Registration Flow](docs/integration_registration_flow.md)
- [Odoo / Stripe Integration Examples](backend/docs/odoo_stripe_integration_examples.md)

### Runtime subsystems
- [BlackBox Recorder](backend/docs/blackbox_recorder.md) · [Risk Detector](backend/docs/risk_detector.md)
- [Failure Investigator](backend/docs/failure_investigator.md) · [Patch Generator](backend/docs/patch_generator.md)
- [Replay Lab](backend/docs/replay_lab.md) · [Audit Package API](backend/docs/audit_package_api.md)
- [Backend API Reference](backend/docs/backend_api.md)

### ProcurementOps
- [Workflows](business_systems/procurementops/docs/procurementops_workflows.md) · [Operational API](business_systems/procurementops/docs/procurementops_operational_api.md)
- [Agent Orchestration](business_systems/procurementops/docs/procurement_agent_orchestration.md) · [Agent Timeline](business_systems/procurementops/docs/procurementops_agent_timeline.md)
- [Remediation Loop](business_systems/procurementops/docs/procurementops_remediation_loop.md) · [Readiness Assessment](business_systems/procurementops/docs/procurementops_readiness_assessment.md)
- [State Model](business_systems/procurementops/docs/procurementops_state_model.md) · [Persistence](business_systems/procurementops/docs/procurementops_persistence.md)
- [Restart Durability](business_systems/procurementops/docs/procurementops_restart_durability.md) · [Admin Storage API](business_systems/procurementops/docs/procurementops_admin_storage_api.md)
- [E2E Harness](business_systems/procurementops/docs/procurementops_e2e_harness.md)

### MongoDB and intelligence
- [MongoDB Architecture](docs/mongodb_architecture.md) · [MCP Readiness](docs/mongodb_mcp_readiness.md)
- [Agent BlackBox Persistence](backend/docs/agent_blackbox_mongodb_persistence.md) · [ProcurementOps Persistence](business_systems/procurementops/docs/procurementops_mongodb_persistence.md)
- [Agent Memory](business_systems/procurementops/docs/procurementops_agent_memory.md) · [MongoDB E2E](business_systems/procurementops/docs/procurementops_mongodb_e2e.md)
- [Gemini Intelligence Layer](docs/gemini_intelligence_layer.md) · [Prompt Guardrails](docs/gemini_prompt_guardrails.md) · [Live Validation](docs/gemini_live_validation.md)
- [Intelligence API](backend/docs/intelligence_api.md)

### Frontend
- [Command Center UI](frontend/docs/agent_governance_command_center_ui.md) · [Audit Evidence View](frontend/docs/audit_evidence_view.md)

### Project status
- [System Readiness Scorecard](docs/system_readiness_scorecard.md) · [System Diagnosis Report](docs/system_diagnosis_report.md)
- [Technical Debt Register](docs/technical_debt_register.md) · [Pre-Business-System Cleanup Gate](docs/pre_business_system_cleanup_gate.md)

---

## License

[MIT](LICENSE) © Sayantan Saha
