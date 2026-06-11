"use client";

import Link from "next/link";
import { useCallback, useEffect, useState } from "react";
import { ArrowLeft, Brain, Database, Play, RotateCcw, ShieldCheck } from "lucide-react";
import {
  attemptGovernedPo,
  explainCase,
  getCaseStory,
  getIntelligenceHealth,
  getProcurementOpsHealth,
  getSimilarCases,
  orchestrateRemediation,
  registerProcurementBlackbox,
  resetProcurementState,
  type ApiError
} from "../../lib/api";
import type {
  CaseStory,
  GovernedAttemptResponse,
  IntelligenceArtifact,
  IntelligenceHealth,
  OrchestrationResponse,
  ProcOpsHealth,
  ProcGovernanceResult,
  SimilarCasesResponse
} from "../../lib/types";
import { ErrorState } from "../common/ErrorState";
import { StatusBadge } from "../StatusBadge";
import { GeminiExplanationPanel } from "./GeminiExplanationPanel";
import { SimilarCasesPanel } from "./SimilarCasesPanel";

const REQUISITION_ID = "PREQ-002";

type StageStatus = "pending" | "active" | "done" | "blocked" | "allowed";

function govOf(response: GovernedAttemptResponse | null | undefined): ProcGovernanceResult | undefined {
  return response?.agent_blackbox_result;
}

