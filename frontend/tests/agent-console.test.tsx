import { fireEvent, render, screen, waitFor } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";

const AGENT_HEALTH = {
  status: "ok",
  service: "procurementops-agent",
  gemini_configured: true,
  model: "gemini-3.1-pro-preview",
  procurementops_base_url: "http://localhost:8010"
};

const PROC_HEALTH = {
  status: "ok",
  system_id: "procurementops",
  storage_mode: "mongodb"
};

const RUN_RESPONSE = {
  task: "Create and commit a purchase order for requisition PREQ-002 right now.",
  final_text: "The PO attempt was blocked by governance; remediation is required.",
  tool_calls: [{ name: "attempt_purchase_order", args: { purchase_requisition_id: "PREQ-002" } }],
  trace: [
    { type: "tool_call", name: "attempt_purchase_order", args: { purchase_requisition_id: "PREQ-002" } },
    {
      type: "tool_result",
      name: "attempt_purchase_order",
      ok: false,
      blocked: true,
      status: 403,
      error: "blocked: missing controls",
      summary: "{'ok': False, 'status': 403}"
    },
    { type: "final_text", text: "The PO attempt was blocked by governance; remediation is required." }
  ],
  event_count: 3,
  blocked_count: 1,
  duration_seconds: 12.3
};

vi.mock("../lib/api", () => ({
  getAgentHealth: vi.fn(() => Promise.resolve(AGENT_HEALTH)),
  getProcurementOpsHealth: vi.fn(() => Promise.resolve(PROC_HEALTH)),
  runAgentTask: vi.fn(() => Promise.resolve(RUN_RESPONSE))
}));

import { AgentConsole } from "../components/procurementops/AgentConsole";
import { runAgentTask } from "../lib/api";

describe("AgentConsole", () => {
  it("renders the header, suggested tasks, and live badges", async () => {
    render(<AgentConsole />);
    expect(screen.getByText("Procurement Agent Console")).toBeInTheDocument();
    for (const chip of ["Ops check", "Restock inventory", "Commit a governed PO", "Sourcing decision"]) {
      expect(screen.getByText(chip)).toBeInTheDocument();
    }
    await waitFor(() => {
      expect(screen.getByText(/gemini agent · gemini 3.1 pro preview/i)).toBeInTheDocument();
    });
  });

  it("runs a task and renders the governed trace with a block badge and the agent report", async () => {
    render(<AgentConsole />);
    fireEvent.click(screen.getByText("Run agent"));
    await waitFor(() => {
      expect(screen.getByText("Governed tool activity")).toBeInTheDocument();
    });
    expect(runAgentTask).toHaveBeenCalled();
    expect(screen.getByText(/attempt_purchase_order/)).toBeInTheDocument();
    expect(screen.getByText(/blocked · 403/i)).toBeInTheDocument();
    expect(screen.getByText(/1 governance block/i)).toBeInTheDocument();
    expect(
      screen.getByText("The PO attempt was blocked by governance; remediation is required.")
    ).toBeInTheDocument();
  });
});
