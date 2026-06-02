import type { AuditReadiness, CoreGovernancePackage } from "../../lib/types";
import { ProgressBar } from "../common/ProgressBar";
import { StatusBadge } from "../common/StatusBadge";

type AuditReadinessBarProps = {
  readiness: AuditReadiness | null;
  packageData?: CoreGovernancePackage | null;
};

export function AuditReadinessBar({ readiness, packageData }: AuditReadinessBarProps) {
  const checks = [
    ["Package Available", Boolean(readiness?.package_available)],
    ["Decision Available", Boolean(packageData?.governance_decision)],
    ["Risks Available", Boolean(packageData?.risk_signals.length)],
    ["Controls Available", Boolean(packageData?.safety_controls.length)],
    ["Replay Request Created", Boolean(readiness?.replay_request_created)],
    ["Replay Verified", Boolean(readiness?.replay_verified)]
  ] as const;
  const passed = checks.filter(([, isReady]) => isReady).length;

  return (
    <div className="rounded-lg border border-line bg-ink/55 p-4">
      <ProgressBar label="Audit Readiness" value={passed} max={checks.length} helper={`${passed} / ${checks.length} ready`} />
      <div className="mt-4 flex flex-wrap gap-2">
        {checks.map(([label, isReady]) => {
          return (
            <StatusBadge
              key={label}
              label={`${label}: ${isReady ? "YES" : "NO"}`}
              tone={isReady ? "available" : "neutral"}
            />
          );
        })}
      </div>
    </div>
  );
}
