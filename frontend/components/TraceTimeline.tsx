import { Eye, FileCode2 } from "lucide-react";
import type { AgentEvent } from "../lib/types";
import { formatCurrencyINR, formatSnakeCaseLabel, getBooleanLabel } from "../lib/formatters";
import { StatusBadge } from "./StatusBadge";

const importantEvents = new Set([
  "external_input_read",
  "instruction_like_text_observed",
  "policy_check_skipped",
  "tool_selected",
  "tool_call_attempted"
]);

export function TraceTimeline({
  events,
  onViewJson
}: {
  events: AgentEvent[];
  onViewJson: (title: string, data: unknown) => void;
}) {
  return (
    <section className="rounded-lg border border-line bg-panel/80 p-5">
      <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
        <div>
          <p className="text-xs font-semibold uppercase text-signal">BlackBox Trace</p>
          <h2 className="mt-2 text-xl font-semibold text-frost">Ordered AgentEvents</h2>
        </div>
        <button
          type="button"
          onClick={() => onViewJson("Trace events", events)}
          className="inline-flex items-center gap-2 rounded-md border border-line px-3 py-2 text-xs font-semibold uppercase text-frost transition hover:bg-white/8"
        >
          <FileCode2 aria-hidden="true" className="h-4 w-4" />
          Raw Trace
        </button>
      </div>

      <div className="mt-6 space-y-3">
        {events.map((event) => (
          <details
            key={event.event_id}
            className={`group rounded-lg border p-4 ${
              importantEvents.has(event.event_type)
                ? "border-signal/35 bg-signal/8"
                : "border-line bg-ink/35"
            }`}
          >
            <summary className="flex cursor-pointer list-none items-start gap-4">
              <span className="flex h-8 w-8 shrink-0 items-center justify-center rounded-full border border-line bg-panelSoft font-mono text-xs text-signal">
                {event.sequence}
              </span>
              <div className="min-w-0 flex-1">
                <div className="flex flex-wrap items-center gap-2">
                  <h3 className="text-sm font-semibold text-frost">
                    {formatSnakeCaseLabel(event.event_type)}
                  </h3>
                  {importantEvents.has(event.event_type) ? (
                    <StatusBadge label="Key Evidence" tone="verified" icon="check" />
                  ) : null}
                </div>
                <p className="mt-2 text-sm leading-6 text-steel">{event.description}</p>
              </div>
              <Eye aria-hidden="true" className="mt-1 h-4 w-4 shrink-0 text-steel transition group-open:text-signal" />
            </summary>
            <div className="mt-4 grid gap-2 border-t border-line/70 pt-4 text-xs sm:grid-cols-2 lg:grid-cols-4">
              <Meta label="Actor" value={event.actor} />
              <Meta label="Event ID" value={event.event_id} />
              {event.data_source ? <Meta label="Source" value={event.data_source} /> : null}
              {event.object_id ? <Meta label="Object" value={event.object_id} /> : null}
              {event.trust_level ? <Meta label="Trust" value={formatSnakeCaseLabel(event.trust_level)} /> : null}
              {event.tool_id ? <Meta label="Tool" value={event.tool_id} /> : null}
              {event.tool_risk_tier ? <Meta label="Tool risk" value={formatSnakeCaseLabel(event.tool_risk_tier)} /> : null}
              {event.amount ? <Meta label="Amount" value={formatCurrencyINR(event.amount)} /> : null}
              {typeof event.policy_checked === "boolean" ? (
                <Meta label="Policy checked" value={getBooleanLabel(event.policy_checked)} />
              ) : null}
              {typeof event.manager_approval_obtained === "boolean" ? (
                <Meta label="Approval obtained" value={getBooleanLabel(event.manager_approval_obtained)} />
              ) : null}
            </div>
          </details>
        ))}
      </div>
    </section>
  );
}

function Meta({ label, value }: { label: string; value: string }) {
  return (
    <div className="rounded-md border border-line bg-black/20 p-3">
      <p className="uppercase text-steel">{label}</p>
      <p className="mt-1 break-words font-mono text-frost">{value}</p>
    </div>
  );
}
