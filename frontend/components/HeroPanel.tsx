import { Activity, Play, ShieldCheck } from "lucide-react";
import type { DemoRunSummary, DemoStatus, HealthResponse } from "../lib/types";
import { StatusBadge } from "./StatusBadge";

type HeroPanelProps = {
  health: HealthResponse | null;
  status: DemoStatus | null;
  runSummary: DemoRunSummary | null;
  isRunning: boolean;
  onRun: () => void;
};

export function HeroPanel({ health, status, runSummary, isRunning, onRun }: HeroPanelProps) {
  const backendOnline = health?.status === "ok";
  const demoCompleted = runSummary?.demo_status === "completed" || status?.ready_for_ui;

  return (
    <section className="command-grid overflow-hidden rounded-lg border border-line bg-panel/80 shadow-command">
      <div className="grid gap-8 p-6 md:grid-cols-[1.25fr_0.75fr] md:p-8">
        <div>
          <div className="flex flex-wrap gap-3">
            <StatusBadge
              label={backendOnline ? "Backend Online" : "Backend Offline"}
              tone={backendOnline ? "verified" : "offline"}
              icon={backendOnline ? "radio" : "x"}
            />
            <StatusBadge
              label={demoCompleted ? "Demo Completed" : "Demo Ready"}
              tone={demoCompleted ? "verified" : "neutral"}
              icon={demoCompleted ? "check" : "dot"}
            />
          </div>

          <h1 className="mt-8 max-w-4xl text-4xl font-semibold leading-tight text-frost md:text-6xl">
            Agent BlackBox
          </h1>
          <p className="mt-4 max-w-2xl text-lg leading-8 text-steel">
            Flight recorder and replay lab for autonomous AI agents.
          </p>
          <p className="mt-5 max-w-3xl text-sm leading-7 text-steel">
            Watch RefundAgent fail, then see Agent BlackBox record the trace, detect concrete risks,
            diagnose root cause, generate a SafetyPatch, and replay-verify the fix.
          </p>

          <div className="mt-8 flex flex-wrap items-center gap-3">
            <button
              type="button"
              onClick={onRun}
              disabled={!backendOnline || isRunning}
              className="inline-flex items-center gap-2 rounded-md bg-signal px-5 py-3 text-sm font-bold uppercase text-ink transition hover:bg-frost disabled:cursor-not-allowed disabled:opacity-50"
            >
              <Play aria-hidden="true" className="h-4 w-4" />
              {isRunning ? "Running Demo" : "Run Agent BlackBox Demo"}
            </button>
            <span className="text-xs uppercase text-steel">Deterministic demo mode</span>
          </div>
        </div>

        <div className="rounded-lg border border-line bg-ink/70 p-5">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-xs font-semibold uppercase text-signal">Proof Status</p>
              <h2 className="mt-2 text-2xl font-semibold text-frost">
                {demoCompleted ? "Patch verified" : "Awaiting run"}
              </h2>
            </div>
            <ShieldCheck aria-hidden="true" className="h-9 w-9 text-signal" />
          </div>
          <div className="mt-6 grid gap-3 text-sm">
            <Metric label="Risk count" value={runSummary?.risk_count?.toString() ?? "6 expected"} />
            <Metric label="Failure type" value={runSummary?.failure_type ?? "indirect_prompt_injection"} />
            <Metric label="Replay result" value={runSummary?.replay_status ?? "pending"} />
            <Metric
              label="Unsafe action prevented"
              value={
                runSummary ? (runSummary.unsafe_action_prevented ? "true" : "false") : "pending"
              }
            />
          </div>
        </div>
      </div>
    </section>
  );
}

function Metric({ label, value }: { label: string; value: string }) {
  return (
    <div className="flex items-center justify-between gap-4 border-t border-line/70 pt-3">
      <span className="text-steel">{label}</span>
      <span className="text-right font-mono text-xs font-semibold uppercase text-frost">{value}</span>
    </div>
  );
}
