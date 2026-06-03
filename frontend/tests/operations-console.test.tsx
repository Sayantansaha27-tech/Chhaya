import { render, screen } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";

vi.mock("../lib/api", () => ({
  opsList: vi.fn().mockResolvedValue({ count: 0, items: [] }),
  opsAction: vi.fn().mockResolvedValue({})
}));

import { OperationsConsole } from "../components/procurementops/OperationsConsole";

describe("OperationsConsole", () => {
  it("renders the header and entity tabs", () => {
    render(<OperationsConsole />);
    expect(screen.getByText("ProcurementOps Operations Console")).toBeInTheDocument();
    expect(screen.getByRole("button", { name: "Vendors" })).toBeInTheDocument();
    expect(screen.getByRole("button", { name: "Purchase Orders" })).toBeInTheDocument();
    expect(screen.getByRole("button", { name: "Approvals" })).toBeInTheDocument();
  });
});
