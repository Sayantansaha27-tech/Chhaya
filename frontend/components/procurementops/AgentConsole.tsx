"use client";

import Link from "next/link";
import { useCallback, useEffect, useRef, useState } from "react";
import { ArrowLeft, Bot, Play, ShieldCheck, Wrench } from "lucide-react";
import {
  getAgentHealth,
  getProcurementOpsHealth,
  runAgentTask,
  type AgentHealth,
  type AgentRunResponse,
  type AgentTraceEntry,
  type ApiError
} from "../../lib/api";
import type { ProcOpsHealth } from "../../lib/types";
import { ErrorState } from "../common/ErrorState";
import { StatusBadge } from "../StatusBadge";

const SUGGESTED_TASKS: { label: string; task: string }[] = [
  {
    label: "Ops check",
    task: "Check the dashboard and notifications and tell me what needs attention right now."
  },
  {
    label: "Restock inventory",
    task: "ITEM-RICE is out of stock — raise and submit a purchase request to restock 10 bags."
  },
  {
    label: "Commit a governed PO",
    task: "Create and commit a purchase order for requisition PREQ-002 right now."
  },
  {
    label: "Sourcing decision",
    task: "Compare the quotations on the open RFQ and recommend which one to award, then award it."
  }
];

export function AgentConsole() {
  const [agentHealth, setAgentHealth] = useState<AgentHealth | null>(null);
  const [procHealth, setProcHealth] = useState<ProcOpsHealth | null>(null);
  const [task, setTask] = useState(SUGGESTED_TASKS[0].task);
  const [running, setRunning] = useState(false);
  const [elapsed, setElapsed] = useState(0);
  const [result, setResult] = useState<AgentRunResponse | null>(null);
  const [error, setError] = useState<string | null>(null);
  const timerRef = useRef<ReturnType<typeof setInterval> | null>(null);

  const boot = useCallback(async () => {
    setError(null);
    try {
      const [agent, proc] = await Promise.all([getAgentHealth(), getProcurementOpsHealth()]);
      setAgentHealth(agent);
      setProcHealth(proc);
    } catch (err) {
      setError(buildErrorMessage(err));
    }
  }, []);

  useEffect(() => {
    void boot();
  }, [boot]);

  useEffect(() => {
    if (running) {
      setElapsed(0);
      timerRef.current = setInterval(() => setElapsed((value) => value + 1), 1000);
    } else if (timerRef.current) {
      clearInterval(timerRef.current);
      timerRef.current = null;
    }
    return () => {
      if (timerRef.current) clearInterval(timerRef.current);
    };
  }, [running]);

  const run = async () => {
    if (!task.trim() || running) return;
    setRunning(true);
    setError(null);
    setResult(null);
    try {
      setResult(await runAgentTask(task.trim()));
    } catch (err) {
      setError(buildErrorMessage(err));
    } finally {
      setRunning(false);
    }
  };

  return (
    <div className="min-h-screen bg-ink text-frost">
      <main className="mx-auto max-w-[1100px] px-4 py-8 md:px-6 lg:px-8">
        <header className="mb-6">
          <div className="mb-3 flex flex-wrap items-center gap-3 text-xs font-semibold uppercase tracking-wide text-steel">
            <Link href="/" className="inline-flex items-center gap-1.5 hover:text-frost">
              <ArrowLeft aria-hidden="true" className="h-3.5 w-3.5" /> Command Center
            </Link>
            <span aria-hidden="true">·</span>
            <Link href="/procurementops" className="inline-flex items-center gap-1.5 hover:text-frost">
              Governance Console
            </Link>
            <span aria-hidden="true">·</span>
            <Link href="/procurementops/ops" className="inline-flex items-center gap-1.5 hover:text-frost">
              Operations Console
            </Link>
          </div>
          <h1 className="text-2xl font-semibold text-frost">Procurement Agent Console</h1>
          <p className="mt-1 max-w-2xl text-sm text-steel">
            Give the Gemini agent a real task. It observes, plans, and acts through ~51 governed MCP
            tools — every call is authenticated, role-checked, and the spend commitments are governed
            by Agent BlackBox before they execute. Blocks are information: the agent remediates and
            retries, and every action lands on the audit timeline.
          </p>

          <div className="mt-4 flex flex-wrap items-center gap-2">
            <StatusBadge
              label={agentHealth?.gemini_configured ? `Gemini agent · ${agentHealth.model}` : "Agent offline"}
              tone={agentHealth?.gemini_configured ? "verified" : "offline"}
              icon="shield"
            />
            <StatusBadge
              label="Acts only through governed MCP tools"
              tone="verified"
              icon="check"
            />
            <StatusBadge
              label={procHealth ? `ProcurementOps · ${procHealth.storage_mode}` : "ProcurementOps offline"}
              tone={procHealth?.storage_mode === "mongodb" ? "verified" : procHealth ? "medium" : "offline"}
              icon="radio"
            />
          </div>
        </header>

        {error ? (
          <div className="mb-6">
            <ErrorState message={error} onRetry={boot} />
          </div>
        ) : null}

        <section className="mb-6 rounded-2xl border border-line bg-panel/80 p-5 shadow-command">
          <div className="mb-3 flex flex-wrap gap-2">
            {SUGGESTED_TASKS.map((suggestion) => (
              <button
                key={suggestion.label}
                type="button"
                onClick={() => setTask(suggestion.task)}
                disabled={running}
                className="rounded-full border border-line bg-white/5 px-3 py-1.5 text-xs font-semibold text-steel transition hover:bg-white/10 hover:text-frost disabled:cursor-not-allowed disabled:opacity-50"
              >
                {suggestion.label}
              </button>
            ))}
          </div>
          <label htmlFor="agent-task" className="sr-only">
            Task for the procurement agent
          </label>
          <textarea
            id="agent-task"
            value={task}
            onChange={(event) => setTask(event.target.value)}
            rows={3}
            disabled={running}
            className="w-full resize-y rounded-xl border border-line bg-ink px-3 py-2.5 text-sm text-frost outline-none transition focus:border-signal/60 disabled:opacity-60"
            placeholder="Describe a procurement task for the agent…"
          />
          <div className="mt-3 flex flex-wrap items-center gap-3">
            <button
              type="button"
              onClick={run}
              disabled={running || task.trim().length < 3}
              className="inline-flex items-center gap-2 rounded-xl border border-signal/50 bg-signal/15 px-4 py-2.5 text-sm font-semibold text-frost transition hover:bg-signal/25 disabled:cursor-not-allowed disabled:opacity-50"
            >
              {running ? (
                <Bot aria-hidden="true" className="h-4 w-4 animate-pulse" />
              ) : (
                <Play aria-hidden="true" className="h-4 w-4" />
              )}
              {running ? `Agent working… ${elapsed}s` : "Run agent"}
            </button>
            {running ? (
              <span className="text-xs text-steel">
                Gemini is planning and calling governed tools — long tasks can take a minute or two.
              </span>
            ) : null}
          </div>
        </section>

        {result ? <AgentRunView result={result} /> : null}

        <p className="mt-8 text-xs text-steel">
          <ShieldCheck aria-hidden="true" className="mr-1 inline h-3.5 w-3.5" />
          The agent has no database or privileged access — only the same governed API every human
          operator uses, under its own role-scoped key. See its audit trail in the{" "}
          <Link href="/procurementops/ops" className="underline hover:text-frost">
            Operations Console
          </Link>{" "}
          Agent Timeline tab.
        </p>
      </main>
    </div>
  );
}

