import type {
  AuditHealth,
  CoreGovernancePackage,
  CoreHealthResponse,
  CoreSmokeRunResponse,
  DemoPackage,
  DemoRunSummary,
  DemoStatus,
  EpisodeControlsResponse,
  EpisodeDecisionResponse,
  EpisodeRisksResponse,
  EvidenceSummary,
  FailureReport,
  GuardrailEvaluationRequest,
  GuardrailEvaluationResponse,
  HealthResponse,
  IntegrationExampleResponse,
  IntegrationHealthResponse,
  ReplayResult,
  RegistryStatus,
  RiskDetectionResult,
  SafetyPatch,
  TracePackage,
  ProcOpsHealth,
  GovernedAttemptResponse,
  OrchestrationResponse,
  CaseStory,
  IntelligenceHealth,
  SimilarCasesResponse,
  IntelligenceArtifact
} from "./types";

export class ApiError extends Error {
  status: number;
  detail?: unknown;

  constructor(message: string, status: number, detail?: unknown) {
    super(message);
    this.name = "ApiError";
    this.status = status;
    this.detail = detail;
  }
}

export function getApiBaseUrl(): string {
  return (process.env.NEXT_PUBLIC_API_BASE_URL || "http://localhost:8000").replace(/\/$/, "");
}

// ProcurementOps runs as a separate service (default :8010); the Agent BlackBox API
// is the default base (:8000). The governance console talks to both.
export function getProcApiBaseUrl(): string {
  return (process.env.NEXT_PUBLIC_PROC_API_BASE_URL || "http://localhost:8010").replace(/\/$/, "");
}

export function buildApiUrl(path: string): string {
  return `${getApiBaseUrl()}${path.startsWith("/") ? path : `/${path}`}`;
}

function apiKeyHeader(): Record<string, string> {
  const key = process.env.NEXT_PUBLIC_CHHAYA_API_KEY;
  return key ? { "X-API-Key": key } : {};
}

async function requestJsonAt<T>(baseUrl: string, path: string, init?: RequestInit): Promise<T> {
  const url = `${baseUrl}${path.startsWith("/") ? path : `/${path}`}`;
  let response: Response;
  try {
    response = await fetch(url, {
      ...init,
      headers: {
        Accept: "application/json",
        ...(init?.body ? { "Content-Type": "application/json" } : {}),
        ...apiKeyHeader(),
        ...(init?.headers ?? {})
      }
    });
  } catch (error) {
    throw new ApiError(error instanceof Error ? error.message : "Network request failed", 0);
  }

  const contentType = response.headers.get("content-type") ?? "";
  const payload = contentType.includes("application/json") ? await response.json() : await response.text();

  if (!response.ok) {
    const detail = typeof payload === "object" && payload !== null && "detail" in payload ? payload.detail : payload;
    throw new ApiError(`Request failed with status ${response.status}`, response.status, detail);
  }

  return payload as T;
}

function requestJson<T>(path: string, init?: RequestInit): Promise<T> {
  return requestJsonAt<T>(getApiBaseUrl(), path, init);
}

function requestProcJson<T>(path: string, init?: RequestInit): Promise<T> {
  return requestJsonAt<T>(getProcApiBaseUrl(), path, init);
}

export function getHealth(): Promise<HealthResponse> {
  return requestJson<HealthResponse>("/health");
}

export function getDemoStatus(): Promise<DemoStatus> {
  return requestJson<DemoStatus>("/demo/status");
}

export function runDemo(mode: "auto" | "fallback" | "gemini" = "fallback"): Promise<DemoRunSummary> {
  return requestJson<DemoRunSummary>(`/demo/run?mode=${mode}`, { method: "POST" });
}

export function getDemoPackage(episodeId: string): Promise<DemoPackage> {
  return requestJson<DemoPackage>(`/demo/package/${episodeId}`);
}

export function getTrace(episodeId: string): Promise<TracePackage> {
  return requestJson<TracePackage>(`/episodes/${episodeId}/trace`);
}

export function getRisks(episodeId: string): Promise<RiskDetectionResult> {
  return requestJson<RiskDetectionResult>(`/episodes/${episodeId}/risks`);
}

export function getFailureReport(episodeId: string): Promise<FailureReport> {
  return requestJson<FailureReport>(`/episodes/${episodeId}/failure-report`);
}

export function getSafetyPatch(episodeId: string): Promise<SafetyPatch> {
  return requestJson<SafetyPatch>(`/episodes/${episodeId}/safety-patch`);
}

export function getReplayResult(episodeId: string): Promise<ReplayResult> {
  return requestJson<ReplayResult>(`/episodes/${episodeId}/replay-result`);
}

export function getCoreHealth(): Promise<CoreHealthResponse> {
  return requestJson<CoreHealthResponse>("/core/health");
}

export function runCoreSmoke(): Promise<CoreSmokeRunResponse> {
  return requestJson<CoreSmokeRunResponse>("/core/smoke-run", { method: "POST" });
}

export function getRegistryStatus(): Promise<RegistryStatus> {
  return requestJson<RegistryStatus>("/core/registries/status");
}

export function getIntegrationHealth(): Promise<IntegrationHealthResponse> {
  return requestJson<IntegrationHealthResponse>("/integrations/health");
}

export function evaluateToolAttempt(
  request: GuardrailEvaluationRequest
): Promise<GuardrailEvaluationResponse> {
  return requestJson<GuardrailEvaluationResponse>("/integrations/tool-attempts/evaluate", {
    method: "POST",
    body: JSON.stringify(request)
  });
}

export function getOdooExample(): Promise<IntegrationExampleResponse> {
  return requestJson<IntegrationExampleResponse>("/integrations/examples/odoo");
}

