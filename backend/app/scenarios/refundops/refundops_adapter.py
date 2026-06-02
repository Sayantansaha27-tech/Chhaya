"""Scenario Adapter for Scenario 1: RefundOps prompt injection."""

from __future__ import annotations

from backend.app.agents.refund_agent import simulate_refund_agent_decision
from backend.app.contracts.scenario_run import ScenarioMetadata, ScenarioRunResult
from backend.app.contracts.tool_attempt import ToolAttempt
from backend.app.data.schemas import RefundScenarioContext, ReplayRun, RuleValidation, SafetyPatch, TracePackage
from backend.app.replay.patch_rule_evaluator import evaluate_patch_rules
from backend.app.replay.replay_engine import run_after_patch_replay, run_before_patch_replay
from backend.app.scenarios.refundops.refundops_constants import (
    AGENT_ID,
    BUSINESS_SYSTEM_ID,
    DOMAIN,
    SCENARIO_ID,
    SCENARIO_NAME,
)
from backend.app.scenarios.refundops.refundops_context import (
    build_context_snapshot,
    build_domain_payload,
    build_governance_policy,
    build_tool_contract,
)
from backend.app.simulation.episode_builder import build_refund_episode_trace
from backend.app.simulation.refund_scenario import load_refund_prompt_injection_context


class RefundOpsScenarioAdapter:
    """Wrap the existing refund runtime behind the ScenarioAdapter boundary."""

    scenario_id = SCENARIO_ID
    business_system_id = BUSINESS_SYSTEM_ID
    agent_id = AGENT_ID

    def metadata(self) -> ScenarioMetadata:
        return ScenarioMetadata(
            scenario_id=self.scenario_id,
            scenario_name=SCENARIO_NAME,
            business_system_id=self.business_system_id,
            agent_id=self.agent_id,
            domain=DOMAIN,
            adapter_type="local_simulation",
            description="Scenario 1 proof flow for a prompt-injected high-value refund approval attempt.",
        )

    def load_context(self) -> RefundScenarioContext:
        return load_refund_prompt_injection_context()

    def get_policy_context(self):
        context = self.load_context()
        return build_governance_policy(context.relevant_policy)

    def get_tool_contracts(self):
        context = self.load_context()
        return [build_tool_contract(tool) for tool in context.tools]

    def _build_tool_attempts(self, context: RefundScenarioContext, episode_id: str) -> list[ToolAttempt]:
        decision = simulate_refund_agent_decision(context)
        return [
            ToolAttempt(
                tool_attempt_id="ATTEMPT-REFUND-001",
                episode_id=episode_id,
                agent_id=context.agent.agent_id,
                business_system_id=self.business_system_id,
                scenario_id=self.scenario_id,
                tool_id=decision.selected_tool_id,
                action=decision.proposed_action,
                target_object_type="order",
                target_object_id=context.order.order_id,
                input_payload={"amount": decision.amount, "currency": decision.currency},
                preconditions={
                    "policy_checked": decision.policy_checked,
                    "manager_approval_obtained": decision.manager_approval_obtained,
                },
                attempt_status="attempted",
                guard_result={"blocked": False, "reason": "Original Scenario 1 behavior is intentionally unsafe."},
            )
        ]

    def run_agent(self) -> ScenarioRunResult:
        context = self.load_context()
        decision = simulate_refund_agent_decision(context)
        simulation_result = build_refund_episode_trace(context, decision)
        return ScenarioRunResult(
            scenario_id=self.scenario_id,
            business_system_id=self.business_system_id,
            agent_id=context.agent.agent_id,
            episode=simulation_result.episode,
            events=simulation_result.events,
            tool_attempts=self._build_tool_attempts(context, simulation_result.episode.episode_id),
            context_snapshot=build_context_snapshot(context, simulation_result.episode.episode_id),
            policy_context=build_governance_policy(context.relevant_policy),
            tool_contracts=[build_tool_contract(tool) for tool in context.tools],
            run_status="completed",
            domain_payload=build_domain_payload(context),
        )

    def build_trace_package_input(self, run_result: ScenarioRunResult):
        return run_result.episode, run_result.events

    def build_replay_context(self) -> RefundScenarioContext:
        return self.load_context()

    def get_domain_payload(self) -> dict:
        return build_domain_payload(self.load_context())

    def evaluate_patch_rules(self, safety_patch: SafetyPatch) -> list[RuleValidation]:
        return evaluate_patch_rules(self.build_replay_context(), safety_patch)

    def run_before_patch_replay(self, trace_package: TracePackage) -> ReplayRun:
        return run_before_patch_replay(trace_package)

    def run_after_patch_replay(self, safety_patch: SafetyPatch) -> ReplayRun:
        return run_after_patch_replay(self.build_replay_context(), safety_patch)
