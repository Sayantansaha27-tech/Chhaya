"use client";

import { useCallback, useEffect, useMemo, useState } from "react";
import {
  evaluateToolAttempt,
  getAuditHealth,
  getCoreHealth,
  getEvidenceSummary,
  getGovernancePackage,
  getIntegrationHealth,
  getLatestGovernancePackage,
  getOdooExample,
  getRegistryStatus,
  getStripeExample,
  runCoreSmoke,
  type ApiError
} from "../lib/api";
import type {
  AuditHealth,
  ContextSnapshot,
  CoreGovernancePackage,
  CoreHealthResponse,
  CoreSmokeRunResponse,
  EvidenceSummary,
  GenericToolAttempt,
  GuardrailEvaluationRequest,
  GuardrailEvaluationResponse,
  IntegrationExampleResponse,
  IntegrationHealthResponse,
  RegistryStatus
} from "../lib/types";
import { ActionAttemptDetailDrawer } from "./attempts/ActionAttemptDetailDrawer";
import { ActionAttemptsPanel } from "./attempts/ActionAttemptsPanel";
import { AuditPackagePanel } from "./audit/AuditPackagePanel";
import { ErrorState } from "./common/ErrorState";
import { LoadingState } from "./common/LoadingState";
import { SafetyControlsPanel } from "./controls/SafetyControlsPanel";
import { GovernanceHealthPanel } from "./dashboard/GovernanceHealthPanel";
import { OverviewDashboard } from "./dashboard/OverviewDashboard";
import { RegistryStatusPanel } from "./dashboard/RegistryStatusPanel";
import { GovernanceDecisionPanel } from "./decisions/GovernanceDecisionPanel";
import { IntegrationModesPanel } from "./integrations/IntegrationModesPanel";
import { CommandCenterAppShell } from "./layout/CommandCenterAppShell";
import { RiskSignalsPanel } from "./risks/RiskSignalsPanel";