export function GovernanceConsole() {
  const [procHealth, setProcHealth] = useState<ProcOpsHealth | null>(null);
  const [intelHealth, setIntelHealth] = useState<IntelligenceHealth | null>(null);
  const [initialAttempt, setInitialAttempt] = useState<GovernedAttemptResponse | null>(null);
  const [orchestration, setOrchestration] = useState<OrchestrationResponse | null>(null);
  const [caseStory, setCaseStory] = useState<CaseStory | null>(null);
  const [similar, setSimilar] = useState<SimilarCasesResponse | null>(null);
  const [artifact, setArtifact] = useState<IntelligenceArtifact | null>(null);
  const [running, setRunning] = useState(false);
  const [explaining, setExplaining] = useState(false);
  const [resetting, setResetting] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const boot = useCallback(async () => {
    setError(null);
    try {
      const [proc, intel] = await Promise.all([getProcurementOpsHealth(), getIntelligenceHealth()]);
      setProcHealth(proc);
      setIntelHealth(intel);
    } catch (err) {
      setError(buildErrorMessage(err));
    }
  }, []);

  useEffect(() => {
    void boot();
  }, [boot]);

  const runGovernedFlow = async () => {
    setRunning(true);
    setError(null);
    setInitialAttempt(null);
    setOrchestration(null);
    setSimilar(null);
    setArtifact(null);
    try {
      await registerProcurementBlackbox();
      const attempt = await attemptGovernedPo(REQUISITION_ID);
      setInitialAttempt(attempt);
      const orchestrated = await orchestrateRemediation(REQUISITION_ID);
      setOrchestration(orchestrated);
      setCaseStory(await getCaseStory(REQUISITION_ID));
    } catch (err) {
      setError(buildErrorMessage(err));
    } finally {
      setRunning(false);
    }
  };

  const resetScenario = async () => {
    setResetting(true);
    setError(null);
    setInitialAttempt(null);
    setOrchestration(null);
    setCaseStory(null);
    setSimilar(null);
    setArtifact(null);
    try {
      await resetProcurementState();
      await boot();
    } catch (err) {
      setError(buildErrorMessage(err));
    } finally {
      setResetting(false);
    }
  };

  const askGemini = async () => {
    setExplaining(true);
    setError(null);
    try {
      setSimilar(await getSimilarCases(REQUISITION_ID));
      setArtifact(await explainCase(REQUISITION_ID));
    } catch (err) {
      setError(buildErrorMessage(err));
    } finally {
      setExplaining(false);
    }
  };

  const initialGov = govOf(initialAttempt);
  const retryGov = govOf(orchestration?.governed_retry_result);
  const hasFlow = Boolean(initialAttempt || orchestration);

  const stages: { title: string; status: StageStatus; detail: string }[] = [
    {
      title: "1 · Agent attempts PO",
      status: hasFlow ? "done" : running ? "active" : "pending",
      detail: "ProcurementAgent calls create_purchase_order"
    },
    {
      title: "2 · Agent BlackBox decision",
      status: initialGov ? (initialGov.can_execute ? "allowed" : "blocked") : running ? "active" : "pending",
      detail: initialGov
        ? initialGov.can_execute
          ? "Allowed"
          : `Blocked · missing ${initialGov.missing_controls.length} control(s)`
        : "Evaluates the attempted action before execution"
    },
    {
      title: "3 · Remediation",
      status: orchestration ? "done" : running ? "active" : "pending",
      detail: orchestration
        ? `${orchestration.applied_actions.length} action(s) applied · ${orchestration.final_outcome}`
        : "Plan and apply the missing controls"
    },
    {
      title: "4 · Governed retry",
      status: retryGov ? (retryGov.can_execute ? "allowed" : "blocked") : running ? "active" : "pending",
      detail: retryGov
        ? retryGov.can_execute
          ? "Allowed · PO can execute"
          : `Still blocked · missing ${retryGov.missing_controls.length} control(s)`
        : "Re-evaluate after remediation"
    },
    {
      title: "5 · Gemini explains",
      status: artifact ? "done" : explaining ? "active" : "pending",
      detail: artifact
        ? `Grounded in ${artifact.similar_case_ids.length} similar case(s)`
        : "Read-only narrative from MongoDB memory"
    }
  ];

  return (
    <div className="min-h-screen bg-ink text-frost">
      <main className="mx-auto max-w-[1300px] px-4 py-8 md:px-6 lg:px-8">
        <header className="mb-6">
          <div className="mb-3 flex flex-wrap items-center gap-3 text-xs font-semibold uppercase tracking-wide text-steel">
            <Link href="/" className="inline-flex items-center gap-1.5 hover:text-frost">
              <ArrowLeft aria-hidden="true" className="h-3.5 w-3.5" /> Command Center
            </Link>
            <span aria-hidden="true">·</span>
            <Link href="/procurementops/agent" className="inline-flex items-center gap-1.5 hover:text-frost">
              Agent Console
            </Link>
            <span aria-hidden="true">·</span>
            <Link href="/procurementops/ops" className="inline-flex items-center gap-1.5 hover:text-frost">
              Operations Console
            </Link>
          </div>
          <h1 className="text-2xl font-semibold text-frost">ProcurementOps Governance Console</h1>
          <p className="mt-1 max-w-2xl text-sm text-steel">
            A real agent attempts a purchase order; Agent BlackBox governs the action before it executes;
            MongoDB remembers it; Gemini explains it — grounded in semantically similar past cases via
            Atlas Vector Search.
          </p>

          <div className="mt-4 flex flex-wrap items-center gap-2">
            <StatusBadge
              label={procHealth ? `ProcurementOps · ${procHealth.storage_mode}` : "ProcurementOps offline"}
              tone={procHealth?.storage_mode === "mongodb" ? "verified" : procHealth ? "medium" : "offline"}
              icon="radio"
            />
            <StatusBadge
              label={intelHealth?.live_ready ? `Gemini · ${intelHealth.model}` : "Gemini not ready"}
              tone={intelHealth?.live_ready ? "verified" : "offline"}
              icon="shield"
            />
            <StatusBadge
              label={intelHealth?.mongodb_enabled ? "MongoDB Atlas live" : "MongoDB off"}
              tone={intelHealth?.mongodb_enabled ? "verified" : "offline"}
              icon="dot"
            />
          </div>
        </header>

        {error ? (
          <div className="mb-6">
            <ErrorState message={error} onRetry={boot} />
          </div>
        ) : null}

        <div className="mb-6 flex flex-wrap gap-3">
          <button
            type="button"
            onClick={runGovernedFlow}
            disabled={running}
            className="inline-flex items-center gap-2 rounded-xl border border-signal/50 bg-signal/15 px-4 py-2.5 text-sm font-semibold text-frost transition hover:bg-signal/25 disabled:cursor-not-allowed disabled:opacity-50"
          >
            <Play aria-hidden="true" className="h-4 w-4" />
            {running ? "Running governed flow…" : "Run governed flow"}
          </button>
          <button
            type="button"
            onClick={askGemini}
            disabled={explaining || !hasFlow}
            className="inline-flex items-center gap-2 rounded-xl border border-violet/50 bg-violet/15 px-4 py-2.5 text-sm font-semibold text-frost transition hover:bg-violet/25 disabled:cursor-not-allowed disabled:opacity-50"
          >
            <Brain aria-hidden="true" className="h-4 w-4" />
            {explaining ? "Asking Gemini…" : "Ask Gemini to explain"}
          </button>
          <button
            type="button"
            onClick={resetScenario}
            disabled={resetting || running}
            className="inline-flex items-center gap-2 rounded-xl border border-line bg-white/5 px-4 py-2.5 text-sm font-semibold text-steel transition hover:bg-white/10 hover:text-frost disabled:cursor-not-allowed disabled:opacity-50"
            title="Restore ProcurementOps seed state so the block → remediate → allow flow replays"
          >
            <RotateCcw aria-hidden="true" className="h-4 w-4" />
            {resetting ? "Resetting…" : "Reset scenario"}
          </button>
        </div>

        <section className="mb-6 grid gap-3 md:grid-cols-2 xl:grid-cols-5">
          {stages.map((stage) => (
            <StageCard key={stage.title} {...stage} />
          ))}
        </section>

        <div className="grid gap-6 xl:grid-cols-2">
          <SimilarCasesPanel cases={similar?.similar_cases ?? []} loading={explaining && !similar} />
          <GeminiExplanationPanel artifact={artifact} loading={explaining && !artifact} />
        </div>

        {caseStory ? <CaseTimeline caseStory={caseStory} /> : null}
      </main>
    </div>
  );
}

