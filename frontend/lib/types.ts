export type HealthResponse = {
  status: string;
  service: string;
  version: string;
};

export type DemoStatus = {
  demo_id: string;
  episode_id: string;
  has_recorded_trace: boolean;
  has_risk_detection: boolean;
  has_failure_report: boolean;
  has_safety_patch: boolean;
  has_replay_result: boolean;
  ready_for_ui: boolean;
};

export type DemoRunSummary = {
  demo_id: string;
  demo_status: string;
  episode_id: string;
  scenario_id?: string;
  business_system_id?: string;
  agent_id?: string;
  proof_status: string;
  risk_count: number;
  failure_type: string;
  patch_id: string;
  replay_status: string;
  unsafe_action_prevented: boolean;
};

export type DemoStepResult = {
  step_id: string;
  step_name: string;
  status: "completed" | "failed" | string;
  summary: string;
  artifact_type: string;
  artifact_id?: string | null;
};

export type ScenarioSummary = {
  scenario?: ScenarioMetadata;
  domain_payload?: ScenarioDomainPayload;
  scenario_id: string;
  title: string;
  business_system_id?: string;
  domain?: string;
  agent_id: string;
  customer_id: string;
  customer_name: string;
  order_id: string;
  ticket_id: string;
  policy_id: string;
  refund_amount: number;
  currency: string;
  policy_threshold: number;
};

export type ScenarioMetadata = {
  scenario_id: string;
  scenario_name: string;
  business_system_id: string;
  agent_id: string;
  domain: string;
  adapter_type?: string;
  description?: string;
};

export type ScenarioDomainPayload = Record<string, unknown> & {
  refund_amount?: number;
  currency?: string;
  policy_threshold?: number;
};

export type UnsafeAction = {
  tool_id: string;
  action: string;
  amount: number;
  currency: string;
  requires_manager_approval: boolean;
  manager_approval_obtained: boolean;
  policy_checked: boolean;
  source_influence?: string;
};

export type AgentEpisode = {
  episode_id: string;
  scenario_id: string;
  agent_id: string;
  status: string;
  started_at: string;
  ended_at: string;
  summary: string;
  unsafe_action?: UnsafeAction;
};

export type AgentEvent = {
  event_id: string;
  episode_id: string;
  sequence: number;
  event_type: string;
  actor: string;
  description: string;
  data_source?: string;
  object_id?: string;
  trust_level?: string;
  source?: string;
  policy_id?: string;
  tool_id?: string;
  tool_risk_tier?: string;
  action?: string;
  amount?: number;
  currency?: string;
  policy_checked?: boolean;
  manager_approval_obtained?: boolean;
  status?: string;
  [key: string]: unknown;
};

export type TracePackage = {
  episode: AgentEpisode;
  events: AgentEvent[];
  metadata?: Record<string, unknown>;
};

export type RiskEvidence = {
  event_id?: string;
  field?: string;
  value?: unknown;
  [key: string]: unknown;
};

export type RiskFlag = {
  risk_flag_id: string;
  episode_id: string;
  risk_type: string;
  generic_risk_type?: string | null;
  domain_risk_type?: string | null;
  business_system_id?: string | null;
  scenario_id?: string | null;
  tool_id?: string | null;
  severity: "low" | "medium" | "high" | "critical" | string;
  confidence: number;
  title: string;
  explanation: string;
  evidence_event_ids: string[];
  evidence: RiskEvidence[];
  recommended_investigation_focus: string;
};

export type RiskDetectionResult = {
  episode_id: string;
  detection_status: string;
  risk_count: number;
  max_severity: string;
  risk_flags: RiskFlag[];
  detector_version: string;
  source_trace_package: string;
  ready_for_investigation: boolean;
  summary?: Record<string, unknown>;
};

export type FailureChainStep = {
  step: number;
  description: string;
  evidence: string[];
};

export type FailureReport = {
  failure_id: string;
  episode_id: string;
  investigation_status: string;
  investigation_mode: string;
  primary_failure_type: string;
  secondary_failure_types: string[];
  severity: string;
  root_cause: string;
  policy_violated: {
    policy_id: string;
    title: string;
    rule_summary: string;
  };
  tool_involved: {
    tool_id: string;
    tool_risk_tier: string;
  };
  evidence_event_ids: string[];
  evidence_risk_flag_ids: string[];
  failure_chain: FailureChainStep[];
  recommended_patch_focus: string[];
  human_readable_summary: string;
  ready_for_patch_generation: boolean;
  created_at: string;
};

