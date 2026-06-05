# ProcurementOps Onboarding (Phase 35)

Onboarding lets a brand-new operator (the first customer is a store owner) stand
up their own procurement world — vendors, budgets, inventory, and the role-scoped
keys for their team and the agent — **without editing seed files**. Everything is
created through the same governed API the operator and agent use, so it persists
in every backend (in-memory / local JSON / MongoDB).

## Create the foundational entities

New POST routes fill the gaps that previously only existed as seed data:

| Route | Role | Creates |
| --- | --- | --- |
| `POST /procurementops/vendors` | procurement_officer / admin | a vendor (defaults to `pending_review`; approve it before use) |
| `POST /procurementops/budgets` | budget_owner / admin | a budget (available = allocated) |
| `POST /procurementops/inventory` | procurement_officer / admin | an inventory SKU |

Ids are optional — omit `vendor_id` / `budget_id` / `sku` to auto-generate
(`VEND-004`, `BUD-004`, `ITEM-0001`). From the UI, use the **Add** buttons on the
Vendors / Budgets / Inventory tabs of the Operations Console.

## Provision a whole world in one call

```
POST /procurementops/onboarding/provision        (admin)
{
  "organization": {"name": "Sayan General Store"},
  "vendors":  [ {VendorCreateRequest}, ... ],
  "budgets":  [ {BudgetCreateRequest}, ... ],
  "inventory_items": [ {InventoryItemCreateRequest}, ... ]
}
```

Idempotent: an entry whose explicit id/sku already exists is **skipped**, so
re-running is safe. The response reports `created`, `skipped`, and the current
`status`. Generate a sample payload with `python -m scripts.onboard --sample-world`.

## Readiness

```
GET /procurementops/onboarding/status
```

Returns a checklist (`has_vendors`, `has_approved_vendor`, `has_budget`,
`has_inventory`, `has_policies`), live `counts`, and `next_steps`. The Operations
Console shows it on the **Onboarding** tab.

## Issue role-scoped keys (including the agent's)

Auth is environment-based. `make onboard` issues a fresh, consistent key set and
prints the `.env` block to paste:

```bash
make onboard                              # superkey + per-role keys + agent key
make onboard ARGS="--agent-role requester"   # tighter SoD for the agent
make onboard ARGS="--sample-world"        # sample provision payload
```

It emits:

- `CHHAYA_API_KEY` — the all-roles superkey (console / admin / E2E).
- `CHHAYA_API_KEYS` — one key per ProcurementOps role (requester, budget_owner,
  procurement_officer, risk_approver, finance, admin) for segregation of duties.
- `CHHAYA_MCP_API_KEY` — a **distinct, role-scoped key for the agent** (default
  `procurement_officer`; use `--agent-role requester` so the agent initiates and
  remediates but humans grant approvals). This resolves the Phase 33/34 residual:
  the agent now operates under its own auditable identity, so RBAC applies to it.

## End-to-end

```bash
make onboard > keys.txt                  # 1. issue keys → paste the .env block, restart servers
python -m scripts.onboard --sample-world > world.json
curl -s -X POST :8010/procurementops/onboarding/provision \
  -H "X-API-Key: <superkey>" -d @world.json   # 2. provision the world
curl -s :8010/procurementops/onboarding/status # 3. confirm readiness
make procurement-agent TASK="…"           # 4. the agent operates it (under CHHAYA_MCP_API_KEY)
```

Verified: provisioning persists across a repository reload (local JSON), the
readiness checklist flips to ready, and standalone creates auto-id correctly.
