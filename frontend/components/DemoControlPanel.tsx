import { FileCode2, RefreshCcw, Rocket } from "lucide-react";
import type { DemoPackage, DemoRunSummary, DemoStatus } from "../lib/types";
import { formatSnakeCaseLabel } from "../lib/formatters";
import { StatusBadge } from "./StatusBadge";

type DemoControlPanelProps = {
  status: DemoStatus | null;
  packageData: DemoPackage | null;
  runSummary: DemoRunSummary | null;
  isRunning: boolean;
  isReloading: boolean;
  onRun: () => void;
  onReload: () => void;
  onViewJson: () => void;
};

export function DemoControlPanel({
  status,
  packageData,
  runSummary,
  isRunning,
  isReloading,
  onRun,
  onReload,
  onViewJson
}: DemoControlPanelProps) {
  return (
    <section className="rounded-lg border border-line bg-panel/80 p-5">
      <div className="flex flex-col gap-5 lg:flex-row lg:items-center lg:justify-between">
        <div>
          <div className="flex flex-wrap gap-2">
            <StatusBadge
              label={status?.ready_for_ui ? "Ready For UI" : "Artifacts Pending"}
              tone={status?.ready_for_ui ? "verified" : "neutral"}
              icon={status?.ready_for_ui ? "check" : "dot"}
            />
            {packageData ? (
              <StatusBadge label={packageData.proof_status} tone="verified" icon="shield" />
            ) : null}
          </div>
          <h2 className="mt-4 text-xl font-semibold text-frost">Demo control</h2>
          <p className="mt-2 max-w-3xl text-sm leading-6 text-steel">
            Run the full backend chain or reload the saved `DemoPackage` without changing core backend logic.
          </p>
        </div>

        <div className="flex flex-wrap gap-3">
          <button
            type="button"
            onClick={onRun}
            disabled={isRunning}
            className="inline-flex items-center gap-2 rounded-md bg-signal px-4 py-3 text-sm font-bold uppercase text-ink transition hover:bg-frost disabled:cursor-not-allowed disabled:opacity-50"
          >
            <Rocket aria-hidden="true" className="h-4 w-4" />
            {isRunning ? "Running" : "Run Full Demo"}
          </button>
          <button
            type="button"
            onClick={onReload}
            disabled={isReloading}
            className="inline-flex items-center gap-2 rounded-md border border-line px-4 py-3 text-sm font-semibold uppercase text-frost transition hover:bg-white/8 disabled:cursor-not-allowed disabled:opacity-50"
          >
            <RefreshCcw aria-hidden="true" className="h-4 w-4" />
            Reload Package
          </button>
          <button
            type="button"
            onClick={onViewJson}
            disabled={!packageData}
            className="inline-flex items-center gap-2 rounded-md border border-line px-4 py-3 text-sm font-semibold uppercase text-frost transition hover:bg-white/8 disabled:cursor-not-allowed disabled:opacity-50"
          >
            <FileCode2 aria-hidden="true" className="h-4 w-4" />
            View Raw Package
          </button>
        </div>
      </div>

      {runSummary ? (
        <div className="mt-5 grid gap-3 border-t border-line pt-5 sm:grid-cols-2 lg:grid-cols-5">
          <SummaryMetric label="Risks" value={String(runSummary.risk_count)} />
          <SummaryMetric label="Failure" value={formatSnakeCaseLabel(runSummary.failure_type)} />
          <SummaryMetric label="Patch" value={runSummary.patch_id} />
          <SummaryMetric label="Replay" value={formatSnakeCaseLabel(runSummary.replay_status)} />
          <SummaryMetric
            label="Prevented"
            value={runSummary.unsafe_action_prevented ? "Yes" : "No"}
          />
        </div>
      ) : null}
    </section>
  );
}

function SummaryMetric({ label, value }: { label: string; value: string }) {
  return (
    <div className="rounded-md border border-line bg-ink/45 p-3">
      <p className="text-xs font-semibold uppercase text-steel">{label}</p>
      <p className="mt-2 break-words text-sm font-semibold text-frost">{value}</p>
    </div>
  );
}