export function AppShell() {
  const [coreHealth, setCoreHealth] = useState<CoreHealthResponse | null>(null);
  const [registryStatus, setRegistryStatus] = useState<RegistryStatus | null>(null);
  const [integrationHealth, setIntegrationHealth] = useState<IntegrationHealthResponse | null>(null);
  const [odooExample, setOdooExample] = useState<IntegrationExampleResponse | null>(null);
  const [stripeExample, setStripeExample] = useState<IntegrationExampleResponse | null>(null);
  const [coreSmoke, setCoreSmoke] = useState<CoreSmokeRunResponse | null>(null);
  const [guardrailRequest, setGuardrailRequest] = useState<GuardrailEvaluationRequest | null>(null);
  const [guardrailResponse, setGuardrailResponse] = useState<GuardrailEvaluationResponse | null>(null);
  const [governancePackage, setGovernancePackage] = useState<CoreGovernancePackage | null>(null);
  const [evidenceSummary, setEvidenceSummary] = useState<EvidenceSummary | null>(null);
  const [auditHealth, setAuditHealth] = useState<AuditHealth | null>(null);
  const [packageError, setPackageError] = useState<string | null>(null);
  const [isBooting, setIsBooting] = useState(true);
  const [isRunningCore, setIsRunningCore] = useState(false);
  const [isEvaluatingExample, setIsEvaluatingExample] = useState(false);
  const [drawerOpen, setDrawerOpen] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const loadPackageForEpisode = useCallback(async (episodeId: string) => {
    setPackageError(null);
    const [packageData, evidence] = await Promise.all([
      getGovernancePackage(episodeId),
      getEvidenceSummary(episodeId)
    ]);
    setGovernancePackage(packageData);
    setEvidenceSummary(evidence);
    return packageData;
  }, []);

  const loadLatestPackage = useCallback(async () => {
    setPackageError(null);
    try {
      const latest = await getLatestGovernancePackage();
      setGovernancePackage(latest);
      setEvidenceSummary(await getEvidenceSummary(latest.episode.episode_id));
    } catch (err) {
      const apiError = err as ApiError;
      if (apiError.status === 404) {
        setGovernancePackage(null);
        setEvidenceSummary(null);
        setPackageError("No governance package found yet. Run a governance evaluation to generate an audit-ready evidence package.");
        return;
      }
      throw err;
    }
  }, []);

  const refreshAuditHealth = useCallback(async () => {
    setAuditHealth(await getAuditHealth());
  }, []);

  const boot = useCallback(async () => {
    setIsBooting(true);
    setError(null);
    try {
      const [core, registries, integration, odoo, stripe, audit] = await Promise.all([
        getCoreHealth(),
        getRegistryStatus(),
        getIntegrationHealth(),
        getOdooExample(),
        getStripeExample(),
        getAuditHealth()
      ]);
      setCoreHealth(core);
      setRegistryStatus(registries);
      setIntegrationHealth(integration);
      setOdooExample(odoo);
      setStripeExample(stripe);
      setAuditHealth(audit);
      await loadLatestPackage();
    } catch (err) {
      setError(buildErrorMessage(err));
    } finally {
      setIsBooting(false);
    }
  }, [loadLatestPackage]);

  useEffect(() => {
    void boot();
  }, [boot]);

  const handleRunCore = async () => {
    setIsRunningCore(true);
    setError(null);
    try {
      const summary = await runCoreSmoke();
      setCoreSmoke(summary);
      setGuardrailRequest(null);
      setGuardrailResponse(null);
      await loadPackageForEpisode(summary.episode_id);
      await refreshAuditHealth();
    } catch (err) {
      setError(buildErrorMessage(err));
    } finally {
      setIsRunningCore(false);
    }
  };

  const handleEvaluateExample = async () => {
    if (!stripeExample?.request) {
      setError("Stripe-style example payload is not loaded yet.");
      return;
    }
    setIsEvaluatingExample(true);
    setError(null);
    try {
      setGuardrailRequest(stripeExample.request);
      const response = await evaluateToolAttempt(stripeExample.request);
      setGuardrailResponse(response);
      await loadPackageForEpisode(response.episode_id);
      await refreshAuditHealth();
    } catch (err) {
      setError(buildErrorMessage(err));
    } finally {
      setIsEvaluatingExample(false);
    }
  };

  const activeAttempt: GenericToolAttempt | null = useMemo(() => {
    return guardrailRequest?.tool_attempt ?? governancePackage?.tool_attempts[0] ?? null;
  }, [governancePackage, guardrailRequest]);

  const activeContext: ContextSnapshot | null = useMemo(() => {
    return guardrailRequest?.context_snapshot ?? governancePackage?.context_snapshots[0] ?? null;
  }, [governancePackage, guardrailRequest]);

  const riskSignals = governancePackage?.risk_signals ?? guardrailResponse?.risk_signals ?? [];
  const safetyControls = governancePackage?.safety_controls ?? guardrailResponse?.safety_controls ?? [];

  return (
    <CommandCenterAppShell
      coreAvailable={Boolean(coreHealth)}
      integrationAvailable={Boolean(integrationHealth)}
    >
      <div className="space-y-6">
        {error ? <ErrorState message={error} onRetry={boot} /> : null}
        {isBooting ? <LoadingState label="Loading core runtime, registries, and integration SDK status..." /> : null}

        <OverviewDashboard
          coreHealth={coreHealth}
          registryStatus={registryStatus}
          integrationHealth={integrationHealth}
          coreSmoke={coreSmoke}
        />

        <div className="grid gap-6 xl:grid-cols-[0.9fr_1.1fr]">
          <GovernanceHealthPanel coreHealth={coreHealth} integrationHealth={integrationHealth} />
          <RegistryStatusPanel registryStatus={registryStatus ?? coreHealth?.registries ?? null} />
        </div>

        <ActionAttemptsPanel
          attempt={activeAttempt}
          response={guardrailResponse}
          coreSmoke={coreSmoke}
          evidenceSummary={evidenceSummary}
          stripeExample={stripeExample}
          isRunningCore={isRunningCore}
          isEvaluatingExample={isEvaluatingExample}
          onRunCore={handleRunCore}
          onEvaluateExample={handleEvaluateExample}
          onOpenDetail={() => setDrawerOpen(true)}
        />

        <GovernanceDecisionPanel response={guardrailResponse} coreSmoke={coreSmoke} evidenceSummary={evidenceSummary} />
        <RiskSignalsPanel riskSignals={riskSignals} />
        <SafetyControlsPanel controls={safetyControls} />
        <IntegrationModesPanel
          integrationHealth={integrationHealth}
          odooExample={odooExample}
          stripeExample={stripeExample}
        />
        <AuditPackagePanel
          registryStatus={registryStatus ?? coreHealth?.registries ?? null}
          coreSmoke={coreSmoke}
          guardrailRequest={guardrailRequest}
          guardrailResponse={guardrailResponse}
          governancePackage={governancePackage}
          evidenceSummary={evidenceSummary}
          auditHealth={auditHealth}
          packageError={packageError}
          onReloadLatest={() => {
            void loadLatestPackage();
            void refreshAuditHealth();
          }}
        />
      </div>

      <ActionAttemptDetailDrawer
        open={drawerOpen}
        attempt={activeAttempt}
        contextSnapshot={activeContext}
        response={guardrailResponse}
        packageData={governancePackage}
        evidenceSummary={evidenceSummary}
        onClose={() => setDrawerOpen(false)}
      />
    </CommandCenterAppShell>
  );
}

function buildErrorMessage(error: unknown): string {
  const apiError = error as ApiError;
  if (apiError?.detail) {
    if (typeof apiError.detail === "string") {
      return apiError.detail;
    }
    return JSON.stringify(apiError.detail);
  }
  if (error instanceof Error) {
    return error.message;
  }
  return "Unexpected frontend error.";
}