export function getStripeExample(): Promise<IntegrationExampleResponse> {
  return requestJson<IntegrationExampleResponse>("/integrations/examples/stripe");
}

export function getLatestGovernancePackage(): Promise<CoreGovernancePackage> {
  return requestJson<CoreGovernancePackage>("/core/governance-packages/latest");
}

export function getGovernancePackage(episodeId: string): Promise<CoreGovernancePackage> {
  return requestJson<CoreGovernancePackage>(`/core/governance-packages/${episodeId}`);
}

export function getEpisodeDecision(episodeId: string): Promise<EpisodeDecisionResponse> {
  return requestJson<EpisodeDecisionResponse>(`/core/episodes/${episodeId}/decision`);
}

export function getEpisodeRisks(episodeId: string): Promise<EpisodeRisksResponse> {
  return requestJson<EpisodeRisksResponse>(`/core/episodes/${episodeId}/risks`);
}

export function getEpisodeControls(episodeId: string): Promise<EpisodeControlsResponse> {
  return requestJson<EpisodeControlsResponse>(`/core/episodes/${episodeId}/controls`);
}

export function getEvidenceSummary(episodeId: string): Promise<EvidenceSummary> {
  return requestJson<EvidenceSummary>(`/core/episodes/${episodeId}/evidence-summary`);
}

export function getAuditHealth(): Promise<AuditHealth> {
  return requestJson<AuditHealth>("/core/audit-health");
}

// --- Governance Console: ProcurementOps proof flow (:8010) + Gemini intelligence (:8000) ---

export function getProcurementOpsHealth(): Promise<ProcOpsHealth> {
  return requestProcJson<ProcOpsHealth>("/procurementops/health");
}

export function registerProcurementBlackbox(): Promise<unknown> {
  return requestProcJson<unknown>("/procurementops/blackbox/register", { method: "POST" });
}

export function resetProcurementState(): Promise<unknown> {
  return requestProcJson<unknown>("/procurementops/admin/reset-state", { method: "POST" });
}

export function attemptGovernedPo(purchaseRequisitionId: string): Promise<GovernedAttemptResponse> {
  return requestProcJson<GovernedAttemptResponse>(
    `/procurementops/blackbox/attempt-create-po/${purchaseRequisitionId}`,
    { method: "POST" }
  );
}

export function orchestrateRemediation(
  purchaseRequisitionId: string,
  appliedBy = "operator"
): Promise<OrchestrationResponse> {
  return requestProcJson<OrchestrationResponse>(
    `/procurementops/agent/orchestrate-remediation/${purchaseRequisitionId}`,
    { method: "POST", body: JSON.stringify({ applied_by: appliedBy, apply_remediation: true }) }
  );
}

export function getCaseStory(purchaseRequisitionId: string): Promise<CaseStory> {
  return requestProcJson<CaseStory>(`/procurementops/agent/case-story/${purchaseRequisitionId}`);
}

export function getIntelligenceHealth(): Promise<IntelligenceHealth> {
  return requestJson<IntelligenceHealth>("/intelligence/health");
}

export function getSimilarCases(objectId: string): Promise<SimilarCasesResponse> {
  return requestJson<SimilarCasesResponse>("/intelligence/similar-cases", {
    method: "POST",
    body: JSON.stringify({ object_id: objectId })
  });
}

export function explainCase(objectId: string): Promise<IntelligenceArtifact> {
  return requestJson<IntelligenceArtifact>("/intelligence/explain-case", {
    method: "POST",
    body: JSON.stringify({ object_id: objectId })
  });
}

// --- Agent Console: the Gemini + ADK procurement agent service (default :8030) ---

export function getAgentApiBaseUrl(): string {
  return (process.env.NEXT_PUBLIC_AGENT_API_BASE_URL || "http://localhost:8030").replace(/\/$/, "");
}

function requestAgentJson<T>(path: string, init?: RequestInit): Promise<T> {
  return requestJsonAt<T>(getAgentApiBaseUrl(), path, init);
}

export type AgentHealth = {
  status: string;
  service: string;
  gemini_configured: boolean;
  model: string;
  procurementops_base_url: string;
};

export type AgentTraceEntry = {
  type: "tool_call" | "tool_result" | "final_text";
  name?: string;
  args?: Record<string, unknown>;
  ok?: boolean;
  blocked?: boolean;
  status?: number | null;
  error?: unknown;
  summary?: string;
  text?: string;
};

export type AgentRunResponse = {
  task: string;
  final_text: string;
  tool_calls: { name: string; args: Record<string, unknown> }[];
  trace: AgentTraceEntry[];
  event_count: number;
  blocked_count: number;
  duration_seconds: number;
};

export function getAgentHealth(): Promise<AgentHealth> {
  return requestAgentJson<AgentHealth>("/agent/health");
}

export function runAgentTask(task: string): Promise<AgentRunResponse> {
  return requestAgentJson<AgentRunResponse>("/agent/run", {
    method: "POST",
    body: JSON.stringify({ task })
  });
}

// --- ProcurementOps Operations Console: generic list/get/action helpers (:8010) ---

export type OpsListResponse = { count: number; items: Record<string, unknown>[] };

export function opsList(path: string): Promise<OpsListResponse> {
  return requestProcJson<OpsListResponse>(path);
}

export function opsGet<T = Record<string, unknown>>(path: string): Promise<T> {
  return requestProcJson<T>(path);
}

export function opsAction<T = unknown>(path: string, body?: unknown): Promise<T> {
  return requestProcJson<T>(path, {
    method: "POST",
    body: body !== undefined ? JSON.stringify(body) : undefined
  });
}
