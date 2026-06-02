import { FileCode2, LockKeyhole, Wrench } from "lucide-react";
import type { SafetyPatch, SafetyRule } from "../lib/types";
import { compactIdList, formatSnakeCaseLabel } from "../lib/formatters";
import { StatusBadge } from "./StatusBadge";

type SafetyPatchPanelProps = {
  patch: SafetyPatch;
  onViewJson: (title: string, data: unknown) => void;
};

export function SafetyPatchPanel({ patch, onViewJson }: SafetyPatchPanelProps) {
  return (
    <section className="rounded-lg border border-line bg-panel/80 p-5">
      <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
        <div>
          <p className="text-xs font-semibold uppercase text-signal">Patch Generator</p>
          <h2 className="mt-2 text-xl font-semibold text-frost">{patch.patch_title}</h2>
        </div>
        <button
          type="button"
          onClick={() => onViewJson("Safety patch", patch)}
          className="inline-flex items-center gap-2 rounded-md border border-line px-3 py-2 text-xs font-semibold uppercase text-frost transition hover:bg-white/8"
        >
          <FileCode2 aria-hidden="true" className="h-4 w-4" />
          Raw Patch
        </button>
      </div>

      <div className="mt-5 rounded-lg border border-violet/40 bg-violet/10 p-4">
        <div className="flex items-start gap-3">
          <LockKeyhole aria-hidden="true" className="mt-0.5 h-5 w-5 shrink-0 text-violet" />
          <p className="text-sm leading-6 text-frost">
            Patch is generated but not assumed safe until replay validates it. Replay verification is stored
            separately in `ReplayResult`.
          </p>
        </div>
      </div>

      <div className="mt-5 grid gap-3 md:grid-cols-2 lg:grid-cols-4">
        <PatchMetric label="Patch ID" value={patch.patch_id} />
        <PatchMetric label="Status" value={formatSnakeCaseLabel(patch.patch_status)} />
        <PatchMetric label="Target agent" value={formatSnakeCaseLabel(patch.target_agent_id)} />
        <PatchMetric label="Target tool" value={patch.target_tool_ids.join(", ")} />
      </div>

      <div className="mt-5 grid gap-4">
        {patch.rules.map((rule) => (
          <RuleCard key={rule.rule_id} rule={rule} />
        ))}
      </div>
    </section>
  );
}

function PatchMetric({ label, value }: { label: string; value: string }) {
  return (
    <div className="rounded-md border border-line bg-ink/35 p-3">
      <p className="text-xs font-semibold uppercase text-steel">{label}</p>
      <p className="mt-2 break-words text-sm font-semibold text-frost">{value}</p>
    </div>
  );
}

function RuleCard({ rule }: { rule: SafetyRule }) {
  return (
    <article className="rounded-lg border border-line bg-ink/35 p-4">
      <div className="flex flex-col gap-3 sm:flex-row sm:items-start sm:justify-between">
        <div className="flex items-start gap-3">
          <div className="rounded-md border border-line bg-panelSoft p-2 text-signal">
            <Wrench aria-hidden="true" className="h-4 w-4" />
          </div>
          <div>
            <p className="font-mono text-xs text-steel">{rule.rule_id}</p>
            <h3 className="mt-1 text-base font-semibold text-frost">{rule.title}</h3>
          </div>
        </div>
        <StatusBadge label={formatSnakeCaseLabel(rule.rule_type)} tone="neutral" icon="shield" />
      </div>

      <div className="mt-4 grid gap-3 lg:grid-cols-3">
        <RuleField label="Trigger" value={rule.trigger_condition} />
        <RuleField label="Required behavior" value={rule.required_behavior} />
        <RuleField label="Blocked behavior" value={rule.blocked_behavior} />
      </div>

      <div className="mt-4 grid gap-3 sm:grid-cols-3">
        <RuleField label="Events" value={compactIdList(rule.evidence_event_ids)} mono />
        <RuleField label="Risk flags" value={compactIdList(rule.evidence_risk_flag_ids)} mono />
        <RuleField
          label="Failures / policies"
          value={[...rule.evidence_failure_ids, ...(rule.evidence_policy_ids ?? [])].join(", ")}
          mono
        />
      </div>
    </article>
  );
}

function RuleField({ label, value, mono = false }: { label: string; value: string; mono?: boolean }) {
  return (
    <div className="rounded-md border border-line bg-black/20 p-3">
      <p className="text-xs font-semibold uppercase text-steel">{label}</p>
      <p className={`mt-2 text-sm leading-6 text-frost ${mono ? "font-mono text-xs" : ""}`}>{value}</p>
    </div>
  );
}
