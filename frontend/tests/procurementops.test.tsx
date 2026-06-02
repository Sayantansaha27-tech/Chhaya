import { render, screen } from "@testing-library/react";
import { describe, expect, it } from "vitest";
import { SimilarCasesPanel } from "../components/procurementops/SimilarCasesPanel";
import { GeminiExplanationPanel } from "../components/procurementops/GeminiExplanationPanel";
import type { IntelligenceArtifact, SimilarCase } from "../lib/types";

const similarCases: SimilarCase[] = [
  {
    memory_id: "MEM-ACTION-HIST-PREQ-101",
    score: 0.94,
    decision: "block_or_require_controls",
    missing_controls: ["vendor_risk_approval", "evidence_document"],
    seed_origin: "historical_demo",
    search_text: "High-risk vendor lacks risk approval and supporting evidence."
  },
  {
    memory_id: "MEM-ACTION-PREQ-001",
    score: 0.88,
    decision: "allow"
  }
];

const artifact: IntelligenceArtifact = {
  artifact_id: "INTEL-1",
  artifact_type: "case_explanation",
  status: "generated",
  object_id: "PREQ-002",
  gemini_model: "gemini-3.1-pro-preview",
  similar_case_ids: ["MEM-ACTION-HIST-PREQ-101", "MEM-ACTION-PREQ-001"],
  similar_cases: similarCases,
  structured_output: {
    case_summary: "The purchase order attempt was blocked for missing controls.",
    agent_blackbox_decision: "block_or_require_controls",
    can_execute: false,
    why_blocked_or_allowed: "Approval, evidence, and vendor risk controls were absent.",
    missing_controls: ["approval_required", "evidence_required"],
    operator_next_steps: ["Obtain manager approval", "Attach vendor risk evidence"]
  },
  warnings: [],
  source_memory_ids: ["MEM-ACTION-PREQ-002"],
  source_collections: ["agent_memory_action_cases"]
};

describe("SimilarCasesPanel", () => {
  it("renders retrieved cases with similarity scores and decisions", () => {
    render(<SimilarCasesPanel cases={similarCases} />);
    expect(screen.getByText("MEM-ACTION-HIST-PREQ-101")).toBeInTheDocument();
    expect(screen.getByText("94% match")).toBeInTheDocument();
    expect(screen.getByText(/Atlas Vector Search/i)).toBeInTheDocument();
    expect(screen.getByText("historical")).toBeInTheDocument();
  });

  it("renders an empty state when no cases are retrieved", () => {
    render(<SimilarCasesPanel cases={[]} />);
    expect(screen.getByText(/No similar cases retrieved yet/i)).toBeInTheDocument();
  });
});

describe("GeminiExplanationPanel", () => {
  it("renders the grounded structured explanation", () => {
    render(<GeminiExplanationPanel artifact={artifact} />);
    expect(screen.getByText(/blocked for missing controls/i)).toBeInTheDocument();
    expect(screen.getByText(/grounded on 2 similar cases/i)).toBeInTheDocument();
    expect(screen.getByText("Obtain manager approval")).toBeInTheDocument();
  });

  it("renders an empty state without an artifact", () => {
    render(<GeminiExplanationPanel artifact={null} />);
    expect(screen.getByText(/Run the governed flow/i)).toBeInTheDocument();
  });
});
