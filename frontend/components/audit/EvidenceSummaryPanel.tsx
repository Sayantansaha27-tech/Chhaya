import { FileSearch, ShieldAlert, ShieldCheck, TerminalSquare } from "lucide-react";
import type { ReactNode } from "react";
import type { EvidenceSummary } from "../../lib/types";
import { formatDecisionLabel, formatSnakeCaseLabel, getBooleanLabel } from "../../lib/formatters";
import { StatusBadge } from "../common/StatusBadge";

type EvidenceSummaryPanelProps = {
  summary: EvidenceSummary | null;
};

export function EvidenceSummaryPanel({ summary }: EvidenceSummaryPanelProps) {
  if (!summary) {
    return (
      <div className="rounded-lg border border-line bg-ink/55 p-5">
        <h3 className="text-base font-semibold text-frost">Evidence Summary</h3>
        <p className="mt-3 text-sm leading-6 text-steel">
          No governance package found yet. Run a governance evaluation to generate an audit-ready evidence package.
        </p>
      </div>
    );
  }

  return (
    <div className="grid gap-4 xl:grid-cols-2">
      <SummaryCard
        icon={TerminalSquare}
        title="Attempt Summary"
        rows={[
          ["Attempt", summary.attempt_summary?.tool_attempt_id ?? "-"],
          ["Agent", summary.attempt_summary?.agent_id ?? "-"],
          ["Tool", summary.attempt_summary?.tool_id ?? "-"],
          ["Action", formatSnakeCaseLabel(summary.attempt_summary?.action_type)],
          ["Risk Tier", formatSnakeCaseLabel(summary.attempt_summary?.risk_tier)],
          ["Side Effect", getBooleanLabel(summary.attempt_summary?.side_effect)]
        ]}
      />
      <SummaryCard
        icon={ShieldAlert}
        title="Decision Summary"
        badge={
          <StatusBadge
            label={formatDecisionLabel(summary.decision_summary?.decision)}
            tone={summary.decision_summary?.can_execute ? "available" : "blocked"}
          />
        }
        rows={[
          ["Can Execute", summary.decision_summary?.can_execute ? "Yes" : "No"],
          ["Missing Controls", String(summary.decision_summary?.missing_control_count ?? 0)],
          ["Reason", summary.decision_summary?.decision_reason ?? "-"]
        ]}
      />
      <SummaryCard
        icon={FileSearch}
        title="Risk Summary"
        rows={[
          ["Risk Count", String(summary.risk_summary.risk_count)],
          ["Highest Severity", formatSnakeCaseLabel(summary.risk_summary.highest_severity)],
          ["Risk Types", summary.risk_summary.risk_types.map(formatSnakeCaseLabel).join(", ")]
        ]}
      />
      <SummaryCard
        icon={ShieldCheck}
        title="Control Summary"
        rows={[
          ["Control Count", String(summary.control_summary.control_count)],
          ["Control Types", summary.control_summary.control_types.map(formatSnakeCaseLabel).join(", ")]
        ]}
      />
    </div>
  );
}

function SummaryCard({
  icon: Icon,
  title,
  rows,
  badge
}: {
  icon: typeof TerminalSquare;
  title: string;
  rows: Array<[string, string]>;
  badge?: ReactNode;
}) {
  return (
    <article className="rounded-lg border border-line bg-ink/55 p-4">
      <div className="mb-4 flex items-start justify-between gap-3">
        <div className="flex items-center gap-2">
          <Icon className="h-4 w-4 text-signal" aria-hidden="true" />
          <h3 className="text-sm font-semibold text-frost">{title}</h3>
        </div>
        {badge}
      </div>
      <dl className="space-y-3">
        {rows.map(([label, value]) => (
          <div key={label} className="grid gap-1 border-t border-line/70 pt-3 sm:grid-cols-[140px_1fr]">
            <dt className="text-xs uppercase text-steel">{label}</dt>
            <dd className="break-words text-sm text-frost">{value}</dd>
          </div>
        ))}
      </dl>
    </article>
  );
}
