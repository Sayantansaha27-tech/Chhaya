import type { AuditHealth, CoreGovernancePackage, EvidenceSummary } from "../../lib/types";
import { formatDecisionLabel } from "../../lib/formatters";
import { JsonInspector } from "./JsonInspector";
import { StatusBadge } from "../common/StatusBadge";

type GovernancePackagePanelProps = {
  packageData: CoreGovernancePackage | null;
  evidenceSummary: EvidenceSummary | null;
  auditHealth: AuditHealth | null;
  packageError: string | null;
};

export function GovernancePackagePanel({
  packageData,
  evidenceSummary,
  auditHealth,
  packageError
}: GovernancePackagePanelProps) {
  if (packageError && !packageData) {
    return (
      <div className="rounded-lg border border-line bg-ink/55 p-5">
        <h3 className="text-base font-semibold text-frost">Governance Package</h3>
        <p className="mt-3 text-sm leading-6 text-steel">{packageError}</p>
      </div>
    );
  }

  if (!packageData) {
    return (
      <div className="rounded-lg border border-line bg-ink/55 p-5">
        <h3 className="text-base font-semibold text-frost">Governance Package</h3>
        <p className="mt-3 text-sm leading-6 text-steel">
          No governance package found yet. Run a governance evaluation to generate an audit-ready evidence package.
        </p>
        {auditHealth ? (
          <p className="mt-4 font-mono text-xs text-steel">Stored packages: {auditHealth.package_count}</p>
        ) : null}
      </div>
    );
  }

  const decision = packageData.governance_decision?.decision ?? evidenceSummary?.decision_summary?.decision ?? "not_run";

  return (
    <div className="grid gap-4 lg:grid-cols-[0.85fr_1.15fr]">
      <div className="rounded-lg border border-line bg-ink/55 p-5">
        <div className="mb-4 flex flex-wrap gap-2">
          <StatusBadge label={packageData.governance_status} tone="available" />
          <StatusBadge
            label={formatDecisionLabel(decision)}
            tone={evidenceSummary?.decision_summary?.can_execute ? "available" : "blocked"}
          />
        </div>
        <dl className="space-y-3 text-sm">
          <AuditRow label="Package ID" value={packageData.package_id} />
          <AuditRow label="Episode ID" value={packageData.episode.episode_id} />
          <AuditRow label="Tool Attempt" value={packageData.tool_attempts[0]?.tool_attempt_id ?? "-"} />
          <AuditRow label="Policy Evaluations" value={String(packageData.policies_evaluated.length)} />
          <AuditRow label="Risk Signals" value={String(packageData.risk_signals.length)} />
          <AuditRow label="Failure Findings" value={String(packageData.failure_findings.length)} />
          <AuditRow label="Safety Controls" value={String(packageData.safety_controls.length)} />
          <AuditRow label="Replay Request" value={packageData.replay_verification_request.verification_status} />
        </dl>
      </div>
      <JsonInspector title="Full CoreGovernancePackage JSON" data={packageData} />
    </div>
  );
}

function AuditRow({ label, value }: { label: string; value: string }) {
  return (
    <div className="flex items-center justify-between gap-4 border-b border-line/70 pb-3">
      <dt className="text-steel">{label}</dt>
      <dd className="break-words text-right font-mono text-xs font-semibold uppercase text-frost">{value}</dd>
    </div>
  );
}
