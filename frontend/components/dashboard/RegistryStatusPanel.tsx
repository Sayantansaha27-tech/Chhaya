import type { RegistryStatus } from "../../lib/types";
import { formatSnakeCaseLabel } from "../../lib/formatters";
import { ProgressBar } from "../common/ProgressBar";
import { SectionCard } from "../common/SectionCard";

type RegistryStatusPanelProps = {
  registryStatus: RegistryStatus | null;
};

type RegistryCountKey = "agents" | "tools" | "policies" | "controls" | "risk_taxonomy" | "failure_taxonomy";

const registryLabels: RegistryCountKey[] = [
  "agents",
  "tools",
  "policies",
  "controls",
  "risk_taxonomy",
  "failure_taxonomy"
];

export function RegistryStatusPanel({ registryStatus }: RegistryStatusPanelProps) {
  return (
    <SectionCard id="registries" title="Registry Status">
      <div className="grid gap-4 md:grid-cols-2">
        {registryLabels.map((key) => {
          const value = registryStatus?.[key] ?? 0;
          const max = key === "controls" || key.includes("taxonomy") ? 8 : 1;
          return (
            <ProgressBar
              key={key}
              label={formatSnakeCaseLabel(key)}
              value={value}
              max={max}
              helper={`${value} loaded`}
            />
          );
        })}
      </div>
      {registryStatus?.source_type ? (
        <p className="mt-4 text-xs text-slate-400">
          Source: {registryStatus.source_type}
          {registryStatus.schema_version ? ` · ${registryStatus.schema_version}` : ""}
        </p>
      ) : null}
    </SectionCard>
  );
}
