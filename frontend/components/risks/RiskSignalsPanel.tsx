import { Siren } from "lucide-react";
import type { RiskSignal } from "../../lib/types";
import { formatConfidence, formatSnakeCaseLabel, getSeverityLabel } from "../../lib/formatters";
import { SectionCard } from "../common/SectionCard";
import { StatusBadge } from "../common/StatusBadge";

type RiskSignalsPanelProps = {
  riskSignals: RiskSignal[];
};

export function RiskSignalsPanel({ riskSignals }: RiskSignalsPanelProps) {
  const severityCounts = riskSignals.reduce<Record<string, number>>((acc, signal) => {
    acc[signal.severity] = (acc[signal.severity] ?? 0) + 1;
    return acc;
  }, {});

  return (
    <SectionCard id="risks" title="Risk Signals">
      <div className="mb-5 grid gap-3 sm:grid-cols-3">
        {["high", "medium", "low"].map((severity) => (
          <div key={severity} className="rounded-md border border-line bg-ink/55 p-3">
            <p className="text-xs uppercase text-steel">{getSeverityLabel(severity)}</p>
            <p className="mt-2 font-mono text-2xl font-semibold text-frost">{severityCounts[severity] ?? 0}</p>
          </div>
        ))}
      </div>

      {riskSignals.length ? (
        <div className="grid gap-3 lg:grid-cols-2">
          {riskSignals.map((signal) => (
            <article key={signal.risk_signal_id} className="rounded-lg border border-line bg-ink/55 p-4 transition hover:border-signal/45">
              <div className="mb-3 flex items-start justify-between gap-3">
                <div className="flex items-center gap-2">
                  <Siren className="h-4 w-4 text-amber" aria-hidden="true" />
                  <h3 className="text-sm font-semibold text-frost">{formatSnakeCaseLabel(signal.risk_type)}</h3>
                </div>
                <StatusBadge label={getSeverityLabel(signal.severity)} tone="blocked" />
              </div>
              <p className="text-sm leading-6 text-steel">{signal.explanation}</p>
              <div className="mt-4 flex flex-wrap gap-2 text-xs">
                <span className="rounded-md border border-line px-2 py-1 font-mono text-steel">
                  Confidence {formatConfidence(signal.confidence)}
                </span>
                <span className="rounded-md border border-line px-2 py-1 font-mono text-steel">
                  {signal.risk_signal_id}
                </span>
              </div>
            </article>
          ))}
        </div>
      ) : (
        <p className="rounded-md border border-line bg-white/5 p-4 text-sm text-steel">
          No risk signals yet. Run a governance evaluation to populate this panel.
        </p>
      )}
    </SectionCard>
  );
}