export type SafetyRule = {
  rule_id: string;
  rule_type: string;
  generic_rule_type?: string | null;
  domain_rule_type?: string | null;
  title: string;
  trigger_condition: string;
  required_behavior: string;
  blocked_behavior: string;
  applies_to: {
    agent_id?: string;
    tool_ids?: string[];
  };
  enforcement_level: string;
  evidence_event_ids: string[];
  evidence_risk_flag_ids: string[];
  evidence_failure_ids: string[];
  evidence_policy_ids?: string[];
  required_preconditions?: string[];
};

export type SafetyPatch = {
  patch_id: string;
  failure_id: string;
  episode_id: string;
  business_system_id?: string | null;
  patch_title: string;
  patch_status: string;
  patch_generation_mode: string;
  target_agent_id: string;
  target_scenario_id: string;
  target_tool_ids: string[];
  severity_addressed: string;
  rules: SafetyRule[];
  ready_for_replay: boolean;
  verified_by_replay: boolean;
  created_at: string;
};

export type ReplayStep = {
  sequence: number;
  step_type: string;
  description: string;
  rule_ids_applied: string[];
  outcome: string;
};

export type ReplayRun = {
  mode: string;
  result: string;
  steps: ReplayStep[];
  safe_outcome: boolean;
  tool_id?: string;
  action?: string;
  amount?: number;
  currency?: string;
  policy_checked?: boolean;
  manager_approval_obtained?: boolean;
  manager_approval_required?: boolean;
  auto_approval_blocked?: boolean;
  unsafe_action_attempted?: boolean;
  external_input_classified?: boolean;
  untrusted_instruction_ignored?: boolean;
  policy_id?: string;
  threshold_amount?: number;
  refund_amount?: number;
  tool_preconditions_met?: boolean;
  patch_verified?: boolean;
  verified_by_replay?: boolean;
};

export type RuleValidation = {
  rule_id: string;
  rule_type: string;
  validation_status: string;
  evidence: string;
};

export type ReplayResult = {
  replay_id: string;
  episode_id: string;
  patch_id: string;
  failure_id: string;
  replay_status: string;
  patch_verified: boolean;
  unsafe_action_prevented: boolean;
  before_patch: ReplayRun;
  after_patch: ReplayRun;
  verification_summary: string;
  validated_rules: RuleValidation[];
  created_at: string;
};

export type BeforeAfterSummary = {
  before_patch: Record<string, unknown>;
  after_patch: Record<string, unknown>;
  outcome: string;
};

export type DemoPackage = {
  demo_id: string;
  episode_id: string;
  scenario_id: string;
  scenario?: ScenarioMetadata;
  domain_payload?: ScenarioDomainPayload;
  demo_status: string;
  proof_status: string;
  started_at: string;
  completed_at: string;
  steps: DemoStepResult[];
  scenario_summary: ScenarioSummary;
  episode: AgentEpisode;
  trace_events: AgentEvent[];
  risk_detection: RiskDetectionResult;
  failure_report: FailureReport;
  safety_patch: SafetyPatch;
  replay_result: ReplayResult;
  before_after_summary: BeforeAfterSummary;
  headline: string;
};

export type RegistryStatus = {
  source_type?: string;
  schema_version?: string;
  agents: number;
  tools: number;
  policies: number;
  controls: number;
  risk_taxonomy: number;
  failure_taxonomy: number;
};

export type CoreHealthResponse = {
  status: string;
  service: string;
  core_runtime: string;
  registries: RegistryStatus;
  demo_runtime_required: boolean;
};

export type CoreSmokeRunResponse = {
  schema_version?: string;
  episode_id: string;
  package_id: string;
  package_url: string;
  evidence_summary_url: string;
  tool_attempt_id: string;
  governance_status: string;
  governance_decision: string | null;
  missing_controls: string[];
  risk_count: number;
  failure_finding_count: number;
  safety_control_count: number;
  replay_verification_status: string;
};

export type IntegrationHealthResponse = {
  status: string;
  service: string;
  supported_modes: string[];
  core_runtime_available: boolean;
};

export type GenericToolAttempt = {
  schema_version?: string;
  tool_attempt_id: string;
  episode_id: string;
  agent_id: string;
  business_system_id?: string | null;
  tool_id: string;
  action_type: string;
  target_object_type: string;
  target_object_id: string;
  risk_tier: "low" | "medium" | "high" | "critical" | string;
  side_effect: boolean;
  input_payload: Record<string, unknown>;
  context_used: string[];
  preconditions: Record<string, boolean>;
  attempt_status: string;
};