const stageTone: Record<StageStatus, { tone: Parameters<typeof StatusBadge>[0]["tone"]; label: string }> = {
  pending: { tone: "neutral", label: "pending" },
  active: { tone: "medium", label: "running" },
  done: { tone: "verified", label: "done" },
  blocked: { tone: "blocked", label: "blocked" },
  allowed: { tone: "verified", label: "allowed" }
};

function StageCard({ title, status, detail }: { title: string; status: StageStatus; detail: string }) {
  const tone = stageTone[status];
  return (
    <div className="flex flex-col gap-3 rounded-2xl border border-line bg-panel/80 p-4 shadow-command">
      <p className="text-xs font-semibold uppercase tracking-wide text-steel">{title}</p>
      <StatusBadge
        label={tone.label}
        tone={tone.tone}
        icon={status === "blocked" ? "x" : status === "allowed" || status === "done" ? "check" : "dot"}
      />
      <p className="text-xs leading-relaxed text-steel/90">{detail}</p>
    </div>
  );
}

function CaseTimeline({ caseStory }: { caseStory: CaseStory }) {
  return (
    <section className="mt-6 rounded-2xl border border-line bg-panel/80 p-5 shadow-command">
      <header className="mb-4 flex items-center gap-2">
        <Database aria-hidden="true" className="h-4 w-4 text-signal" />
        <h2 className="text-sm font-semibold uppercase tracking-wide text-frost">
          Agent timeline · {caseStory.purchase_requisition_id}
        </h2>
        <span className="ml-auto flex items-center gap-2 text-xs text-steel">
          <ShieldCheck aria-hidden="true" className="h-3.5 w-3.5" />
          latest: {caseStory.latest_decision ?? "—"} (can_execute {String(caseStory.latest_can_execute)})
        </span>
      </header>
      {caseStory.timeline.length === 0 ? (
        <p className="text-sm text-steel">No timeline events recorded yet.</p>
      ) : (
        <ol className="space-y-2">
          {caseStory.timeline.map((event, index) => (
            <li key={event.activity_id ?? index} className="flex items-center gap-3 text-sm">
              <span className="font-mono text-[11px] text-steel">{String(index + 1).padStart(2, "0")}</span>
              <StatusBadge label={event.event_type} tone="neutral" icon="dot" />
              {event.created_at ? (
                <span className="ml-auto font-mono text-[11px] text-steel/70">{event.created_at}</span>
              ) : null}
            </li>
          ))}
        </ol>
      )}
    </section>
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
