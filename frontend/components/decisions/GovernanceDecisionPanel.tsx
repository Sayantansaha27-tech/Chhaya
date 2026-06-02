import { Ban, CheckCircle2, ClipboardCheck } from "lucide-react";
import type { CoreSmokeRunResponse, EvidenceSummary, GuardrailEvaluationResponse } from "../../lib/types";
import { formatDecisionLabel, formatSnakeCaseLabel } from "../../lib/formatters";
import { ProgressBar } from "../common/ProgressBar";
import { SectionCard } from "../common/SectionCard";
import { StatusBadge } from "../common/StatusBadge";

type GovernanceDecisionPanelProps = {
  response: GuardrailEvaluationResponse | null;
  coreSmoke: CoreSmokeRunResponse | null;
  evidenceSummary?: EvidenceSummary | null;
};

export function GovernanceDecisionPanel({ response, coreSmoke, evidenceSummary }: GovernanceDecisionPanelProps) {
  const decision =
    evidenceSummary?.decision_summary?.decision ?? response?.decision ?? coreSmoke?.governance_decision ?? "not_run";
  const missingControls =
    evidenceSummary?.decision_summary?.missing_controls ?? response?.missing_controls ?? coreSmoke?.missing_controls ?? [];
  const canExecute = evidenceSummary?.decision_summary?.can_execute ?? response?.can_execute ?? false;
  const recommendedAction =
    response?.recommended_action ?? (decision === "not_run" ? "run_governance_evaluation" : canExecute ? "execute" : "do_not_execute_tool_call");
  const requiredControls = Math.max(missingControls.length, 4);
  const satisfiedControls = requiredControls - missingControls.length;
  const readiness = requiredControls === 0 ? 100 : Math.round((satisfiedControls / requiredControls) * 100);

  return (
    <SectionCard id="decisions" title="Governance Decision">
      <div className="grid gap-4 lg:grid-cols-[1.2fr_0.8fr]">
        <div className="rounded-lg border border-line bg-ink/55 p-5">
          <div className="mb-4 flex flex-wrap items-center gap-2">
            <StatusBadge
              label={formatDecisionLabel(decision)}
              tone={decision === "allow" ? "available" : decision === "not_run" ? "neutral" : "blocked"}
            />
            <StatusBadge
              label={`Can Execute: ${canExecute ? "YES" : "NO"}`}
              tone={canExecute ? "available" : "blocked"}
            />
          </div>
          <p className="text-sm leading-6 text-steel">
            {evidenceSummary?.decision_summary?.decision_reason ??
              response?.decision_reason ??
              "Run a governance evaluation to produce a decision from registered policies and controls."}
          </p>
          <div className="mt-5 grid gap-3 sm:grid-cols-2">
            <DecisionFact
              icon={canExecute ? CheckCircle2 : Ban}
              label="Recommended Action"
              value={formatDecisionLabel(recommendedAction)}
            />
            <DecisionFact
              icon={ClipboardCheck}
              label="Required Controls"
              value={`${satisfiedControls} / ${requiredControls} satisfied`}
            />
          </div>
        </div>

        <div className="rounded-lg border border-line bg-ink/55 p-5">
          <ProgressBar label="Control Readiness" value={readiness} helper={`${readiness}%`} />
          <div className="mt-5">
            <p className="mb-3 text-sm font-semibold text-frost">Missing Controls</p>
            {missingControls.length ? (
              <div className="space-y-2">
                {missingControls.map((control) => (
                  <div key={control} className="rounded-md border border-amber/40 bg-amber/8 px-3 py-2 text-sm text-frost">
                    {formatSnakeCaseLabel(control)}
                  </div>
                ))}
              </div>
            ) : (
              <p className="rounded-md border border-line bg-white/5 px-3 py-2 text-sm text-steel">
                No missing controls recorded yet.
              </p>
            )}
          </div>
        </div>
      </div>
    </SectionCard>
  );
}

function DecisionFact({
  icon: Icon,
  label,
  value
}: {
  icon: typeof Ban;
  label: string;
  value: string;
}) {
  return (
    <div className="rounded-md border border-line bg-white/5 p-3">
      <Icon className="mb-3 h-4 w-4 text-signal" aria-hidden="true" />
      <p className="text-xs uppercase text-steel">{label}</p>
      <p className="mt-1 break-words font-mono text-xs font-semibold uppercase text-frost">{value}</p>
    </div>
  );
}
