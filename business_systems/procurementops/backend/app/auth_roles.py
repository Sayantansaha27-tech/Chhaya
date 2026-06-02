"""Role-based authorization for ProcurementOps (segregation of duties).

Defines the ProcurementOps roles and a ``require_role`` FastAPI dependency that
enforces them on state-changing routes. The mechanism (key -> roles) lives in
``shared.auth``; the role names and per-route policy are business-specific and live here.

Enforcement is active only when the auth gate is enabled (a key is configured). With no
key configured (unit tests, local exploration) the dependency is a no-op, and the
all-roles superkey (``CHHAYA_API_KEY``) satisfies every requirement, so the operator
console and the E2E harness keep working without per-role keys.
"""

from __future__ import annotations

from fastapi import HTTPException, Request

from shared.auth import auth_enabled, caller_roles, has_role

# ProcurementOps roles
REQUESTER = "requester"               # initiates: PR / requisition / PO create-attempt / evidence
BUDGET_OWNER = "budget_owner"         # reserves budget, grants budget approvals
PROCUREMENT_OFFICER = "procurement_officer"  # grants procurement approvals, submits/approves POs
RISK_APPROVER = "risk_approver"       # reviews/approves/blocks vendors (vendor risk)
ADMIN = "admin"                       # admin state ops, Agent BlackBox registration

ALL_ROLES = (REQUESTER, BUDGET_OWNER, PROCUREMENT_OFFICER, RISK_APPROVER, ADMIN)


def require_role(*roles: str):
    """Return a dependency that requires the caller to hold at least one of ``roles``."""

    def dependency(request: Request) -> None:
        if not auth_enabled():
            return  # gate disabled (no key configured) -> open, e.g. unit tests
        caller = caller_roles(request.headers)
        if not has_role(caller, roles):
            raise HTTPException(
                status_code=403,
                detail={
                    "error": "forbidden_role",
                    "message": "Caller's role is not permitted for this action (segregation of duties).",
                    "required_any_of": list(roles),
                },
            )

    return dependency
