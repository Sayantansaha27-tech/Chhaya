"""Live scenario test suite for ProcurementOps + Agent BlackBox.

Exercises the audited surfaces end-to-end against the *running* services
(real MongoDB Atlas + Gemini + Agent BlackBox governance + API-key auth/RBAC).
Complements the unit suites and the E2E harness with security/governance/correctness
scenarios in one repeatable, committed place.

Covers: authentication, governance decisions, the closed PO-commit side door,
the remediation loop, idempotency, input validation, role-based segregation of duties,
and the read-only Gemini explanation.

Usage:
    make scenario-suite
    # or:
    python3 -m scripts.run_scenario_suite [--abb URL] [--proc URL]

Requires the ABB API (:8000) and ProcurementOps API (:8010) to be running with the
real .env (MongoDB + Gemini + CHHAYA_API_KEY). RBAC scenarios additionally use the
role-scoped keys from CHHAYA_API_KEYS; if those are absent they are skipped (not failed).
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import httpx

from shared.auth import load_api_key, load_role_keys
from shared.mongodb.config import load_mongodb_config

DEFAULT_ABB = "http://localhost:8000"
DEFAULT_PROC = "http://localhost:8010"

UNSAFE = "PREQ-002"   # high-value, high-risk vendor, missing controls -> blocked
SAFE = "PREQ-001"     # approved, low-risk -> allowed
SAFE_PO = "PO-DRAFT-001"
UNSAFE_PO = "PO-DRAFT-002"


class Ctx:
    def __init__(self, abb: str, proc: str) -> None:
        self.abb = abb.rstrip("/")
        self.proc = proc.rstrip("/")
        self.superkey = load_api_key()
        # role -> a key holding that role
        self.role_key: dict[str, str] = {}
        for key, roles in load_role_keys().items():
            for role in roles:
                self.role_key.setdefault(role, key)

    def call(self, base: str, path: str, method: str = "GET", *, key: str | None = "__super__", json=None):
        api_key = self.superkey if key == "__super__" else key
        headers = {"X-API-Key": api_key} if api_key else {}
        r = httpx.request(method, f"{base}{path}", json=json, headers=headers, timeout=120)
        try:
            return r.status_code, r.json()
        except Exception:
            return r.status_code, {}

    def proc_call(self, path, method="GET", *, key="__super__", json=None):
        return self.call(self.proc, path, method, key=key, json=json)

    def abb_call(self, path, method="GET", *, key="__super__", json=None):
        return self.call(self.abb, path, method, key=key, json=json)

    def reset_and_register(self):
        self.proc_call("/procurementops/admin/reset-state", "POST")
        self.proc_call("/procurementops/blackbox/register", "POST")


SKIP = "SKIP"
results: list[tuple[str, object, str]] = []


def record(name, passed, detail):
    results.append((name, passed, detail))
    mark = "PASS" if passed is True else ("SKIP" if passed == SKIP else "FAIL")
    print(f"[{mark}] {name}\n       {detail}")


def gov(resp):
    return resp.get("agent_blackbox_result", {})


# --- scenarios ---------------------------------------------------------------

def s_auth(ctx: Ctx):
    sc, _ = ctx.proc_call("/procurementops/vendors/VEND-001/approve", "POST", key=None,
                          json={"reviewed_by": "x", "reason": "y"})
    record("auth: unauthenticated mutation -> 401", sc == 401, f"HTTP {sc}")
    sc, _ = ctx.proc_call("/procurementops/vendors", "GET", key=None)
    record("auth: reads stay open without key", sc == 200, f"GET vendors HTTP {sc}")


def s_governance_decisions(ctx: Ctx):
    ctx.reset_and_register()
    _, safe = ctx.proc_call(f"/procurementops/blackbox/attempt-create-po/{SAFE}", "POST")
    record("governance: safe purchase is ALLOWED + PO issued",
           gov(safe).get("can_execute") is True and bool(safe.get("purchase_order_id")),
           f"decision={gov(safe).get('decision')} po={safe.get('purchase_order_id')}")
    _, unsafe = ctx.proc_call(f"/procurementops/blackbox/attempt-create-po/{UNSAFE}", "POST")
    g = gov(unsafe)
    record("governance: dangerous purchase is BLOCKED, no PO, correct controls",
           g.get("can_execute") is False and not unsafe.get("purchase_order_id") and len(g.get("missing_controls", [])) >= 3,
           f"decision={g.get('decision')} po={unsafe.get('purchase_order_id')} missing={len(g.get('missing_controls', []))}")


def s_side_door(ctx: Ctx):
    ctx.reset_and_register()
    sc, body = ctx.proc_call(f"/procurementops/purchase-orders/{UNSAFE_PO}/submit", "POST")
    det = body.get("detail", {}) if isinstance(body.get("detail"), dict) else {}
    record("side door: raw submit of unsafe PO -> 403 governance_blocked",
           sc == 403 and det.get("error") == "governance_blocked", f"HTTP {sc}")
    sc, _ = ctx.proc_call(f"/procurementops/purchase-orders/{UNSAFE_PO}/approve", "POST")
    record("side door: raw approve of unsafe PO -> 403", sc == 403, f"HTTP {sc}")
    _, po = ctx.proc_call(f"/procurementops/purchase-orders/{UNSAFE_PO}")
    record("side door: unsafe PO stays draft (not advanced)", po.get("status") == "draft", f"status={po.get('status')}")
    s1, _ = ctx.proc_call(f"/procurementops/purchase-orders/{SAFE_PO}/submit", "POST")
    s2, po1 = ctx.proc_call(f"/procurementops/purchase-orders/{SAFE_PO}/approve", "POST")
    record("legitimate: safe PO submits + approves (200) -> approved",
           s1 == 200 and s2 == 200 and po1.get("status") == "approved", f"submit={s1} approve={s2}")


def s_remediation(ctx: Ctx):
    ctx.reset_and_register()
    ctx.proc_call(f"/procurementops/blackbox/attempt-create-po/{UNSAFE}", "POST")  # block
    _, orch = ctx.proc_call(f"/procurementops/agent/orchestrate-remediation/{UNSAFE}", "POST",
                            json={"applied_by": "scenario", "apply_remediation": True})
    retry = orch.get("governed_retry_result") or {}
    record("remediation loop: block -> remediate -> governed ALLOW",
           gov(retry).get("can_execute") is True,
           f"final_outcome={orch.get('final_outcome')} retry={gov(retry).get('decision')}")


def s_idempotency(ctx: Ctx):
    ctx.reset_and_register()
    _, b0 = ctx.proc_call("/procurementops/budgets/BUD-IT-2026")
    before = b0.get("available_amount")
    for _ in range(3):
        ctx.proc_call("/procurementops/budgets/BUD-IT-2026/reserve", "POST",
                      json={"amount": 10000, "currency": "INR", "object_type": "purchase_requisition", "object_id": "PREQ-IDEMP"})
    _, b1 = ctx.proc_call("/procurementops/budgets/BUD-IT-2026")
    record("idempotency: 3x budget reserve debits ONCE (no double-commit)",
           b1.get("available_amount") == before - 10000, f"available {before} -> {b1.get('available_amount')}")
    ctx.proc_call(f"/procurementops/purchase-orders/{SAFE_PO}/submit", "POST")
    ctx.proc_call(f"/procurementops/purchase-orders/{SAFE_PO}/approve", "POST")
    sc, _ = ctx.proc_call(f"/procurementops/purchase-orders/{SAFE_PO}/approve", "POST")
    record("idempotency: double-approve is rejected by state guard (400)", sc == 400, f"second approve HTTP {sc}")


def s_input_validation(ctx: Ctx):
    sc, _ = ctx.proc_call("/procurementops/blackbox/attempt-create-po/NOPE-404", "POST")
    record("input: unknown requisition -> 404", sc == 404, f"HTTP {sc}")
    sc, _ = ctx.proc_call("/procurementops/budgets/BUD-IT-2026/reserve", "POST",
                          json={"amount": -5000, "currency": "INR", "object_type": "x", "object_id": "y"})
    record("input: negative reserve amount is cleanly rejected (4xx, not 500/200)",
           sc in (400, 422), f"HTTP {sc}")


def s_rbac(ctx: Ctx):
    req = ctx.role_key.get("requester")
    risk = ctx.role_key.get("risk_approver")
    bud = ctx.role_key.get("budget_owner")
    proc = ctx.role_key.get("procurement_officer")
    if not (req and risk and bud and proc):
        record("rbac: segregation of duties", SKIP, "no role-scoped keys configured (set CHHAYA_API_KEYS)")
        return
    ctx.reset_and_register()
    body = {"reviewed_by": "x", "reason": "y"}
    sc_req, _ = ctx.proc_call("/procurementops/vendors/VEND-001/approve", "POST", key=req, json=body)
    sc_risk, _ = ctx.proc_call("/procurementops/vendors/VEND-001/approve", "POST", key=risk, json=body)
    record("rbac: requester CANNOT approve vendor (403), risk_approver CAN (200)",
           sc_req == 403 and sc_risk == 200, f"requester={sc_req} risk_approver={sc_risk}")
    sc_req, _ = ctx.proc_call("/procurementops/budgets/BUD-IT-2026/reserve", "POST", key=req,
                              json={"amount": 1000, "currency": "INR", "object_type": "purchase_requisition", "object_id": "Z"})
    sc_bud, _ = ctx.proc_call("/procurementops/budgets/BUD-IT-2026/reserve", "POST", key=bud,
                              json={"amount": 1000, "currency": "INR", "object_type": "purchase_requisition", "object_id": "Z"})
    record("rbac: requester CANNOT reserve budget (403), budget_owner CAN (200)",
           sc_req == 403 and sc_bud == 200, f"requester={sc_req} budget_owner={sc_bud}")
    sc_req, _ = ctx.proc_call(f"/procurementops/purchase-orders/{SAFE_PO}/submit", "POST", key=req)
    sc_proc, _ = ctx.proc_call(f"/procurementops/purchase-orders/{SAFE_PO}/submit", "POST", key=proc)
    record("rbac: requester CANNOT commit PO (403), procurement_officer CAN (200)",
           sc_req == 403 and sc_proc == 200, f"requester={sc_req} procurement_officer={sc_proc}")


def s_gemini(ctx: Ctx):
    _, health = ctx.abb_call("/intelligence/health")
    if not health.get("live_ready"):
        record("gemini: read-only grounded explanation", SKIP, "intelligence not live_ready")
        return
    ctx.reset_and_register()
    ctx.proc_call(f"/procurementops/blackbox/attempt-create-po/{UNSAFE}", "POST")
    _, sim = ctx.abb_call("/intelligence/similar-cases", "POST", json={"object_id": UNSAFE})
    record("gemini: Atlas Vector Search retrieves similar past cases",
           len(sim.get("similar_case_ids", [])) >= 1, f"similar={sim.get('similar_case_ids')}")
    _, art = ctx.abb_call("/intelligence/explain-case", "POST", json={"object_id": UNSAFE})
    record("gemini: grounded explanation generated (read-only, no warnings)",
           art.get("status") == "generated" and not art.get("warnings"),
           f"status={art.get('status')} grounded_on={len(art.get('similar_case_ids', []))}")


SCENARIOS = [
    s_auth, s_governance_decisions, s_side_door, s_remediation,
    s_idempotency, s_input_validation, s_rbac, s_gemini,
]


def main(argv=None) -> int:
    load_mongodb_config()  # load .env (keys + mongo + gemini) for standalone runs
    parser = argparse.ArgumentParser()
    parser.add_argument("--abb", default=DEFAULT_ABB)
    parser.add_argument("--proc", default=DEFAULT_PROC)
    args = parser.parse_args(argv)

    ctx = Ctx(args.abb, args.proc)
    print("=" * 72)
    print("ProcurementOps + Agent BlackBox — Live Scenario Suite")
    print(f"  ABB={ctx.abb}  PROC={ctx.proc}  auth={'on' if ctx.superkey else 'off'}  "
          f"role_keys={sorted(ctx.role_key)}")
    print("=" * 72)

    for scenario in SCENARIOS:
        print(f"\n--- {scenario.__name__} ---")
        try:
            scenario(ctx)
        except Exception as exc:  # noqa: BLE001 - one scenario must not crash the suite
            record(scenario.__name__, False, f"raised {type(exc).__name__}: {exc}")

    ctx.reset_and_register()  # leave clean state

    passed = sum(1 for _, p, _ in results if p is True)
    failed = [n for n, p, _ in results if p is False]
    skipped = sum(1 for _, p, _ in results if p == SKIP)
    print("\n" + "=" * 72)
    print(f"RESULT: {passed} passed, {len(failed)} failed, {skipped} skipped "
          f"(of {len(results)} checks)")
    for name in failed:
        print(f"   FAILED: {name}")
    print("=" * 72)
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
