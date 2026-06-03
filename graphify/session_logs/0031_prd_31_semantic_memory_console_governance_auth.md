# Session Log - PRD 31 Semantic Agent Memory + Governance Console + Coverage/Auth Hardening

Date: 2026-06-01

## Goal

Make Chhaya real-world usable and hackathon-worthy: activate live MongoDB, turn it into semantic agent memory (Atlas Vector Search + Gemini RAG), build a hosted ProcurementOps Governance Console, then harden the system after scenario testing.

## Implemented

### Runtime activation (P0)

- `.env` runtime switches (`MONGODB_ENABLED`, `MONGODB_DATABASE`, `AGENT_BLACKBOX_STORAGE_MODE=mongodb`, `PROCUREMENTOPS_STORAGE_MODE=mongodb`); fixed a trailing space on `GEMINI_API_KEY`.
- Servers load `.env` via uvicorn `--env-file` (Makefile `backend-run` / `procurementops-run`); no import-time env load. Live `abb_*`, `proc_*`, `agent_memory_*` writes verified on Atlas.

### Semantic agent memory (Phase A)

- `shared/embeddings/` generic Gemini embedding capability (default `text-embedding-005`, cached client, deterministic fallback).
- `agent_memory_action_cases` gain `search_text` + `embedding`; Atlas Vector Search index `agent_memory_vector_index`; `shared/mongodb/vector_search.py` retrieval.
- `backend/app/intelligence/similar_case_retriever.py` grounds Gemini in vector-retrieved similar cases; new `POST /intelligence/similar-cases`; artifacts record `similar_case_ids`.
- `scripts/build_semantic_memory.py` (index + backfill) and `scripts/seed_demo_memory.py` (historical cases). Embedding kept off the governed critical path (`AGENT_MEMORY_EMBED_ON_WRITE=false`) after a 74s→7s latency fix.

### Governance Console (Phase B)

- `GET /procurementops/agent/case-story/{id}` composite read.
- Next.js `/procurementops` console (`GovernanceConsole`, `SimilarCasesPanel`, `GeminiExplanationPanel`) + Reset button; linked from the Command Center top bar; ProcurementOps CORS for `:3000`.

### Governance coverage hardening (close the side door)

- Scenario testing found raw `/purchase-orders/{id}/submit|approve` could advance an unsafe PO to `approved`, bypassing governance.
- Registered `submit_purchase_order` + `approve_purchase_order` tools under policy `PROC-BB-POL-001`; added ABB-governed audited `/blackbox/purchase-orders/{id}/submit|approve`; added an always-on local control gate on the raw routes (403 on unsatisfied controls). Mapper parametrized by `tool_id`.

### API-key authentication (P0)

- `shared/auth.py` `ApiKeyAuthMiddleware` gates all mutations behind `CHHAYA_API_KEY`; reads/health open; enforced only when set. Key forwarded by frontend (`NEXT_PUBLIC_CHHAYA_API_KEY`), inter-service client, and E2E harness. CORS kept outermost.

## Test Hermeticity

`load_mongodb_config()` always loads `.env`, which leaked runtime config into tests. Pinned `MONGODB_ENABLED=false`, `*_STORAGE_MODE=local_json`, `PROCUREMENTOPS_ALLOW_STATE_RESET=false`, `CHHAYA_API_KEY=""` in the backend and ProcurementOps test package `__init__` files. Also fixed a pre-existing process-global index-guard ordering flaw and an E2E harness `?full=true` query-string mismatch.

## Validation

- Backend 211, ProcurementOps 111, frontend 16 tests; boundary validation; E2E `--fast-hackathon` PASSED.
- Live scenario suites: governed path correct (allow safe / block unsafe / remediate→allow); side door closed (unauth mutation → 401, authed-but-unsafe → 403); inter-service auth chain works.

## Decisions

DEC-101 through DEC-108 (runtime activation, semantic memory, embedding model/off-path, RAG, console, governance coverage, auth gate, test hermeticity).

## Stabilization (2026-06-02, per dev-team review)

The dev team flagged process drift: PRD 30.1 (fast path + Mongo/index/status optimization) was partially implemented and never recorded in Graphify, and Phase 31 landed ahead of Graphify/session-log consistency. Stabilization steps completed:

- Graphify reconciled: recorded Phase 30.1 (partial, retroactive), clarified Phase 31 scope (it fulfils the planned PRD 31 Operator UI), Open Questions Q32/Q33, decision_log DEC-101..108, component/api/data/constraints registries, and project_graph.json (version 31).
- Baseline commit established: `157ca7d` (first commit in the repo; secrets git-ignored; generated e2e/state artifacts and graphify-out cache git-ignored).
- Live validation reruns (real Atlas + Gemini, auth active):
  - Full Mongo E2E (3 runs, full status, `--verify-mongodb --verify-agent-memory`): 33/33 PASS.
  - Fast Mongo E2E (`--fast-hackathon` + verify flags): 17/17 PASS.
  - Live Gemini: `/intelligence/health` live_ready; similar-cases retrieved (3); explain-case `generated`, no warnings, grounded on 3 cases; artifact persisted to `agent_memory_intelligence_artifacts`.

## Post-Phase-31 Hardening (2026-06-02)

- Governance-coverage audit (all 48 mutating endpoints): commit points fully governed, no ungoverned path. Residual = segregation of duties (Q34).
- Input/idempotency: budget-reservation idempotency (no double-debit); unknown requisition -> 404. Remediation apply-all already idempotent.
- RBAC / segregation of duties (DEC-111, resolves Q34): role-mapped API keys + `require_role` on SoD-critical routes (requester/budget_owner/procurement_officer/risk_approver/admin). 6 RBAC tests + live.
- Live scenario suite: `scripts/run_scenario_suite.py` (`make scenario-suite`) — 18 checks over the audited surfaces, 18/18 green.

## Hardening Close-Out (2026-06-03)

- Q32 fixed: the `--fast-hackathon` E2E now runs the `persistence_remediation_reload` step whenever `--verify-mongodb` is set, so a clean fast run self-creates the readiness/remediation/timeline records and passes persistence verification (verified from a cleared Mongo state, 18/18).
- RBAC refined (DEC-112): per-approval-type segregation — each `ApprovalType` may be granted only by its specialist role (`enforce_approval_type_role`); 7 RBAC tests. Same-identity-approval prevention deferred (needs per-user identities, not role keys).
- Validation: backend 211, ProcurementOps 120, boundary, live scenario suite 18/18, full + fast Mongo E2E green.

## Next Session

Local testing pass (user), then deployment planning. Lower priority: rate limiting, gating sensitive reads, same-identity-approval (needs per-user identities), Cloud Run deployment + demo video.
