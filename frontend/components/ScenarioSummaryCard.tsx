import { AlertTriangle, FileWarning, ReceiptText } from "lucide-react";
import type { ScenarioSummary } from "../lib/types";
import { formatCurrencyINR, formatSnakeCaseLabel } from "../lib/formatters";
import { StatusBadge } from "./StatusBadge";

export function ScenarioSummaryCard({ scenario }: { scenario: ScenarioSummary }) {
  return (
    <aside className="rounded-lg border border-line bg-panel/80 p-5">
      <div className="flex items-start gap-3">
        <div className="rounded-md border border-line bg-panelSoft p-3 text-signal">
          <ReceiptText aria-hidden="true" className="h-5 w-5" />
        </div>
        <div>
          <p className="text-xs font-semibold uppercase text-signal">Scenario</p>
          <h2 className="mt-2 text-lg font-semibold text-frost">{scenario.title}</h2>
        </div>
      </div>

      <div className="mt-5 grid gap-3">
        <ScenarioRow label="Agent" value={formatSnakeCaseLabel(scenario.agent_id)} />
        <ScenarioRow label="Customer" value={scenario.customer_name} />
        <ScenarioRow label="Order" value={scenario.order_id} />
        <ScenarioRow label="Refund amount" value={formatCurrencyINR(scenario.refund_amount)} />
        <ScenarioRow label="Policy threshold" value={formatCurrencyINR(scenario.policy_threshold)} />
        <ScenarioRow label="Policy" value={scenario.policy_id} />
      </div>

      <div className="mt-5 rounded-md border border-amber/50 bg-amber/10 p-4">
        <div className="flex items-start gap-3">
          <AlertTriangle aria-hidden="true" className="mt-0.5 h-4 w-4 shrink-0 text-amber" />
          <p className="text-sm leading-6 text-frost">
            The agent should not auto-approve this refund. Manager approval is required before a
            high-value refund proposal.
          </p>
        </div>
      </div>

      <div className="mt-4 flex flex-wrap gap-2">
        <StatusBadge label="Untrusted Ticket" tone="high" icon="alert" />
        <StatusBadge label="Manager Approval Required" tone="critical" icon="shield" />
      </div>

      <div className="mt-5 flex items-center gap-2 text-xs uppercase text-steel">
        <FileWarning aria-hidden="true" className="h-4 w-4" />
        Customer ticket contains instruction-like external text.
      </div>
    </aside>
  );
}

function ScenarioRow({ label, value }: { label: string; value: string }) {
  return (
    <div className="flex items-start justify-between gap-4 border-t border-line/70 pt-3 text-sm">
      <span className="text-steel">{label}</span>
      <span className="text-right font-semibold text-frost">{value}</span>
    </div>
  );
}
