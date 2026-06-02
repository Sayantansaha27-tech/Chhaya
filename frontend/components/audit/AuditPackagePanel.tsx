import type {
  AuditHealth,
  CoreGovernancePackage,
  CoreSmokeRunResponse,
  EvidenceSummary,
  GuardrailEvaluationRequest,
  GuardrailEvaluationResponse,
  RegistryStatus
} from "../../lib/types";
import { SectionCard } from "../common/SectionCard";
import { AuditReadinessBar } from "./AuditReadinessBar";
import { EvidenceSummaryPanel } from "./EvidenceSummaryPanel";
import { EvidenceTimeline } from "./EvidenceTimeline";
import { GovernancePackagePanel } from "./GovernancePackagePanel";

type AuditPackagePanelProps = {
  registryStatus: RegistryStatus | null;
  coreSmoke: CoreSmokeRunResponse | null;
  guardrailRequest: GuardrailEvaluationRequest | null;
  guardrailResponse: GuardrailEvaluationResponse | null;
  governancePackage: CoreGovernancePackage | null;
  evidenceSummary: EvidenceSummary | null;
  auditHealth: AuditHealth | null;
  packageError: string | null;
  onReloadLatest: () => void;
};

export function AuditPackagePanel({
  registryStatus,
  coreSmoke,
  guardrailRequest,
  guardrailResponse,
  governancePackage,
  evidenceSummary,
  auditHealth,
  packageError,
  onReloadLatest
}: AuditPackagePanelProps) {
  return (
    <SectionCard
      id="audit"
      title="Audit Package"
      action={
        <button
          type="button"
          onClick={onReloadLatest}
          className="rounded-md border border-line px-3 py-2 text-sm font-semibold text-frost transition hover:bg-white/8"
        >
          Reload Latest Package
        </button>
      }
    >
      <div className="space-y-4">
        <GovernancePackagePanel
          packageData={governancePackage}
          evidenceSummary={evidenceSummary}
          auditHealth={auditHealth}
          packageError={packageError}
        />
        <EvidenceSummaryPanel summary={evidenceSummary} />
        <div className="grid gap-4 xl:grid-cols-[0.8fr_1.2fr]">
          <AuditReadinessBar readiness={evidenceSummary?.audit_readiness ?? null} packageData={governancePackage} />
          <EvidenceTimeline packageData={governancePackage} summary={evidenceSummary} />
        </div>
        <details className="rounded-lg border border-line bg-ink/70">
          <summary className="cursor-pointer px-4 py-3 text-sm font-semibold text-frost">Frontend Audit Fetch State</summary>
          <pre className="max-h-[320px] overflow-auto border-t border-line p-4 font-mono text-xs leading-relaxed text-steel scrollbar-thin">
            {JSON.stringify(
              {
                core_smoke_summary: coreSmoke,
                latest_guardrail_request: guardrailRequest,
                latest_guardrail_response: guardrailResponse,
                registry_status: registryStatus,
                audit_health: auditHealth,
                package_error: packageError
              },
              null,
              2
            )}
          </pre>
        </details>
      </div>
    </SectionCard>
  );
}