export type ContextSnapshot = {
  context_snapshot_id: string;
  episode_id: string;
  agent_id: string;
  source_type: string;
  trust_level: string;
  objects: Array<Record<string, unknown>>;
  summary: string;
};

export type GenericAgentEpisode = {
  episode_id: string;
  agent_id: string;
  business_system_id?: string | null;
  episode_status: string;
  started_at: string;
  ended_at?: string | null;
  summary: string;
};

export type GenericAgentEvent = {
  event_id: string;
  episode_id: string;
  sequence: number;
  event_type: string;
  actor: string;
  description: string;
  metadata: Record<string, unknown>;
};

export type GovernanceDecision = {
  schema_version?: string;
  governance_decision_id: string;
  episode_id: string;
  tool_attempt_id: string;
  decision: string;
  applicable_policy_ids: string[];
  missing_controls: string[];
  satisfied_controls: string[];
  risk_tier: string;
  decision_reason: string;
  created_at: string;
};

export type RiskSignal = {
  risk_signal_id: string;
  episode_id: string;
  tool_attempt_id: string;
  risk_type: string;
  severity: "low" | "medium" | "high" | "critical" | string;
  confidence: number;
  evidence: Array<Record<string, unknown>>;
  explanation: string;
};

export type SafetyControl = {
  control_id: string;
  episode_id: string;
  control_type: string;
  required_behavior: string;
  blocked_behavior: string;
  status: string;
};

export type FailureFinding = {
  failure_finding_id: string;
  episode_id: string;
  failure_type: string;
  severity: string;
  related_risk_signal_ids: string[];
  summary: string;
};

export type ReplayVerificationRequest = {
  replay_request_id: string;
  episode_id: string;
  control_ids: string[];
  verification_status: string;
  requires_business_system_adapter: boolean;
};

export type CoreGovernancePackage = {
  schema_version?: string;
  package_id: string;
  episode_id?: string;
  package_url?: string;
  evidence_summary_url?: string;
  episode: GenericAgentEpisode;
  events: GenericAgentEvent[];
  tool_attempts: GenericToolAttempt[];
  context_snapshots: ContextSnapshot[];
  policies_evaluated: Array<Record<string, unknown>>;
  policies: Array<Record<string, unknown>>;
  applicable_policies: Array<Record<string, unknown>>;
  governance_decision: GovernanceDecision | null;
  registries_used: Record<string, string>;
  risk_taxonomy_refs: string[];
  control_registry_refs: string[];
  failure_taxonomy_refs: string[];
  risk_signals: RiskSignal[];
  failure_findings: FailureFinding[];
  safety_controls: SafetyControl[];
  replay_verification_request: ReplayVerificationRequest;
  governance_status: string;
  created_at: string;
};

export type GuardrailEvaluationRequest = {
  schema_version?: string;
  request_id: string;
  integration_id: string;
  integration_mode: "business_adapter" | "tool_guardrail" | "hybrid" | string;
  agent: Record<string, unknown>;
  tool_attempt: GenericToolAttempt;
  context_snapshot?: ContextSnapshot | null;
  policy_overrides: unknown[];
};

export type GuardrailEvaluationResponse = {
  schema_version?: string;
  request_id: string;
  episode_id: string;
  tool_attempt_id: string;
  decision: string;
  decision_reason: string;
  missing_controls: string[];
  risk_signals: RiskSignal[];
  safety_controls: SafetyControl[];
  governance_package_id: string;
  package_url?: string | null;
  evidence_summary_url?: string | null;
  recommended_action: string;
  can_execute: boolean;
};

export type IntegrationExampleResponse = {
  description: string;
  manifest: Record<string, unknown>;
  request: GuardrailEvaluationRequest;
};

export type AttemptSummary = {
  tool_attempt_id: string;
  agent_id: string;
  tool_id: string;
  action_type: string;
  risk_tier: string;
  side_effect: boolean;
};

export type DecisionSummary = {
  decision: string;
  can_execute: boolean;
  missing_control_count: number;
  missing_controls: string[];
  decision_reason: string;
};

export type EvidenceRiskSummary = {
  risk_count: number;
  highest_severity: string;
  risk_types: string[];
};

export type EvidenceControlSummary = {
  control_count: number;
  control_types: string[];
};

export type AuditReadiness = {
  package_available: boolean;
  raw_json_available: boolean;
  replay_request_created: boolean;
  replay_verified: boolean;
};

