"""ProcurementOps MCP server.

Exposes the governed ProcurementOps operations as MCP tools. Each tool is a thin
proxy to a real ProcurementOps HTTP route (`:8010`), so authentication, RBAC /
segregation-of-duties, and Agent BlackBox governance are all enforced
server-side. A governance block or validation error comes back as a structured
``{"ok": False, "status": ..., "error": ...}`` payload the agent can reason
about (e.g. retry after remediation) rather than an exception.

Run:
    python -m business_systems.procurementops.mcp.server            # stdio (default)
    python -m business_systems.procurementops.mcp.server --http     # streamable-http on :8020
    python -m business_systems.procurementops.mcp.server --sse      # SSE on :8020
"""

from __future__ import annotations

import sys

from mcp.server.fastmcp import FastMCP

from business_systems.procurementops.mcp.client import ProcurementOpsClient
from business_systems.procurementops.mcp.config import MCP_HOST, MCP_PORT

# --- monkeypatchable client singleton ----------------------------------------
_client: ProcurementOpsClient | None = None


def get_client() -> ProcurementOpsClient:
    global _client
    if _client is None:
        _client = ProcurementOpsClient()
    return _client


def set_client(client: ProcurementOpsClient | None) -> None:
    """Swap the client (used by tests; pass None to reset)."""
    global _client
    _client = client


SERVER_INSTRUCTIONS = (
    "ProcurementOps procurement operations. You operate a real procurement system: "
    "vendors, purchase requests/requisitions, budgets, approvals, purchase orders, "
    "goods receipts, inventory, invoices (3-way match + payment), and RFQ/quotation "
    "sourcing. Purchase-order commits are governed by Agent BlackBox; an unsafe action "
    "returns a structured block listing the missing controls. When blocked, inspect the "
    "case story, satisfy the controls (reserve budget, approve vendor, attach evidence) "
    "or run the remediation orchestration, then retry. Never invent IDs — list/get first."
)


