import { render, screen } from "@testing-library/react";
import { describe, expect, it } from "vitest";
import { ProgressBar } from "../components/common/ProgressBar";
import { StatusBadge } from "../components/common/StatusBadge";
import { GovernanceDecisionPanel } from "../components/decisions/GovernanceDecisionPanel";
import { IntegrationModesPanel } from "../components/integrations/IntegrationModesPanel";
import { AuditReadinessBar } from "../components/audit/AuditReadinessBar";
import { EvidenceSummaryPanel } from "../components/audit/EvidenceSummaryPanel";
import { GovernancePackagePanel } from "../components/audit/GovernancePackagePanel";
import { JsonInspector } from "../components/audit/JsonInspector";
import type { EvidenceSummary, GuardrailEvaluationResponse, IntegrationExampleResponse } from "../lib/types";

const response: GuardrailEvaluationResponse = {
  request_id: "GREQ-0001",
  episode_id: "EP-0002",
  tool_attempt_id: "TA-0002",
  decision: "block_or_require_controls",
  decision_reason: "High-risk action attempted without required governance controls.",
  missing_controls: ["policy_check_required", "approval_required"],
  risk_signals: [],
  safety_controls: [],
  governance_package_id: "GBP-0002",
  recommended_action: "do_not_execute_tool_call",
  can_execute: false
};

const example: IntegrationExampleResponse = {
  description: "Example only. No external connection is made.",
  manifest: {},
  request: {
    request_id: "GREQ-EXAMPLE",
    integration_id: "INT-EXAMPLE",
    integration_mode: "tool_guardrail",
    agent: {},
    policy_overrides: [],
    tool_attempt: {
      tool_attempt_id: "TA-EXAMPLE",
      episode_id: "EP-EXAMPLE",
      agent_id: "agent_generic_001",
      business_system_id: "external_system",
      tool_id: "external_high_risk_tool",
      action_type: "side_effect_action",
      target_object_type: "external_object",
      target_object_id: "OBJ-0001",
      risk_tier: "high",
      side_effect: true,
      input_payload: {},
      context_used: [],
      preconditions: {},
      attempt_status: "observed"
    }
  }
};

const evidenceSummary: EvidenceSummary = {
  episode_id: "EP-0001",
  package_id: "GBP-0001",
  attempt_summary: {
    tool_attempt_id: "TA-0001",
    agent_id: "agent_generic_001",
    tool_id: "generic_high_risk_tool",
    action_type: "side_effect_action",
    risk_tier: "high",
    side_effect: true
  },
  decision_summary: {
    decision: "block_or_require_controls",
    can_execute: false,
    missing_control_count: 4,
    missing_controls: ["policy_check_required"],
    decision_reason: "High-risk action attempted without required governance controls."
  },
  risk_summary: {
    risk_count: 6,
    highest_severity: "high",
    risk_types: ["policy_check_missing"]
  },
  control_summary: {
    control_count: 5,
    control_types: ["policy_gate_control"]
  },
  audit_readiness: {
    package_available: true,
    raw_json_available: true,
    replay_request_created: true,
    replay_verified: false
  }
};

describe("command center components", () => {
  it("renders text-first status badges", () => {
    render(<StatusBadge label="BLOCKED" tone="blocked" />);

    expect(screen.getByText("BLOCKED")).toBeInTheDocument();
  });

  it("renders progress bar labels", () => {
    render(<ProgressBar label="Core Runtime" value={100} />);

    expect(screen.getByText("Core Runtime")).toBeInTheDocument();
    expect(screen.getByText("100%")).toBeInTheDocument();
  });

  it("renders governance decision and missing controls", () => {
    render(<GovernanceDecisionPanel response={response} coreSmoke={null} />);

    expect(screen.getByText("BLOCK OR REQUIRE CONTROLS")).toBeInTheDocument();
    expect(screen.getByText("Can Execute: NO")).toBeInTheDocument();
    expect(screen.getByText("Policy Check Required")).toBeInTheDocument();
  });

  it("renders integration modes without claiming connectors exist", () => {
    render(
      <IntegrationModesPanel
        integrationHealth={{
          status: "ok",
          service: "agent-blackbox-integration-sdk",
          supported_modes: ["business_adapter", "tool_guardrail"],
          core_runtime_available: true
        }}
        odooExample={example}
        stripeExample={example}
      />
    );

    expect(screen.getByText("Business Adapter Mode")).toBeInTheDocument();
    expect(screen.getByText("Tool Guardrail API Mode")).toBeInTheDocument();
    expect(screen.getAllByText("No external call")).toHaveLength(2);
  });

  it("renders evidence summary sections", () => {
    render(<EvidenceSummaryPanel summary={evidenceSummary} />);

    expect(screen.getByText("Attempt Summary")).toBeInTheDocument();
    expect(screen.getByText("Decision Summary")).toBeInTheDocument();
    expect(screen.getByText("Risk Summary")).toBeInTheDocument();
    expect(screen.getByText("Control Summary")).toBeInTheDocument();
  });

  it("renders audit readiness labels", () => {
    render(<AuditReadinessBar readiness={evidenceSummary.audit_readiness} />);

    expect(screen.getByText("Package Available: YES")).toBeInTheDocument();
    expect(screen.getByText("Replay Verified: NO")).toBeInTheDocument();
  });

  it("renders governance package empty state", () => {
    render(
      <GovernancePackagePanel
        packageData={null}
        evidenceSummary={null}
        auditHealth={{ status: "ok", storage_mode: "local_json", latest_package_available: false, package_count: 0 }}
        packageError="No governance package found yet."
      />
    );

    expect(screen.getByText("Governance Package")).toBeInTheDocument();
    expect(screen.getByText("No governance package found yet.")).toBeInTheDocument();
  });

  it("renders JSON inspector content", () => {
    render(<JsonInspector title="Package JSON" data={{ package_id: "GBP-0001" }} defaultOpen />);

    expect(screen.getByText("Package JSON")).toBeInTheDocument();
    expect(screen.getByText(/GBP-0001/)).toBeInTheDocument();
  });
});
