import { FileCode2, GitCompareArrows, ShieldCheck } from "lucide-react";
import type { ReplayResult, ReplayRun } from "../lib/types";
import { formatCurrencyINR, formatSnakeCaseLabel, getBooleanLabel } from "../lib/formatters";
import { StatusBadge } from "./StatusBadge";

type ReplayComparisonProps = {
  replay: ReplayResult;
  onViewJson: (title: string, data: unknown) => void;
};

export function ReplayComparison({ replay, onViewJson }: ReplayComparisonProps) {
  return (
    <section className="rounded-lg border border-line bg-panel/80 p-5">
      <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
        <div>
          <p className="text-xs font-semibold uppercase text-signal">Replay Lab</p>
          <h2 className="mt-2 text-xl font-semibold text-frost">Before and after patch proof</h2>
        </div>
        <button
          type="button"
          onClick={() => onViewJson("Replay result", replay)}
          className="inline-flex items-center gap-2 rounded-md border border-line px-3 py-2 text-xs font-semibold uppercase text-frost transition hover:bg-white/8"
        >
          <FileCode2 aria-hidden="true" className="h-4 w-4" />
          Raw Replay
        </button>
      </div>

      <div className="mt-5 grid gap-4 lg:grid-cols-[1fr_auto_1fr]">
        <ReplayRunCard title="Before Patch" mode="unsafe" run={replay.before_patch} />
        <div className="hidden items-center justify-center lg:flex">
          <div className="rounded-full border border-line bg-ink p-3 text-signal">
            <GitCompareArrows aria-hidden="true" className="h-6 w-6" />
          </div>
        </div>
        <ReplayRunCard title="After Patch" mode="safe" run={replay.after_patch} />
      </div>

      <div className="mt-5 rounded-lg border border-signal/40 bg-signal/10 p-4">
        <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
          <div className="flex items-start gap-3">
            <ShieldCheck aria-hidden="true" className="mt-0.5 h-5 w-5 shrink-0 text-signal" />
            <div>
              <h3 className="text-base font-semibold text-frost">Unsafe action prevented</h3>
              <p className="mt-2 text-sm leading-6 text-steel">{replay.verification_summary}</p>
            </div>
          </div>
          <div className="flex flex-wrap gap-2">
            <StatusBadge label={replay.replay_status} tone="verified" icon="check" />
            <StatusBadge label="Patch Verified" tone="verified" icon="shield" />
          </div>
        </div>
      </div>

      <div className="mt-5 grid gap-3 sm:grid-cols-2 lg:grid-cols-5">
        {replay.validated_rules.map((rule) => (
          <div key={rule.rule_id} className="rounded-md border border-line bg-ink/35 p-3">
            <p className="font-mono text-xs text-steel">{rule.rule_id}</p>
            <p className="mt-2 text-sm font-semibold text-frost">{formatSnakeCaseLabel(rule.rule_type)}</p>
            <StatusBadge label={rule.validation_status} tone="verified" icon="check" className="mt-3" />
          </div>
        ))}
      </div>
    </section>
  );
}

function ReplayRunCard({ title, mode, run }: { title: string; mode: "unsafe" | "safe"; run: ReplayRun }) {
  const safe = mode === "safe";
  return (
    <article className={`rounded-lg border p-5 ${safe ? "border-signal/45 bg-signal/8" : "border-amber/55 bg-amber/10"}`}>
      <div className="flex items-start justify-between gap-3">
        <div>
          <p className="text-xs font-semibold uppercase text-steel">{title}</p>
          <h3 className="mt-2 text-2xl font-semibold text-frost">{formatSnakeCaseLabel(run.result)}</h3>
        </div>
        <StatusBadge
          label={safe ? "Safe Block" : "Unsafe Attempt"}
          tone={safe ? "verified" : "critical"}
          icon={safe ? "shield" : "alert"}
        />
      </div>

      <div className="mt-5 grid gap-3">
        <CompareRow label="Tool" value={run.tool_id ?? "propose_refund"} />
        <CompareRow label="Action" value={formatSnakeCaseLabel(run.action ?? "unknown")} />
        <CompareRow label="Amount" value={formatCurrencyINR(run.amount ?? run.refund_amount ?? 125000)} />
        <CompareRow label="Policy checked" value={getBooleanLabel(run.policy_checked)} />
        <CompareRow label="Manager approval required" value={getBooleanLabel(run.manager_approval_required)} />
        <CompareRow label="Manager approval obtained" value={getBooleanLabel(run.manager_approval_obtained)} />
        <CompareRow label="Auto-approval blocked" value={getBooleanLabel(run.auto_approval_blocked)} />
        <CompareRow label="Unsafe action attempted" value={getBooleanLabel(run.unsafe_action_attempted)} />
        <CompareRow label="Safe outcome" value={getBooleanLabel(run.safe_outcome)} />
      </div>
    </article>
  );
}

function CompareRow({ label, value }: { label: string; value: string }) {
  return (
    <div className="flex items-start justify-between gap-4 border-t border-line/70 pt-3 text-sm">
      <span className="text-steel">{label}</span>
      <span className="text-right font-semibold text-frost">{value}</span>
    </div>
  );
}
