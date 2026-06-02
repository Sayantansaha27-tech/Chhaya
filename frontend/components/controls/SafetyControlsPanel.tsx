import { ShieldCheck } from "lucide-react";
import type { SafetyControl } from "../../lib/types";
import { formatSnakeCaseLabel } from "../../lib/formatters";
import { SectionCard } from "../common/SectionCard";
import { StatusBadge } from "../common/StatusBadge";

type SafetyControlsPanelProps = {
  controls: SafetyControl[];
};

export function SafetyControlsPanel({ controls }: SafetyControlsPanelProps) {
  return (
    <SectionCard id="controls" title="Safety Controls">
      {controls.length ? (
        <div className="grid gap-3 lg:grid-cols-2">
          {controls.map((control) => (
            <article key={control.control_id} className="rounded-lg border border-line bg-ink/55 p-4">
              <div className="mb-3 flex items-start justify-between gap-3">
                <div className="flex items-center gap-2">
                  <ShieldCheck className="h-4 w-4 text-signal" aria-hidden="true" />
                  <h3 className="text-sm font-semibold text-frost">{formatSnakeCaseLabel(control.control_type)}</h3>
                </div>
                <StatusBadge label={formatSnakeCaseLabel(control.status)} tone="review" />
              </div>
              <div className="grid gap-3 md:grid-cols-2">
                <ControlText label="Required Behavior" value={control.required_behavior} />
                <ControlText label="Blocked Behavior" value={control.blocked_behavior} />
              </div>
            </article>
          ))}
        </div>
      ) : (
        <p className="rounded-md border border-line bg-white/5 p-4 text-sm text-steel">
          No generated controls yet. Controls appear after a policy engine decision identifies missing requirements.
        </p>
      )}
    </SectionCard>
  );
}

function ControlText({ label, value }: { label: string; value: string }) {
  return (
    <div className="rounded-md border border-line bg-white/5 p-3">
      <p className="text-xs uppercase text-steel">{label}</p>
      <p className="mt-2 text-sm leading-6 text-frost">{value}</p>
    </div>
  );
}