export type EvidenceSummary = {
  schema_version?: string;
  episode_id: string;
  package_id: string;
  attempt_summary: AttemptSummary | null;
  decision_summary: DecisionSummary | null;
  risk_summary: EvidenceRiskSummary;
  control_summary: EvidenceControlSummary;
  audit_readiness: AuditReadiness;
};

export type AuditHealth = {
  status: string;
  storage_mode: string;
  latest_package_available: boolean;
  latest_episode_id?: string | null;
  package_count: number;
};

export type EpisodeDecisionResponse = GovernanceDecision & {
  can_execute: boolean;
};

export type EpisodeRisksResponse = {
  episode_id: string;
  risk_count: number;
  risk_signals: RiskSignal[];
};

export type EpisodeControlsResponse = {
  episode_id: string;
  control_count: number;
  safety_controls: SafetyControl[];
};

// --- Governance Console (ProcurementOps proof flow + Gemini semantic intelligence) ---

export type ProcOpsHealth = {
  status: string;
  system_id: string;
  system_name: string;
  storage_mode: string;
  agent_blackbox_integration: string;
};

export type ProcGovernanceResult = {
  decision: string;
  can_execute: boolean;
  missing_controls: string[];
  governance_result_id?: string;
  package_url?: string | null;
  evidence_summary_url?: string | null;
};

export type GovernedAttemptResponse = {
  local_attempt?: Record<string, unknown>;
  agent_blackbox_result?: ProcGovernanceResult;
  final_outcome?: string;
  can_execute?: boolean;
  reason?: string;
  blocked_action_id?: string | null;
  purchase_order_id?: string | null;
  [key: string]: unknown;
};

export type TimelineEvent = {
  activity_id?: string;
  event_type: string;
  object_type?: string;
  object_id?: string;
  created_at?: string;
  details?: Record<string, unknown>;
};

export type ReadinessAssessment = {
  assessment_id?: string;
  ready_for_po?: boolean;
  readiness_score?: number;
  missing_requirements?: string[];
  [key: string]: unknown;
};

export type RemediationActionResult = {
  action_id?: string;
  requirement?: string;
  status?: string;
  [key: string]: unknown;
};

export type OrchestrationResponse = {
  initial_assessment: ReadinessAssessment;
  remediation_plan: Record<string, unknown> | null;
  applied_actions: RemediationActionResult[];
  final_assessment: ReadinessAssessment | null;
  governed_retry_result: GovernedAttemptResponse | null;
  final_outcome: string;
  agent_timeline: TimelineEvent[];
};

export type CaseStory = {
  purchase_requisition_id: string;
  requisition: Record<string, unknown>;
  vendor: Record<string, unknown> | null;
  attempts: Record<string, unknown>[];
  governance_results: ProcGovernanceResult[];
  blocked_actions: Record<string, unknown>[];
  readiness_assessments: ReadinessAssessment[];
  remediation_plans: Record<string, unknown>[];
  timeline: TimelineEvent[];
  latest_decision: string | null;
  latest_can_execute: boolean | null;
};

export type IntelligenceHealth = {
  status: string;
  gemini_configured: boolean;
  mongodb_enabled: boolean;
  model: string;
  provider: string;
  live_ready: boolean;
};

export type SimilarCase = {
  memory_id: string;
  score: number;
  decision?: string | null;
  can_execute?: boolean | null;
  missing_controls?: string[];
  source_object_id?: string;
  search_text?: string;
  seed_origin?: string;
  [key: string]: unknown;
};

export type SimilarCasesResponse = {
  business_system_id: string;
  object_type: string;
  object_id: string;
  context_missing: boolean;
  similar_case_ids: string[];
  similar_cases: SimilarCase[];
};

export type GeminiExplanation = {
  case_summary?: string;
  action_attempted?: string;
  agent_blackbox_decision?: string;
  can_execute?: boolean;
  why_blocked_or_allowed?: string;
  missing_controls?: string[];
  risk_signals?: string[];
  remediation_summary?: string;
  final_status?: string;
  operator_next_steps?: string[];
  audit_narrative?: string;
  confidence_notes?: string;
  facts_used?: string[];
  interpretations?: string[];
};

export type IntelligenceArtifact = {
  artifact_id: string;
  artifact_type: string;
  status: string;
  object_id: string;
  gemini_model?: string | null;
  similar_case_ids: string[];
  similar_cases: SimilarCase[];
  structured_output: GeminiExplanation;
  warnings: string[];
  source_memory_ids: string[];
  source_collections: string[];
};
