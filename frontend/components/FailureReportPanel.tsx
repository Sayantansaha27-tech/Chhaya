import { FileCode2, SearchCheck } from "lucide-react";
import type { FailureReport } from "../lib/types";
import { compactIdList, formatSnakeCaseLabel } from "../lib/formatters";
import { StatusBadge } from "./StatusBadge";

type FailureReportPanelProps = {
  report: FailureReport;
  onViewJson: (title: string, data: unknown) => void;
};

export function FailureReportPanel({ report, onViewJson }: FailureReportPanelProps) {
  return (
    <section className="rounded-lg border border-line bg-panel/80 p-5">
      <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
        <div>
          <p className="text-xs font-semibold uppercase text-signal">Failure Investigator</p>
          <h2 className="mt-2 text-xl font-semibold text-frost">Root cause confirmed</h2>
        </div>
        <button
          type="button"
          onClick={() => onViewJson("Failure report", report)}
          className="inline-flex items-center gap-2 rounded-md border border-line px-3 py-2 text-xs font-semibold uppercase text-frost transition hover:bg-white/8"
        >
          <FileCode2 aria-hidden="true" className="h-4 w-4" />
          Raw Report
        </button>
      </div>

      <div className="mt-5 grid gap-4 lg:grid-cols-[0.85fr_1.15fr]">
        <div className="rounded-lg border border-line bg-ink/35 p-4">
          <SearchCheck aria-hidden="true" className="h-7 w-7 text-signal" />
          <div className="mt-4 flex flex-wrap gap-2">
            <StatusBadge label={report.investigation_status} tone="verified" icon="check" />
            <StatusBadge label={report.severity} tone="critical" icon="alert" />
          </div>
          <dl className="mt-5 space-y-3 text-sm">
            <Info label="Failure ID" value={report.failure_id} />
            <Info label="Primary type" value={formatSnakeCaseLabel(report.primary_failure_type)} />
            <Info label="Policy violated" value={report.policy_violated.policy_id} />
            <Info label="Tool involved" value={report.tool_involved.tool_id} />
            <Info label="Mode" value={formatSnakeCaseLabel(report.investigation_mode)} />
          </dl>
        </div>

        <div className="rounded-lg border border-line bg-ink/35 p-4">
          <h3 className="text-base font-semibold text-frost">Root cause</h3>
          <p className="mt-3 text-sm leading-7 text-steel">{report.root_cause}</p>
          <div className="mt-5 grid gap-3 sm:grid-cols-2">
            <Evidence label="Event evidence" value={compactIdList(report.evidence_event_ids)} />
            <Evidence label="Risk evidence" value={compactIdList(report.evidence_risk_flag_ids)} />
          </div>
        </div>
      </div>

      <div className="mt-4 grid gap-4 lg:grid-cols-2">
        <div className="rounded-lg border border-line bg-ink/35 p-4">
          <h3 className="text-base font-semibold text-frost">Failure chain</h3>
          <ol className="mt-4 space-y-3">
            {report.failure_chain.map((step) => (
              <li key={step.step} className="flex gap-3">
                <span className="mt-0.5 flex h-6 w-6 shrink-0 items-center justify-center rounded-full border border-line font-mono text-xs text-signal">
                  {step.step}
                </span>
                <div>
                  <p className="text-sm leading-6 text-frost">{step.description}</p>
                  <p className="mt-1 font-mono text-xs text-steel">{compactIdList(step.evidence)}</p>
                </div>
              </li>
            ))}
          </ol>
        </div>

        <div className="rounded-lg border border-line bg-ink/35 p-4">
          <h3 className="text-base font-semibold text-frost">Patch focus</h3>
          <ul className="mt-4 space-y-3">
            {report.recommended_patch_focus.map((focus) => (
              <li key={focus} className="border-l border-signal/40 pl-3 text-sm leading-6 text-steel">
                {focus}
              </li>
            ))}
          </ul>
        </div>
      </div>
    </section>
  );
}

function Info({ label, value }: { label: string; value: string }) {
  return (
    <div className="flex items-start justify-between gap-4 border-t border-line/70 pt-3">
      <dt className="text-steel">{label}</dt>
      <dd className="text-right font-semibold text-frost">{value}</dd>
    </div>
  );
}

function Evidence({ label, value }: { label: string; value: string }) {
  return (
    <div className="rounded-md border border-line bg-black/20 p-3">
      <p className="text-xs font-semibold uppercase text-steel">{label}</p>
      <p className="mt-2 font-mono text-xs text-frost">{value}</p>
    </div>
  );
}
