import { Sparkles } from "lucide-react";
import type { SimilarCase } from "../../lib/types";
import { StatusBadge } from "../StatusBadge";

type SimilarCasesPanelProps = {
  cases: SimilarCase[];
  loading?: boolean;
};

function decisionTone(decision?: string | null) {
  if (decision === "allow") return "verified" as const;
  return "blocked" as const;
}

function scorePct(score: number): string {
  return `${Math.round(Math.max(0, Math.min(1, score)) * 100)}%`;
}

export function SimilarCasesPanel({ cases, loading = false }: SimilarCasesPanelProps) {
  return (
    <section className="rounded-2xl border border-line bg-panel/80 p-5 shadow-command">
      <header className="mb-4 flex items-center gap-2">
        <Sparkles aria-hidden="true" className="h-4 w-4 text-violet" />
        <h2 className="text-sm font-semibold uppercase tracking-wide text-frost">
          Similar past governance cases
        </h2>
        <span className="ml-2 text-xs text-steel">Atlas Vector Search over agent memory</span>
      </header>

      {loading ? (
        <p className="text-sm text-steel">Retrieving semantically similar cases…</p>
      ) : cases.length === 0 ? (
        <p className="text-sm text-steel">
          No similar cases retrieved yet. Run the governed flow and ask Gemini to populate semantic memory.
        </p>
      ) : (
        <ul className="space-y-3">
          {cases.map((item) => (
            <li
              key={item.memory_id}
              className="rounded-xl border border-line/70 bg-panelSoft/60 p-4"
            >
              <div className="flex flex-wrap items-center justify-between gap-2">
                <div className="flex items-center gap-2">
                  <span className="font-mono text-xs text-steel">{item.memory_id}</span>
                  {item.seed_origin ? (
                    <span className="rounded-full border border-line bg-white/5 px-2 py-0.5 text-[10px] uppercase text-steel">
                      historical
                    </span>
                  ) : null}
                </div>
                <div className="flex items-center gap-3">
                  <StatusBadge label={item.decision ?? "unknown"} tone={decisionTone(item.decision)} icon="shield" />
                  <span
                    title="Cosine similarity"
                    className="rounded-full border border-violet/50 bg-violet/12 px-2.5 py-1 text-xs font-semibold text-frost"
                  >
                    {scorePct(item.score)} match
                  </span>
                </div>
              </div>
              {item.missing_controls && item.missing_controls.length > 0 ? (
                <p className="mt-2 text-xs text-steel">
                  Missing controls: {item.missing_controls.join(", ")}
                </p>
              ) : null}
              {item.search_text ? (
                <p className="mt-2 text-xs leading-relaxed text-steel/90">{item.search_text}</p>
              ) : null}
            </li>
          ))}
        </ul>
      )}
    </section>
  );
}