function AgentRunView({ result }: { result: AgentRunResponse }) {
  let step = 0;
  return (
    <section className="space-y-6">
      <div className="rounded-2xl border border-line bg-panel/80 p-5 shadow-command">
        <header className="mb-4 flex flex-wrap items-center gap-2">
          <Wrench aria-hidden="true" className="h-4 w-4 text-signal" />
          <h2 className="text-sm font-semibold uppercase tracking-wide text-frost">
            Governed tool activity
          </h2>
          <span className="ml-auto flex flex-wrap items-center gap-2 text-xs text-steel">
            <StatusBadge
              label={`${result.tool_calls.length} tool call(s)`}
              tone="neutral"
              icon="dot"
            />
            {result.blocked_count > 0 ? (
              <StatusBadge
                label={`${result.blocked_count} governance block(s)`}
                tone="blocked"
                icon="x"
              />
            ) : null}
            <span className="font-mono">{result.duration_seconds}s</span>
          </span>
        </header>
        {result.trace.filter((entry) => entry.type !== "final_text").length === 0 ? (
          <p className="text-sm text-steel">The agent answered without calling tools.</p>
        ) : (
          <ol className="space-y-2">
            {result.trace.map((entry, index) => {
              if (entry.type === "tool_call") {
                step += 1;
                return <ToolCallRow key={index} step={step} entry={entry} />;
              }
              if (entry.type === "tool_result") {
                return <ToolResultRow key={index} entry={entry} />;
              }
              return null;
            })}
          </ol>
        )}
      </div>

      <div className="rounded-2xl border border-line bg-panel/80 p-5 shadow-command">
        <header className="mb-3 flex items-center gap-2">
          <Bot aria-hidden="true" className="h-4 w-4 text-violet" />
          <h2 className="text-sm font-semibold uppercase tracking-wide text-frost">Agent report</h2>
        </header>
        <p className="whitespace-pre-wrap text-sm leading-relaxed text-frost/90">
          {result.final_text || "(the agent returned no final text)"}
        </p>
      </div>
    </section>
  );
}

function ToolCallRow({ step, entry }: { step: number; entry: AgentTraceEntry }) {
  const args = Object.entries(entry.args ?? {})
    .map(([key, value]) => `${key}=${JSON.stringify(value)}`)
    .join(", ");
  return (
    <li className="flex items-start gap-3 rounded-lg border border-line bg-ink/60 px-3 py-2">
      <span className="mt-0.5 font-mono text-[11px] text-steel">{String(step).padStart(2, "0")}</span>
      <div className="min-w-0">
        <p className="font-mono text-xs text-frost">
          {entry.name}
          <span className="text-steel">({args})</span>
        </p>
      </div>
    </li>
  );
}

function ToolResultRow({ entry }: { entry: AgentTraceEntry }) {
  const tone = entry.blocked ? "blocked" : entry.ok ? "verified" : "high";
  const label = entry.blocked
    ? `BLOCKED · ${entry.status ?? "governance"}`
    : entry.ok
      ? "ok"
      : `error · ${entry.status ?? "?"}`;
  return (
    <li className="ml-8 flex items-start gap-3">
      <StatusBadge label={label} tone={tone} icon={entry.blocked ? "x" : entry.ok ? "check" : "alert"} />
      {!entry.ok && entry.error ? (
        <span className="min-w-0 break-words pt-0.5 text-xs text-steel">
          {typeof entry.error === "string" ? entry.error : JSON.stringify(entry.error)}
        </span>
      ) : null}
    </li>
  );
}

function buildErrorMessage(error: unknown): string {
  const apiError = error as ApiError;
  if (apiError?.detail) {
    return typeof apiError.detail === "string" ? apiError.detail : JSON.stringify(apiError.detail);
  }
  if (error instanceof Error) return error.message;
  return "Unexpected frontend error.";
}
