import { Boxes, BrainCircuit, FileWarning, KeyRound, PlugZap, ShieldCheck, Siren, TerminalSquare } from "lucide-react";
import type { CoreHealthResponse, CoreSmokeRunResponse, IntegrationHealthResponse, RegistryStatus } from "../../lib/types";
import { formatCount, formatDecisionLabel } from "../../lib/formatters";
import { SectionCard } from "../common/SectionCard";
import { MetricCard } from "./MetricCard";

type OverviewDashboardProps = {
  coreHealth: CoreHealthResponse | null;
  registryStatus: RegistryStatus | null;
  integrationHealth: IntegrationHealthResponse | null;
  coreSmoke: CoreSmokeRunResponse | null;
};

export function OverviewDashboard({
  coreHealth,
  registryStatus,
  integrationHealth,
  coreSmoke
}: OverviewDashboardProps) {
  const registries = registryStatus ?? coreHealth?.registries ?? null;
  const metrics = [
    {
      label: "Agents Registered",
      value: formatCount(registries?.agents),
      helper: "Monitored runtime identities",
      icon: BrainCircuit
    },
    {
      label: "Tools Registered",
      value: formatCount(registries?.tools),
      helper: "Governed tool contracts",
      icon: TerminalSquare
    },
    {
      label: "Policies Active",
      value: formatCount(registries?.policies),
      helper: "Policy definitions loaded",
      icon: KeyRound
    },
    {
      label: "Controls Defined",
      value: formatCount(registries?.controls),
      helper: "Reusable guardrail controls",
      icon: ShieldCheck
    },
    {
      label: "Risk Types",
      value: formatCount(registries?.risk_taxonomy),
      helper: "Taxonomy-backed risk signals",
      icon: Siren
    },
    {
      label: "Failure Types",
      value: formatCount(registries?.failure_taxonomy),
      helper: "Reusable failure taxonomy",
      icon: FileWarning
    },
    {
      label: "Integration Modes",
      value: formatCount(integrationHealth?.supported_modes.length),
      helper: "Business adapter + tool guardrail",
      icon: PlugZap
    },
    {
      label: "Last Governance Decision",
      value: coreSmoke?.governance_decision ? formatDecisionLabel(coreSmoke.governance_decision) : "NOT RUN",
      helper: "Most recent core evaluation",
      icon: Boxes
    }
  ];

  return (
    <SectionCard id="overview" title="Overview" className="command-grid">
      <div className="mb-6 max-w-3xl">
        <p className="text-base leading-7 text-steel">
          A command center for recording tool attempts, evaluating governance policies, detecting risks,
          generating safety controls, and returning execution decisions for action-taking AI agents.
        </p>
      </div>
      <div className="grid gap-3 sm:grid-cols-2 xl:grid-cols-4">
        {metrics.map((metric) => (
          <MetricCard key={metric.label} {...metric} />
        ))}
      </div>
    </SectionCard>
  );
}
