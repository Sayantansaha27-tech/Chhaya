import { formatSnakeCaseLabel } from "../../lib/formatters";
import type { CoreGovernancePackage, EvidenceSummary } from "../../lib/types";

type EvidenceTimelineProps = {
  packageData: CoreGovernancePackage | null;
  summary: EvidenceSummary | null;
};

export function EvidenceTimeline({ packageData, summary }: EvidenceTimelineProps) {
  const items = [
    ["Action observed", Boolean(summary?.attempt_summary)],
    ["Context captured", Boolean(packageData?.context_snapshots.length)],
    ["Policy evaluated", Boolean(packageData?.policies_evaluated.length)],
    ["Decision made", Boolean(summary?.decision_summary)],
    ["Risks generated", Boolean(summary?.risk_summary.risk_count)],
    ["Controls generated", Boolean(summary?.control_summary.control_count)],
    ["Replay request created", Boolean(summary?.audit_readiness.replay_request_created)]
  ] as const;

  return (
    <div className="rounded-lg border border-line bg-ink/55 p-4">
      <h3 className="mb-4 text-sm font-semibold text-frost">Evidence Timeline</h3>
      <ol className="space-y-3">
        {items.map(([label, complete], index) => (
          <li key={label} className="flex gap-3">
            <span className={`mt-0.5 flex h-6 w-6 shrink-0 items-center justify-center rounded-full border font-mono text-[11px] ${
              complete ? "border-signal/50 bg-signal/10 text-signal" : "border-line bg-white/5 text-steel"
            }`}>
              {index + 1}
            </span>
            <div className="min-w-0">
              <p className="text-sm font-medium text-frost">{label}</p>
              <p className="mt-1 text-xs text-steel">{complete ? "Available in package" : "Not available yet"}</p>
            </div>
          </li>
        ))}
      </ol>
      {packageData?.governance_decision ? (
        <p className="mt-4 rounded-md border border-line bg-white/5 px-3 py-2 text-xs text-steel">
          Decision evidence: {formatSnakeCaseLabel(packageData.governance_decision.decision)}
        </p>
      ) : null}
    </div>
  );
}
