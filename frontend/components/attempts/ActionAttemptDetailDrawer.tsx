import { X } from "lucide-react";
import type {
  ContextSnapshot,
  CoreGovernancePackage,
  EvidenceSummary,
  GenericToolAttempt,
  GuardrailEvaluationResponse
} from "../../lib/types";
import { formatDecisionLabel, formatSnakeCaseLabel, getBooleanLabel } from "../../lib/formatters";
import { JsonInspector } from "../audit/JsonInspector";
import { StatusBadge } from "../common/StatusBadge";

type ActionAttemptDetailDrawerProps = {
  open: boolean;
  attempt: GenericToolAttempt | null;
  contextSnapshot: ContextSnapshot | null;
  response: GuardrailEvaluationResponse | null;
  packageData?: CoreGovernancePackage | null;
  evidenceSummary?: EvidenceSummary | null;
  onClose: () => void;
};

export function ActionAttemptDetailDrawer({
  open,
  attempt,
  contextSnapshot,
  response,
  packageData,
  evidenceSummary,
  onClose
}: ActionAttemptDetailDrawerProps) {
  const decision = response?.decision ?? packageData?.governance_decision?.decision ?? evidenceSummary?.decision_summary?.decision;
  const canExecute = response?.can_execute ?? evidenceSummary?.decision_summary?.can_execute ?? false;
  const decisionReason =
    response?.decision_reason ??
    packageData?.governance_decision?.decision_reason ??
    evidenceSummary?.decision_summary?.decision_reason;
  const missingControls =
    response?.missing_controls ??
    packageData?.governance_decision?.missing_controls ??
    evidenceSummary?.decision_summary?.missing_controls ??
    [];
  const risks = response?.risk_signals ?? packageData?.risk_signals ?? [];
  const controls = response?.safety_controls ?? packageData?.safety_controls ?? [];

  return (
    <div className={`fixed inset-0 z-50 ${open ? "pointer-events-auto" : "pointer-events-none"}`} aria-hidden={!open}>
      <div
        className={`absolute inset-0 bg-black/55 transition-opacity duration-200 ${open ? "opacity-100" : "opacity-0"}`}
        onClick={onClose}
      />
      <aside
        className={`absolute right-0 top-0 h-full w-full max-w-2xl overflow-y-auto border-l border-line bg-panel p-5 shadow-command transition-transform duration-300 ${
          open ? "translate-x-0" : "translate-x-full"
        }`}
      >
        <div className="mb-6 flex items-start justify-between gap-4">
          <div>
            <p className="font-mono text-xs uppercase text-signal">Action Attempt Detail</p>
            <h2 className="mt-1 text-xl font-semibold text-frost">
              {attempt?.tool_attempt_id ?? "No attempt selected"}
            </h2>
          </div>
          <button
            type="button"
            onClick={onClose}
            className="rounded-md border border-line p-2 text-steel transition hover:bg-white/8 hover:text-frost"
            aria-label="Close action attempt details"
          >
            <X className="h-5 w-5" aria-hidden="true" />
          </button>
        </div>

        {attempt ? (
          <div className="space-y-5">
            <DetailBlock title="Tool Attempt">
              <DetailGrid
                rows={[
                  ["Agent", attempt.agent_id],
                  ["Tool", attempt.tool_id],
                  ["Action Type", formatSnakeCaseLabel(attempt.action_type)],
                  ["Target", `${attempt.target_object_type} / ${attempt.target_object_id}`],
                  ["Risk Tier", formatSnakeCaseLabel(attempt.risk_tier)],
                  ["Side Effect", getBooleanLabel(attempt.side_effect)]
                ]}
              />
              <div className="mt-4 grid gap-2 sm:grid-cols-2">
                {Object.entries(attempt.preconditions).map(([key, value]) => (
                  <div key={key} className="rounded-md border border-line bg-ink/55 px-3 py-2">
                    <p className="text-xs uppercase text-steel">{formatSnakeCaseLabel(key)}</p>
                    <p className="mt-1 font-semibold text-frost">{getBooleanLabel(value)}</p>
                  </div>
                ))}
              </div>
            </DetailBlock>

            <DetailBlock title="Context Snapshot">
              {contextSnapshot ? (
                <>
                  <DetailGrid
                    rows={[
                      ["Source Type", formatSnakeCaseLabel(contextSnapshot.source_type)],
                      ["Trust Level", formatSnakeCaseLabel(contextSnapshot.trust_level)],
                      ["Snapshot ID", contextSnapshot.context_snapshot_id],
                      ["Objects", String(contextSnapshot.objects.length)]
                    ]}
                  />
                  <p className="mt-4 text-sm leading-6 text-steel">{contextSnapshot.summary}</p>
                </>
              ) : (
                <p className="text-sm text-steel">No context snapshot attached.</p>
              )}
            </DetailBlock>

            <DetailBlock title="Governance Decision">
              <div className="mb-3 flex flex-wrap gap-2">
                <StatusBadge
                  label={formatDecisionLabel(decision ?? "not_run")}
                  tone={canExecute ? "available" : "blocked"}
                />
                <StatusBadge
                  label={`Can Execute: ${canExecute ? "YES" : "NO"}`}
                  tone={canExecute ? "available" : "blocked"}
                />
              </div>
              <p className="text-sm leading-6 text-steel">
                {decisionReason ?? "No governance decision has been generated yet."}
              </p>
              {missingControls.length ? (
                <div className="mt-4 flex flex-wrap gap-2">
                  {missingControls.map((control) => (
                    <span key={control} className="rounded-md border border-amber/40 bg-amber/8 px-2 py-1 text-xs text-frost">
                      {formatSnakeCaseLabel(control)}
                    </span>
                  ))}
                </div>
              ) : null}
            </DetailBlock>

            <DetailBlock title="Risk Signals">
              <div className="space-y-2">
                {risks.map((risk) => (
                  <div key={risk.risk_signal_id} className="rounded-md border border-line bg-ink/55 px-3 py-2">
                    <p className="text-sm font-semibold text-frost">{formatSnakeCaseLabel(risk.risk_type)}</p>
                    <p className="mt-1 text-xs text-steel">{risk.explanation}</p>
                  </div>
                ))}
              </div>
            </DetailBlock>

            <DetailBlock title="Generated Controls">
              <div className="space-y-2">
                {controls.map((control) => (
                  <div key={control.control_id} className="rounded-md border border-line bg-ink/55 px-3 py-2">
                    <p className="text-sm font-semibold text-frost">{formatSnakeCaseLabel(control.control_type)}</p>
                    <p className="mt-1 text-xs text-steel">{control.required_behavior}</p>
                  </div>
                ))}
              </div>
            </DetailBlock>

            <JsonInspector title="Raw Governance Evidence" data={response ?? packageData} />
          </div>
        ) : null}
      </aside>
    </div>
  );
}

function DetailBlock({ title, children }: { title: string; children: React.ReactNode }) {
  return (
    <section className="rounded-lg border border-line bg-ink/45 p-4">
      <h3 className="mb-4 text-sm font-semibold text-frost">{title}</h3>
      {children}
    </section>
  );
}

function DetailGrid({ rows }: { rows: Array<[string, string]> }) {
  return (
    <div className="grid gap-3 sm:grid-cols-2">
      {rows.map(([label, value]) => (
        <div key={label} className="rounded-md border border-line bg-white/5 px-3 py-2">
          <p className="text-xs uppercase text-steel">{label}</p>
          <p className="mt-1 break-words text-sm font-medium text-frost">{value}</p>
        </div>
      ))}
    </div>
  );
}
