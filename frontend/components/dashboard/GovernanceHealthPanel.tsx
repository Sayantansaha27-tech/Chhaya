import { CheckCircle2, CircleDashed } from "lucide-react";
import type { CoreHealthResponse, IntegrationHealthResponse } from "../../lib/types";
import { ProgressBar } from "../common/ProgressBar";
import { SectionCard } from "../common/SectionCard";
import { StatusBadge } from "../common/StatusBadge";

type GovernanceHealthPanelProps = {
  coreHealth: CoreHealthResponse | null;
  integrationHealth: IntegrationHealthResponse | null;
};

export function GovernanceHealthPanel({ coreHealth, integrationHealth }: GovernanceHealthPanelProps) {
  const rows = [
    ["Core Runtime", coreHealth ? "Available" : "Unavailable", Boolean(coreHealth)],
    ["Registries", coreHealth?.registries ? "Loaded" : "Not loaded", Boolean(coreHealth?.registries)],
    ["Policy Engine", coreHealth ? "Evaluating" : "Unavailable", Boolean(coreHealth)],
    ["Guardrail API", integrationHealth ? "Available" : "Unavailable", Boolean(integrationHealth)],
    ["Legacy Demo", "Not Core", true]
  ] as const;

  return (
    <SectionCard title="Governance Health">
      <div className="space-y-3">
        {rows.map(([label, value, ok]) => (
          <div key={label} className="flex items-center justify-between gap-4 rounded-md border border-line bg-ink/45 px-3 py-2.5">
            <div className="flex items-center gap-2">
              {ok ? (
                <CheckCircle2 className="h-4 w-4 text-signal" aria-hidden="true" />
              ) : (
                <CircleDashed className="h-4 w-4 text-steel" aria-hidden="true" />
              )}
              <span className="text-sm text-frost">{label}</span>
            </div>
            <StatusBadge label={value} tone={ok ? "available" : "offline"} />
          </div>
        ))}
      </div>

      <div className="mt-6 space-y-4">
        <ProgressBar label="Core Foundation" value={100} />
        <ProgressBar label="Governance Layer" value={100} />
        <ProgressBar label="Integration SDK" value={integrationHealth ? 100 : 0} />
        <ProgressBar label="Business Systems" value={0} />
        <ProgressBar label="Deployment" value={0} />
      </div>
    </SectionCard>
  );
}
