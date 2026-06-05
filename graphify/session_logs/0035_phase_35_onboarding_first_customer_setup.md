# Session Log - Phase 35 Onboarding (First-Customer Setup)

Date: 2026-06-05

## Goal

Let a brand-new operator (the user is the first customer — a store owner) stand up their own procurement world — vendors, budgets, inventory, and role-scoped keys for their team and the agent — without editing seed files (DEC-119; resolves Q37 + the Q36 agent-key residual).

## Implemented

### 35.1 / 35.2 Foundational creates + provisioning (commit bc32312)

- Repository (base + local_json + mongo persist wrappers): `create_vendor`, `create_budget`, `create_inventory_item` with a delete-safe `_next_seq_id` (`VEND-/BUD-/ITEM-`). New vendors default to `pending_review` (governance-meaningful; `approved` on create marks compliance compliant/verified). Reuses the existing `proc_vendors`/`proc_budgets`/`proc_inventory_items` Mongo collections — no new collections.
- `provision_organization(organization, vendors[], budgets[], inventory_items[])` — one idempotent call that creates via the same methods an operator uses (so persistence applies everywhere); skips entries whose explicit id/sku already exists. `onboarding_status()` returns a readiness checklist (has_vendors / approved_vendor / budget / inventory / policies) + counts + next_steps.
- Routes: `POST /vendors` (PROC_OFFICER|ADMIN), `POST /budgets` (BUDGET_OWNER|ADMIN), `POST /inventory` (PROC_OFFICER|ADMIN), `POST /onboarding/provision` (ADMIN), `GET /onboarding/status` (open). Schemas: VendorCreateRequest / BudgetCreateRequest / InventoryItemCreateRequest / OnboardingProvisionRequest.

### 35.3 Role-scoped key issuance (commit 765d64d)

- `shared/auth.py`: `new_api_key()` (secrets-based) + `format_role_keys()` (inverse of `load_role_keys`).
- `scripts/onboard.py` (`make onboard`): issues a superkey + one key per role + a **distinct, role-scoped agent key**, emits the `.env` block (`CHHAYA_API_KEY` / `CHHAYA_API_KEYS` / `CHHAYA_MCP_API_KEY`) and setup steps. `--agent-role requester` for tighter SoD; `--sample-world` prints a provision payload. Resolves the Phase 33/34 residual: the agent runs under its own auditable identity.

### 35.4 Onboarding UI (commit f0055c5)

- Operations Console: Add-create forms on the Vendors/Budgets/Inventory tabs (POST the new routes; optional id/sku auto-generate when blank) and a new `kind: "onboarding"` tab (`OnboardingView`) rendering the readiness checklist + counts + next-steps from `GET /onboarding/status`.

## Design (DEC-119)

Onboarding creates through the governed API (never seed files), so provisioned data obeys the same persistence (all three backends), validation, and RBAC as everything else — no privileged seed path. Provisioning is idempotent (safe to re-run). Keys are **issued** (an `.env` block), not minted at runtime, because auth is environment-based; the agent must run under its own role-scoped key.

## Fixes

- `Vendor.vendor_status` is a Literal (`approved`/`pending_review`/`blocked`/`expired`) — initial default "active" failed validation; corrected the create default + schema to `pending_review`.

## Validation

- ProcurementOps suite 162 tests (+11 onboarding: creation, literal-status validation, idempotent provisioning, readiness flip, key-bundle round-trip); boundary green; compile clean.
- Frontend 19 vitest tests (onboarding tab + checklist + next steps via a path-aware opsGet mock); `tsc` + `next build` green.
- In-process TestClient (memory mode): provision creates vendor/budget/inventory, checklist → ready, `POST /vendors` auto-IDs VEND-004.
- **Persistence**: provisioned entities survive a fresh `LocalJsonProcurementOpsRepository` reload from the same dir (vendor approved, budget available 100000, inventory stock 15; checklist all-true).
- `make onboard` smoke: issues per-role + agent keys, emits the `.env` block.

Note: the long-running `:8010` server (started earlier by the user) predates these routes; it needs a restart to expose them live. Verified via TestClient + persistence round-trip instead.

## Graphify

Updated current_state, phase_registry (Phase 35 + Active/Next), decision_log (DEC-119), api_registry (Phase 35 routes), component_registry (4 components), entity_registry (provision/status, agent key, make onboard), data_model_registry (request schemas), constraints (Phase 35 onboarding constraint), open_questions (Q37 resolved), project_graph.json (v35, +12 nodes / +22 edges), README pointer, onboarding doc, and this session log.

## Next

Cloud Run deployment + demo video — the final hackathon-submission steps (submission target Mon 2026-06-08; deadline Thu 2026-06-11).
