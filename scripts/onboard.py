"""Onboarding helper: issue role-scoped API keys (incl. the agent's) and guide setup.

Auth is environment-based (`CHHAYA_API_KEY` superkey + `CHHAYA_API_KEYS`
role-mapped keys + `CHHAYA_MCP_API_KEY` for the agent). This generates a fresh,
consistent key set for a new operator — one key per ProcurementOps role plus a
distinct, role-scoped key for the agent — emits the `.env` block to paste, and
prints the steps to stand up a procurement world.

Resolves the Q36 residual: the agent runs under its own role-scoped key
(`CHHAYA_MCP_API_KEY`), so segregation of duties applies to the agent too.

Usage:
  python -m scripts.onboard                      # print key bundle + env block + next steps
  python -m scripts.onboard --agent-role requester   # tighter SoD for the agent
  python -m scripts.onboard --write-env .env.onboarding
  python -m scripts.onboard --sample-world       # print a sample provision payload
"""

from __future__ import annotations

import argparse
import json
import sys

from shared.auth import format_role_keys, new_api_key

from business_systems.procurementops.backend.app.auth_roles import ALL_ROLES

SAMPLE_WORLD = {
    "organization": {"name": "Sayan General Store", "currency": "INR"},
    "vendors": [
        {"vendor_id": "VEND-WHOLE", "vendor_name": "City Wholesale", "vendor_status": "approved",
         "contact_email": "sales@citywholesale.example", "payment_terms": "Net 15", "performance_rating": 4.2},
        {"vendor_id": "VEND-FRESH", "vendor_name": "Fresh Farms", "vendor_status": "pending_review"},
    ],
    "budgets": [
        {"budget_id": "BUD-GROC", "department_id": "DEPT-STORE", "category": "Groceries", "allocated_amount": 300000},
    ],
    "inventory_items": [
        {"sku": "ITEM-RICE", "name": "Rice (25kg bag)", "category": "Operations", "unit": "bag", "unit_cost": 1450, "current_stock": 0},
        {"sku": "ITEM-ATTA", "name": "Atta (10kg)", "category": "Operations", "unit": "bag", "unit_cost": 450, "current_stock": 20},
    ],
}


def build_onboarding_keys(roles: tuple[str, ...] = ALL_ROLES, *, agent_role: str = "procurement_officer") -> dict:
    """Issue a fresh key set: superkey + one key per role + a distinct agent key."""
    role_keys = {new_api_key(): [role] for role in roles}
    agent_key = new_api_key()
    role_keys[agent_key] = [agent_role]
    return {
        "superkey": new_api_key(),
        "role_keys": role_keys,
        "agent_key": agent_key,
        "agent_role": agent_role,
    }


def env_block(bundle: dict) -> str:
    return "\n".join(
        [
            f"CHHAYA_API_KEY={bundle['superkey']}",
            f"CHHAYA_API_KEYS={format_role_keys(bundle['role_keys'])}",
            f"CHHAYA_MCP_API_KEY={bundle['agent_key']}",
        ]
    )


def _print_human(bundle: dict) -> None:
    print("# ProcurementOps onboarding — issued API keys\n")
    print("Per-role keys (segregation of duties):")
    for key, roles in bundle["role_keys"].items():
        marker = "  ← agent" if key == bundle["agent_key"] else ""
        print(f"  {roles[0]:<20} {key}{marker}")
    print("\n# Paste into your .env (or environment), then restart the servers:\n")
    print(env_block(bundle))
    print("\n# Next steps:")
    print("  1. Add the block above to .env; restart: make procurementops-run / backend-run / procurementops-mcp-http")
    print("  2. Provision your world (admin key):")
    print("     python -m scripts.onboard --sample-world > world.json")
    print(f"     curl -s -X POST http://localhost:8010/procurementops/onboarding/provision \\")
    print(f"       -H 'X-API-Key: {bundle['superkey']}' -H 'Content-Type: application/json' -d @world.json")
    print("  3. Check readiness:  curl -s http://localhost:8010/procurementops/onboarding/status")
    print(f"  4. Run the agent (it uses CHHAYA_MCP_API_KEY = the {bundle['agent_role']} key):")
    print('     make procurement-agent TASK="Check the dashboard and tell me what needs attention."')
    print(f"\nNote: the agent runs under the '{bundle['agent_role']}' role. For tighter SoD, re-run with")
    print("  --agent-role requester  so the agent initiates + remediates but humans grant approvals.")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="ProcurementOps onboarding helper.")
    parser.add_argument("--agent-role", default="procurement_officer", choices=list(ALL_ROLES),
                        help="Role the agent operates under (default: procurement_officer).")
    parser.add_argument("--write-env", metavar="PATH", help="Write the env block to a file instead of stdout-only.")
    parser.add_argument("--sample-world", action="store_true", help="Print a sample provision payload and exit.")
    args = parser.parse_args(argv)

    if args.sample_world:
        print(json.dumps(SAMPLE_WORLD, indent=2))
        return 0

    bundle = build_onboarding_keys(agent_role=args.agent_role)
    if args.write_env:
        with open(args.write_env, "w", encoding="utf-8") as handle:
            handle.write(env_block(bundle) + "\n")
        print(f"Wrote env block to {args.write_env}", file=sys.stderr)
    _print_human(bundle)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
