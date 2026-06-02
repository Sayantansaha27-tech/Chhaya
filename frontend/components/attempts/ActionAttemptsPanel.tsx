import { Eye, Play, PlugZap } from "lucide-react";
import type {
  CoreSmokeRunResponse,
  EvidenceSummary,
  GenericToolAttempt,
  GuardrailEvaluationResponse,
  IntegrationExampleResponse
} from "../../lib/types";
import { formatDecisionLabel, formatSnakeCaseLabel, getBooleanLabel } from "../../lib/formatters";
import { SectionCard } from "../common/SectionCard";
import { StatusBadge } from "../common/StatusBadge";

type ActionAttemptsPanelProps = {
  attempt: GenericToolAttempt | null;
  response: GuardrailEvaluationResponse | null;
  coreSmoke: CoreSmokeRunResponse | null;
  evidenceSummary?: EvidenceSummary | null;
  stripeExample: IntegrationExampleResponse | null;
  isRunningCore: boolean;
  isEvaluatingExample: boolean;
  onRunCore: () => void;
  onEvaluateExample: () => void;
  onOpenDetail: () => void;
};

export function ActionAttemptsPanel({
  attempt,
  response,
  coreSmoke,
  evidenceSummary,
  stripeExample,
  isRunningCore,
  isEvaluatingExample,
  onRunCore,
  onEvaluateExample,
  onOpenDetail
}: ActionAttemptsPanelProps) {
  const decision =
    evidenceSummary?.decision_summary?.decision ?? response?.decision ?? coreSmoke?.governance_decision ?? "not_run";
  const missingControlCount =
    evidenceSummary?.decision_summary?.missing_control_count ??
    response?.missing_controls.length ??
    coreSmoke?.missing_controls.length ??
    0;
  const canExecute = evidenceSummary?.decision_summary?.can_execute ?? response?.can_execute ?? false;

  return (
    <SectionCard
      id="attempts"
      title="Action Attempts"
      action={
        <div className="flex flex-wrap gap-2">
          <button
            type="button"
            onClick={onRunCore}
            disabled={isRunningCore}
            className="inline-flex items-center gap-2 rounded-md bg-signal px-3 py-2 text-sm font-semibold text-ink transition hover:bg-signal/85 disabled:cursor-not-allowed disabled:opacity-60"
          >
            <Play className="h-4 w-4" aria-hidden="true" />
            {isRunningCore ? "Evaluating..." : "Run Governance Evaluation"}
          </button>
          <button
            type="button"
            onClick={onEvaluateExample}
            disabled={!stripeExample || isEvaluatingExample}
            className="inline-flex items-center gap-2 rounded-md border border-line px-3 py-2 text-sm font-semibold text-frost transition hover:bg-white/8 disabled:cursor-not-allowed disabled:opacity-60"
          >
            <PlugZap className="h-4 w-4" aria-hidden="true" />
            {isEvaluatingExample ? "Evaluating..." : "Evaluate Example Tool Attempt"}
          </button>
        </div>
      }
    >
      <div className="overflow-hidden rounded-lg border border-line">
        <div className="hidden grid-cols-[1fr_1fr_1fr_0.7fr_0.7fr_1fr_0.6fr_0.7fr] gap-3 border-b border-line bg-ink/80 px-4 py-3 font-mono text-[11px] uppercase text-steel xl:grid">
          <span>Attempt ID</span>
          <span>Agent</span>
          <span>Tool</span>
          <span>Risk</span>
          <span>Side Effect</span>
          <span>Decision</span>
          <span>Execute</span>
          <span>Missing</span>
        </div>

        {attempt ? (
          <button
            type="button"
            onClick={onOpenDetail}
            className="grid w-full gap-3 bg-ink/42 px-4 py-4 text-left transition hover:bg-white/7 xl:grid-cols-[1fr_1fr_1fr_0.7fr_0.7fr_1fr_0.6fr_0.7fr]"
          >
            <Cell label="Attempt ID" value={attempt.tool_attempt_id} mono />
            <Cell label="Agent" value={attempt.agent_id} mono />
            <Cell label="Tool" value={attempt.tool_id} mono />
            <Cell label="Risk Tier" value={formatSnakeCaseLabel(attempt.risk_tier)} />
            <Cell label="Side Effect" value={getBooleanLabel(attempt.side_effect)} />
            <div>
              <p className="mb-1 text-xs uppercase text-steel xl:hidden">Decision</p>
              <StatusBadge label={formatDecisionLabel(decision)} tone={decision === "allow" ? "available" : "blocked"} />
            </div>
            <Cell label="Can Execute" value={canExecute ? "Yes" : "No"} />
            <Cell label="Missing Controls" value={String(missingControlCount)} />
            <span className="flex items-center gap-2 text-sm font-semibold text-signal xl:col-span-8">
              <Eye className="h-4 w-4" aria-hidden="true" />
              Open action attempt detail
            </span>
          </button>
        ) : (
          <div className="p-6 text-sm text-steel">
            No action attempt evaluated yet. Run a governance evaluation to generate risk signals, controls, and an audit package.
          </div>
        )}
      </div>
    </SectionCard>
  );
}

function Cell({ label, value, mono = false }: { label: string; value: string; mono?: boolean }) {
  return (
    <div>
      <p className="mb-1 text-xs uppercase text-steel xl:hidden">{label}</p>
      <p className={`break-words text-sm text-frost ${mono ? "font-mono text-xs" : ""}`}>{value}</p>
    </div>
  );
}
