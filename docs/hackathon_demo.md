# Hackathon Demo Runbook — Semantic Governance Console

This is the end-to-end demo for the Google Cloud Rapid Agent Hackathon (MongoDB track):
a real agent attempts a business action, **Agent BlackBox** governs it before execution,
**MongoDB Atlas** remembers it, and **Gemini** explains it — grounded in semantically
similar past cases retrieved via **Atlas Vector Search**.

## What it proves

```
ProcurementAgent attempts create_purchase_order
  → Agent BlackBox BLOCKS it (missing approval / evidence / vendor controls)
  → remediation is planned + applied
  → governed retry is ALLOWED
  → Gemini explains the case, grounded in similar past governance cases (vector search)
```

- **MongoDB is the agent's semantic memory**, not just storage: `agent_memory_action_cases`
  documents carry an embedding, indexed by Atlas Vector Search (`agent_memory_vector_index`).
- **Gemini is read-only**: it explains/retrieves; Agent BlackBox remains the execution authority.

## Prerequisites (.env)

The repo `.env` (git-ignored) must contain the live activation switches:

```
MONGODB_URI=...                         # Atlas SRV URI
MONGODB_ENABLED=true
MONGODB_DATABASE=agent_blackbox
AGENT_BLACKBOX_STORAGE_MODE=mongodb
PROCUREMENTOPS_STORAGE_MODE=mongodb
PROCUREMENTOPS_ALLOW_STATE_RESET=true   # lets the console reset the scenario
CHHAYA_API_KEY=<some-secret>            # enables the API-key auth gate on mutations
GOOGLE_GENAI_USE_VERTEXAI=TRUE
GCP_PROJECT_ID=...                       # or GEMINI_API_KEY=...
GCP_LOCATION=global
# optional: EMBEDDING_MODEL=text-embedding-005  EMBEDDING_DIMENSIONS=768
```

The frontend needs the same key. Create `frontend/.env.local` (git-ignored):

```
NEXT_PUBLIC_API_BASE_URL=http://localhost:8000
NEXT_PUBLIC_PROC_API_BASE_URL=http://localhost:8010
NEXT_PUBLIC_CHHAYA_API_KEY=<same-secret>
```

**Auth gate:** every state-changing request (POST/PUT/PATCH/DELETE) requires the key via
`X-API-Key` or `Authorization: Bearer`; reads/health are open. The gate is enforced only
when `CHHAYA_API_KEY` is set (so unit tests, which run without it, stay open). The frontend,
the ProcurementOps→Agent BlackBox inter-service client, and the E2E harness all forward the key.

**Role-based authorization (segregation of duties):** `CHHAYA_API_KEY` is the all-roles
superkey (used by the console/E2E). Configure role-scoped keys with `CHHAYA_API_KEYS`
(`key:role1|role2,...`) to enforce SoD — a `requester` key can attempt a PO but is `403`'d
on approving the vendor, granting approvals, reserving budget, or committing the PO. Roles:
`requester`, `budget_owner`, `procurement_officer`, `risk_approver`, `admin`. Example:

```
CHHAYA_API_KEYS=req-key:requester,bud-key:budget_owner,proc-key:procurement_officer,risk-key:risk_approver,admin-key:admin
```

## Start the system

```bash
# 1. Agent BlackBox API (:8000) and ProcurementOps API (:8010) — both load .env via --env-file
make backend-run          # in one terminal
make procurementops-run   # in another terminal

# 2. Seed historical agent memory + build the Atlas vector index (one-time / refresh)
make seed-demo-memory     # 5 clearly-labelled historical governance cases (with embeddings)
make semantic-memory      # ensures the vector index + embeds any new cases

# 3. Governance console (Next.js, :3000)
cd frontend && npm run dev
```

Open **http://localhost:3000/procurementops** (also linked from the Command Center top bar).

## Demo click-path (≈90 seconds)

1. **Warm up once (off camera):** click **Ask Gemini to explain** once — the first embedding
   call per server process pays a ~12s cold start; subsequent calls are sub-second.
2. Click **Reset scenario** — restores `PREQ-002` to its unsafe seed state.
3. Click **Run governed flow** — watch the stages:
   - *Agent attempts PO* → *Agent BlackBox decision: **BLOCKED*** (missing controls listed)
   - *Remediation applied* → *Governed retry: **ALLOWED***
4. Click **Ask Gemini to explain** — see the grounded explanation plus the **Similar past
   governance cases** panel (cosine match scores from Atlas Vector Search).

## Verify from the CLI (no UI)

```bash
# live status
curl -s localhost:8000/intelligence/health
curl -s localhost:8010/procurementops/admin/mongodb-status | python3 -m json.tool

# repeatable proof
curl -s -X POST localhost:8010/procurementops/admin/reset-state
curl -s -X POST localhost:8010/procurementops/blackbox/register
curl -s -X POST localhost:8010/procurementops/blackbox/attempt-create-po/PREQ-002      # governed_blocked
curl -s -X POST localhost:8010/procurementops/agent/orchestrate-remediation/PREQ-002 \
  -H 'Content-Type: application/json' -d '{"applied_by":"operator","apply_remediation":true}'  # allowed
curl -s -X POST localhost:8000/intelligence/similar-cases -H 'Content-Type: application/json' -d '{"object_id":"PREQ-002"}'
curl -s -X POST localhost:8000/intelligence/explain-case  -H 'Content-Type: application/json' -d '{"object_id":"PREQ-002"}'
```

## Tests

```bash
make backend-test          # 211 tests
make procurementops-test   # 119 tests (incl. RBAC)
make boundary-check        # one-way boundary validation
cd frontend && npm test    # 16 component/render tests

# Live, end-to-end scenario suite (needs the servers running) — 18 checks across
# auth, governance, the closed side door, remediation, idempotency, input validation,
# RBAC segregation of duties, and the Gemini grounded explanation:
make scenario-suite
```

## Notes / constraints honoured

- Agent BlackBox stays generic (no procurement specifics in core); ProcurementOps reaches it
  only through public `/integrations/*` HTTP + `shared/*`.
- Gemini never mutates state or overrides decisions; retrieval and explanation are read-only.
- Embeddings are kept off the governed critical path (`AGENT_MEMORY_EMBED_ON_WRITE=false` default);
  the memory bank is embedded by `make semantic-memory`.
- Secrets live only in the git-ignored `.env`; status APIs mask the Mongo URI and Gemini key.

## Not included (deployment)

Cloud Run deployment is out of scope for this build. The two FastAPI apps already read env via
`--env-file` locally and platform-injected env on Cloud Run (`setdefault` semantics), and the
Atlas vector index must exist in the target cluster (`make semantic-memory`).
