import { fireEvent, render, screen, waitFor } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";

const DASHBOARD = {
  pending_approvals: 2,
  open_purchase_orders: 3,
  open_rfqs: 1,
  outstanding_invoices: 1,
  total_paid_spend: 12345,
  blocked_actions: 0,
  out_of_stock_items: ["ITEM-RICE"],
  overdue_invoices: [],
  top_vendors: [{ vendor_id: "VEND-001", vendor_name: "Acme", total_po_value: 50000 }]
};

const ONBOARDING = {
  ready: false,
  checklist: { has_vendors: true, has_approved_vendor: false, has_budget: true, has_inventory: true, has_policies: true },
  counts: { vendors: 1, approved_vendors: 0, budgets: 1, inventory_items: 2, policies: 5 },
  next_steps: ["Approve a vendor so it can be used on a purchase order."]
};

vi.mock("../lib/api", () => ({
  opsList: vi.fn().mockResolvedValue({ count: 0, items: [] }),
  opsAction: vi.fn().mockResolvedValue({}),
  opsGet: vi.fn((path: string) => Promise.resolve(path.includes("onboarding") ? ONBOARDING : DASHBOARD))
}));

import { OperationsConsole } from "../components/procurementops/OperationsConsole";

describe("OperationsConsole", () => {
  it("renders the header and entity tabs including onboarding + procure-to-pay surfaces", () => {
    render(<OperationsConsole />);
    expect(screen.getByText("ProcurementOps Operations Console")).toBeInTheDocument();
    for (const tab of ["Dashboard", "Onboarding", "Vendors", "Purchase Orders", "Inventory", "Goods Receipts", "Invoices", "RFQ / Quotes", "Purchase History"]) {
      expect(screen.getByRole("button", { name: tab })).toBeInTheDocument();
    }
  });

  it("lands on the dashboard and renders KPI tiles", async () => {
    render(<OperationsConsole />);
    await waitFor(() => expect(screen.getByText("Pending approvals")).toBeInTheDocument());
    expect(screen.getByText("Top vendors by PO value")).toBeInTheDocument();
    expect(screen.getByText("Notifications & alerts")).toBeInTheDocument();
  });

  it("shows the onboarding readiness checklist and next steps", async () => {
    render(<OperationsConsole />);
    fireEvent.click(screen.getByRole("button", { name: "Onboarding" }));
    await waitFor(() => expect(screen.getByText("Setup checklist")).toBeInTheDocument());
    expect(screen.getByText("An approved vendor (usable on a PO)")).toBeInTheDocument();
    expect(screen.getByText("Approve a vendor so it can be used on a purchase order.")).toBeInTheDocument();
  });
});