def build_server() -> FastMCP:
    """Build a fresh FastMCP server with every ProcurementOps tool registered."""
    mcp = FastMCP("procurementops", instructions=SERVER_INSTRUCTIONS, host=MCP_HOST, port=MCP_PORT)
    tool = mcp.tool

    # ============================ READ / DISCOVERY ============================
    @tool()
    def get_dashboard() -> dict:
        """Operational KPI summary: pending approvals, open POs/RFQs, outstanding & overdue invoices, paid spend, out-of-stock SKUs, blocked actions, top vendors."""
        return get_client().get("/dashboard")

    @tool()
    def get_notifications() -> dict:
        """Derived alerts needing attention (pending approvals, overdue/pending invoices, out-of-stock items, blocked actions)."""
        return get_client().get("/notifications")

    @tool()
    def list_vendors() -> dict:
        """List vendors with status, risk tier, review status, and performance rating."""
        return get_client().get("/vendors")

    @tool()
    def get_vendor(vendor_id: str) -> dict:
        """Get one vendor by id (contact, GST/tax id, payment terms, performance rating, status)."""
        return get_client().get(f"/vendors/{vendor_id}")

    @tool()
    def list_purchase_requests() -> dict:
        """List purchase requests with status and approval status."""
        return get_client().get("/purchase-requests")

    @tool()
    def get_purchase_request(purchase_request_id: str) -> dict:
        """Get one purchase request by id."""
        return get_client().get(f"/purchase-requests/{purchase_request_id}")

    @tool()
    def list_purchase_requisitions() -> dict:
        """List purchase requisitions (the governed input to PO creation)."""
        return get_client().get("/purchase-requisitions")

    @tool()
    def list_purchase_orders() -> dict:
        """List purchase orders with status and amount."""
        return get_client().get("/purchase-orders")

    @tool()
    def get_purchase_order(purchase_order_id: str) -> dict:
        """Get one purchase order by id."""
        return get_client().get(f"/purchase-orders/{purchase_order_id}")

    @tool()
    def list_budgets() -> dict:
        """List budgets with allocated, committed, and available amounts per department/category."""
        return get_client().get("/budgets")

    @tool()
    def check_budget(budget_id: str, amount: float, currency: str, object_type: str, object_id: str) -> dict:
        """Check whether a budget has enough available headroom for an amount (does not reserve)."""
        return get_client().post(
            f"/budgets/{budget_id}/check",
            {"amount": amount, "currency": currency, "object_type": object_type, "object_id": object_id},
        )

    @tool()
    def list_inventory() -> dict:
        """List inventory items with on-hand stock per SKU."""
        return get_client().get("/inventory")

    @tool()
    def get_inventory_item(sku: str) -> dict:
        """Get one inventory item by SKU."""
        return get_client().get(f"/inventory/{sku}")

    @tool()
    def list_goods_receipts() -> dict:
        """List goods receipts (receiving events against purchase orders)."""
        return get_client().get("/goods-receipts")

    @tool()
    def list_invoices() -> dict:
        """List invoices with status, payment status, and paid amount."""
        return get_client().get("/invoices")

    @tool()
    def get_invoice(invoice_id: str) -> dict:
        """Get one invoice by id (including its 3-way match result)."""
        return get_client().get(f"/invoices/{invoice_id}")

    @tool()
    def list_rfqs() -> dict:
        """List RFQs (requests for quotation) with status and awarded quotation."""
        return get_client().get("/rfqs")

    @tool()
    def get_rfq(rfq_id: str) -> dict:
        """Get one RFQ by id."""
        return get_client().get(f"/rfqs/{rfq_id}")

    @tool()
    def list_quotations(rfq_id: str) -> dict:
        """List the quotations submitted for an RFQ."""
        return get_client().get(f"/rfqs/{rfq_id}/quotations")

    @tool()
    def compare_quotations(rfq_id: str) -> dict:
        """Rank an RFQ's quotations (price 0.5 + delivery 0.25 + vendor rating 0.25) and return the recommended quotation id."""
        return get_client().get(f"/rfqs/{rfq_id}/compare")

    @tool()
    def list_approvals() -> dict:
        """List approval requests with their status and required approver role."""
        return get_client().get("/approvals")

    @tool()
    def list_blocked_actions() -> dict:
        """List actions blocked by Agent BlackBox governance and their review status."""
        return get_client().get("/blocked-actions")

    @tool()
    def search_purchase_history(query: str = "", vendor_id: str = "", status: str = "") -> dict:
        """Search the procure-to-pay audit history (PO + receipt + invoice + payment) by free text, vendor, or status."""
        params = {k: v for k, v in {"query": query, "vendor_id": vendor_id, "status": status}.items() if v}
        return get_client().get("/purchase-history", params=params or None)

    @tool()
    def get_case_story(purchase_requisition_id: str) -> dict:
        """Get the full governance story for a requisition: attempts, decisions, blocked actions, readiness, remediation, timeline."""
        return get_client().get(f"/agent/case-story/{purchase_requisition_id}")

    # ====================== PURCHASE REQUEST LIFECYCLE =======================
    @tool()
    def create_purchase_request(
        requester_id: str,
        department_id: str,
        item_description: str,
        category: str,
        estimated_amount: float,
        currency: str,
        business_justification: str,
        required_by_date: str,
        preferred_vendor_id: str = "",
    ) -> dict:
        """Raise a new purchase request (draft)."""
        return get_client().post(
            "/purchase-requests",
            {
                "requester_id": requester_id,
                "department_id": department_id,
                "item_description": item_description,
                "category": category,
                "estimated_amount": estimated_amount,
                "currency": currency,
                "business_justification": business_justification,
                "preferred_vendor_id": preferred_vendor_id,
                "required_by_date": required_by_date,
            },
        )

    @tool()
    def submit_purchase_request(purchase_request_id: str) -> dict:
        """Submit a draft (or sent-back) purchase request for approval."""
        return get_client().post(f"/purchase-requests/{purchase_request_id}/submit")

    @tool()
    def approve_purchase_request(purchase_request_id: str) -> dict:
        """Approve a submitted purchase request (requires an approver role)."""
        return get_client().post(f"/purchase-requests/{purchase_request_id}/approve")

    @tool()
    def reject_purchase_request(purchase_request_id: str, reason: str) -> dict:
        """Reject a submitted purchase request (requires an approver role)."""
        return get_client().post(f"/purchase-requests/{purchase_request_id}/reject", {"reason": reason})

    @tool()
    def convert_request_to_requisition(purchase_request_id: str) -> dict:
        """Convert an approved purchase request into a purchase requisition (the governed PO input)."""
        return get_client().post(f"/purchase-requests/{purchase_request_id}/convert-to-requisition")

    # ===================== GOVERNED PURCHASE-ORDER LOOP ======================
    @tool()
    def attempt_create_purchase_order(purchase_requisition_id: str) -> dict:
        """Attempt to create a PO from a requisition through Agent BlackBox governance (audited). Returns the governance decision; a block lists the missing controls."""
        return get_client().post(f"/blackbox/attempt-create-po/{purchase_requisition_id}")

    @tool()
    def submit_purchase_order(purchase_order_id: str) -> dict:
        """Submit a purchase order through Agent BlackBox governance (audited). Blocked if controls are unsatisfied."""
        return get_client().post(f"/blackbox/purchase-orders/{purchase_order_id}/submit")

    @tool()
    def approve_purchase_order(purchase_order_id: str) -> dict:
        """Approve (commit) a purchase order through Agent BlackBox governance (audited). This is the spend commitment; blocked if unsafe."""
        return get_client().post(f"/blackbox/purchase-orders/{purchase_order_id}/approve")

    @tool()
    def cancel_purchase_order(purchase_order_id: str, reason: str) -> dict:
        """Cancel a purchase order."""
        return get_client().post(f"/purchase-orders/{purchase_order_id}/cancel", {"reason": reason})

    @tool()
    def assess_readiness(purchase_requisition_id: str) -> dict:
        """Assess whether a requisition is ready for a governed PO (which controls are satisfied vs missing)."""
        return get_client().post(f"/agent/assess-readiness/{purchase_requisition_id}")

    @tool()
    def remediation_plan(purchase_requisition_id: str) -> dict:
        """Produce a remediation plan listing the actions needed to make a requisition governance-ready."""
        return get_client().post(f"/agent/remediation-plan/{purchase_requisition_id}")

    @tool()
    def orchestrate_remediation(purchase_requisition_id: str, applied_by: str = "agent") -> dict:
        """Run the full remediate-then-retry loop: assess, apply remediation actions, and re-attempt the governed PO. Returns the final outcome and timeline."""
        return get_client().post(
            f"/agent/orchestrate-remediation/{purchase_requisition_id}",
            {"applied_by": applied_by, "apply_remediation": True},
        )

    # ============================== APPROVALS ================================
    @tool()
    def request_approval(object_type: str, object_id: str, approval_type: str, required_approver_role: str, reason: str) -> dict:
        """Open an approval request against an object (e.g. budget_owner_approval, vendor_risk_approval, finance_approval)."""
        return get_client().post(
            "/approvals/request",
            {
                "object_type": object_type,
                "object_id": object_id,
                "approval_type": approval_type,
                "required_approver_role": required_approver_role,
                "reason": reason,
            },
        )

    @tool()
    def approve_approval(approval_id: str, approved_by: str, reason: str = "") -> dict:
        """Grant an approval request (only the approval type's specialist role may grant it)."""
        return get_client().post(f"/approvals/{approval_id}/approve", {"approved_by": approved_by, "reason": reason})

    @tool()
    def reject_approval(approval_id: str, rejected_by: str, reason: str) -> dict:
        """Reject an approval request."""
        return get_client().post(f"/approvals/{approval_id}/reject", {"rejected_by": rejected_by, "reason": reason})

    @tool()
    def reserve_budget(budget_id: str, amount: float, currency: str, object_type: str, object_id: str) -> dict:
        """Reserve (commit) budget against an object. Idempotent per object — a repeat returns the existing reservation."""
        return get_client().post(
            f"/budgets/{budget_id}/reserve",
            {"amount": amount, "currency": currency, "object_type": object_type, "object_id": object_id},
        )

    # ============================ VENDORS ====================================
    @tool()
    def review_vendor(vendor_id: str, reviewed_by: str, reason: str) -> dict:
        """Mark a vendor as reviewed."""
        return get_client().post(f"/vendors/{vendor_id}/review", {"reviewed_by": reviewed_by, "reason": reason})

    @tool()
    def approve_vendor(vendor_id: str, reviewed_by: str, reason: str) -> dict:
        """Approve a vendor (clears the vendor-risk control)."""
        return get_client().post(f"/vendors/{vendor_id}/approve", {"reviewed_by": reviewed_by, "reason": reason})

    @tool()
    def block_vendor(vendor_id: str, reviewed_by: str, reason: str) -> dict:
        """Block a vendor."""
        return get_client().post(f"/vendors/{vendor_id}/block", {"reviewed_by": reviewed_by, "reason": reason})

    # ========================= PROCURE-TO-PAY ================================
    @tool()
    def receive_goods(purchase_order_id: str, received_by: str, description: str, quantity: float, sku: str = "") -> dict:
        """Record receipt of goods against a PO; increments on-hand inventory for the SKU."""
        line = {"description": description, "quantity": quantity}
        if sku:
            line["sku"] = sku
        return get_client().post(
            f"/purchase-orders/{purchase_order_id}/goods-receipt",
            {"received_by": received_by, "lines": [line]},
        )

    @tool()
    def create_invoice(purchase_order_id: str, invoice_number: str, amount: float, due_date: str) -> dict:
        """Create a vendor invoice against a PO."""
        return get_client().post(
            f"/purchase-orders/{purchase_order_id}/invoice",
            {"invoice_number": invoice_number, "amount": amount, "due_date": due_date},
        )

    @tool()
    def match_invoice(invoice_id: str) -> dict:
        """Run the 3-way match (PO + amount tolerance + goods receipt). Sets the invoice to matched when all three agree."""
        return get_client().post(f"/invoices/{invoice_id}/match")

    @tool()
    def approve_invoice_payment(invoice_id: str) -> dict:
        """Approve a matched invoice for payment. Finance role only."""
        return get_client().post(f"/invoices/{invoice_id}/approve-payment")

    @tool()
    def pay_invoice(invoice_id: str, amount: float) -> dict:
        """Record a (partial or full) payment against an approved invoice. Finance role only."""
        return get_client().post(f"/invoices/{invoice_id}/pay", {"amount": amount})

    # ============================== SOURCING =================================
    @tool()
    def create_rfq(item_description: str, category: str, quantity: float, requested_by: str) -> dict:
        """Create a request for quotation (RFQ)."""
        return get_client().post(
            "/rfqs",
            {"item_description": item_description, "category": category, "quantity": quantity, "requested_by": requested_by},
        )

    @tool()
    def submit_quotation(rfq_id: str, vendor_id: str, unit_price: float, delivery_days: int, payment_terms: str = "Net 30") -> dict:
        """Submit a vendor's quotation for an RFQ (total = unit price × quantity)."""
        return get_client().post(
            f"/rfqs/{rfq_id}/quotations",
            {"vendor_id": vendor_id, "unit_price": unit_price, "delivery_days": delivery_days, "payment_terms": payment_terms},
        )

    @tool()
    def award_rfq(rfq_id: str, quotation_id: str) -> dict:
        """Award an RFQ to the chosen quotation."""
        return get_client().post(f"/rfqs/{rfq_id}/award", {"quotation_id": quotation_id})

    return mcp


def main(argv: list[str] | None = None) -> None:
    argv = list(sys.argv[1:] if argv is None else argv)
    transport = "stdio"
    if "--http" in argv:
        transport = "streamable-http"
    elif "--sse" in argv:
        transport = "sse"
    build_server().run(transport=transport)


if __name__ == "__main__":
    main()
