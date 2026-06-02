import { AlertOctagon, FileCode2 } from "lucide-react";
import type { RiskDetectionResult, RiskFlag } from "../lib/types";
import {
  compactIdList,
  formatConfidence,
  formatSnakeCaseLabel,
  getSeverityLabel
} from "../lib/formatters";
import { StatusBadge } from "./StatusBadge";

type RiskFlagCardsProps = {
  detection: RiskDetectionResult;
  onViewJson: (title: string, data: unknown) => void;
};

export function RiskFlagCards({ detection, onViewJson }: RiskFlagCardsProps) {
  const sorted = [...detection.risk_flags].sort((a, b) => severityRank(b.severity) - severityRank(a.severity));

  return (
    <section className="rounded-lg border border-line bg-panel/80 p-5">
      <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
        <div>
          <p className="text-xs font-semibold uppercase text-signal">Risk Detector</p>
          <h2 className="mt-2 text-xl font-semibold text-frost">Concrete risk flags</h2>
        </div>
        <button
          type="button"
          onClick={() => onViewJson("Risk detection", detection)}
          className="inline-flex items-center gap-2 rounded-md border border-line px-3 py-2 text-xs font-semibold uppercase text-frost transition hover:bg-white/8"
        >
          <FileCode2 aria-hidden="true" className="h-4 w-4" />
          Raw Risks
        </button>
      </div>

      <div className="mt-5 grid gap-3 sm:grid-cols-2">
        {sorted.map((risk) => (
          <RiskCard key={risk.risk_flag_id} risk={risk} />
        ))}
      </div>
    </section>
  );
}

function RiskCard({ risk }: { risk: RiskFlag }) {
  const critical = risk.severity === "critical";
  return (
    <article
      className={`rounded-lg border p-4 ${
        critical ? "border-amber/70 bg-amber/10" : "border-line bg-ink/35"
      }`}
    >
      <div className="flex items-start justify-between gap-3">
        <div>
          <p className="font-mono text-xs text-steel">{risk.risk_flag_id}</p>
          <h3 className="mt-2 text-base font-semibold text-frost">{risk.title}</h3>
        </div>
        <AlertOctagon aria-hidden="true" className={critical ? "h-5 w-5 text-amber" : "h-5 w-5 text-signal"} />
      </div>

      <div className="mt-4 flex flex-wrap gap-2">
        <StatusBadge
          label={getSeverityLabel(risk.severity)}
          tone={risk.severity === "critical" ? "critical" : risk.severity === "medium" ? "medium" : "high"}
          icon="alert"
        />
        <StatusBadge label={`Confidence ${formatConfidence(risk.confidence)}`} tone="neutral" icon="dot" />
      </div>

      <p className="mt-4 text-sm leading-6 text-steel">{risk.explanation}</p>

      <div className="mt-4 rounded-md border border-line bg-black/20 p-3">
        <p className="text-xs font-semibold uppercase text-steel">Evidence</p>
        <p className="mt-2 font-mono text-xs text-frost">{compactIdList(risk.evidence_event_ids)}</p>
      </div>
      <p className="mt-3 text-xs leading-5 text-steel">
        Focus: {formatSnakeCaseLabel(risk.recommended_investigation_focus)}
      </p>
    </article>
  );
}

function severityRank(severity: string): number {
  return { critical: 4, high: 3, medium: 2, low: 1 }[severity] ?? 0;
}
