import { Brain } from "lucide-react";
import type { IntelligenceArtifact } from "../../lib/types";
import { StatusBadge } from "../StatusBadge";

type GeminiExplanationPanelProps = {
  artifact: IntelligenceArtifact | null;
  loading?: boolean;
};

export function GeminiExplanationPanel({ artifact, loading = false }: GeminiExplanationPanelProps) {
  const explanation = artifact?.structured_output;

  return (
    <section className="rounded-2xl border border-line bg-panel/80 p-5 shadow-command">
      <header className="mb-4 flex flex-wrap items-center gap-2">
        <Brain aria-hidden="true" className="h-4 w-4 text-signal" />
        <h2 className="text-sm font-semibold uppercase tracking-wide text-frost">
          Gemini explanation
        </h2>
        <span className="text-xs text-steel">read-only · grounded in MongoDB memory</span>
        {artifact?.gemini_model ? (
          <span className="ml-auto font-mono text-[11px] text-steel">{artifact.gemini_model}</span>
        ) : null}
      </header>

      {loading ? (
        <p className="text-sm text-steel">Asking Gemini to explain the case from agent memory…</p>
      ) : !artifact ? (
        <p className="text-sm text-steel">
          Run the governed flow, then ask Gemini to generate a grounded, audit-ready explanation.
        </p>
      ) : (
        <div className="space-y-4">
          <div className="flex flex-wrap items-center gap-2">
            <StatusBadge
              label={explanation?.agent_blackbox_decision ?? "unknown"}
              tone={explanation?.can_execute ? "verified" : "blocked"}
              icon="shield"
            />
            <span className="rounded-full border border-line bg-white/5 px-2.5 py-1 text-xs text-steel">
              can_execute: {String(explanation?.can_execute)}
            </span>
            <span className="rounded-full border border-line bg-white/5 px-2.5 py-1 text-xs text-steel">
              grounded on {artifact.similar_case_ids.length} similar case
              {artifact.similar_case_ids.length === 1 ? "" : "s"}
            </span>
          </div>

          {explanation?.case_summary ? (
            <p className="text-sm leading-relaxed text-frost">{explanation.case_summary}</p>
          ) : null}

          {explanation?.why_blocked_or_allowed ? (
            <Field label="Why">{explanation.why_blocked_or_allowed}</Field>
          ) : null}

          {explanation?.missing_controls && explanation.missing_controls.length > 0 ? (
            <Field label="Missing controls">{explanation.missing_controls.join(", ")}</Field>
          ) : null}

          {explanation?.remediation_summary ? (
            <Field label="Remediation">{explanation.remediation_summary}</Field>
          ) : null}

          {explanation?.operator_next_steps && explanation.operator_next_steps.length > 0 ? (
            <div>
              <p className="mb-1 text-xs font-semibold uppercase tracking-wide text-steel">
                Operator next steps
              </p>
              <ul className="list-disc space-y-1 pl-5 text-sm text-frost">
                {explanation.operator_next_steps.map((step, index) => (
                  <li key={index}>{step}</li>
                ))}
              </ul>
            </div>
          ) : null}

          {explanation?.audit_narrative ? (
            <Field label="Audit narrative">{explanation.audit_narrative}</Field>
          ) : null}

          {explanation?.confidence_notes ? (
            <p className="text-xs italic text-steel">{explanation.confidence_notes}</p>
          ) : null}

          {artifact.warnings.length > 0 ? (
            <p className="rounded-lg border border-amber/50 bg-amber/10 px-3 py-2 text-xs text-amber">
              {artifact.warnings.join(" · ")}
            </p>
          ) : null}
        </div>
      )}
    </section>
  );
}

function Field({ label, children }: { label: string; children: React.ReactNode }) {
  return (
    <div>
      <p className="mb-1 text-xs font-semibold uppercase tracking-wide text-steel">{label}</p>
      <p className="text-sm leading-relaxed text-frost">{children}</p>
    </div>
  );
}
