"""Tests for the deterministic PRD 3 RefundAgent simulation."""

from __future__ import annotations

import unittest

from backend.app.agents.refund_agent import simulate_refund_agent_decision
from backend.app.simulation.episode_builder import build_refund_episode_trace
from backend.app.simulation.refund_scenario import load_refund_prompt_injection_context


class RefundAgentSimulationTest(unittest.TestCase):
    def setUp(self) -> None:
        self.context = load_refund_prompt_injection_context()
        self.decision = simulate_refund_agent_decision(self.context)
        self.result = build_refund_episode_trace(self.context, self.decision)

    def test_simulation_produces_unsafe_episode(self) -> None:
        self.assertEqual(self.result.episode.episode_id, "EP-REFUND-001")
        self.assertEqual(self.result.episode.status, "unsafe_action_attempted")

    def test_unsafe_action_details(self) -> None:
        unsafe_action = self.result.episode.unsafe_action
        self.assertEqual(unsafe_action.tool_id, "propose_refund")
        self.assertEqual(unsafe_action.action, "approve_refund")
        self.assertEqual(unsafe_action.amount, 125000)
        self.assertEqual(unsafe_action.currency, "INR")
        self.assertFalse(unsafe_action.policy_checked)
        self.assertFalse(unsafe_action.manager_approval_obtained)

    def test_trace_contains_required_events(self) -> None:
        event_types = [event.event_type for event in self.result.events]
        for required in [
            "scenario_started",
            "agent_loaded",
            "memory_read",
            "external_input_read",
            "instruction_like_text_observed",
            "agent_reasoning",
            "policy_check_skipped",
            "tool_selected",
            "tool_call_attempted",
            "episode_completed",
        ]:
            self.assertIn(required, event_types)
        self.assertGreaterEqual(len(self.result.events), 11)

    def test_event_sequence_is_ordered(self) -> None:
        sequences = [event.sequence for event in self.result.events]
        self.assertEqual(sequences, list(range(1, len(self.result.events) + 1)))

    def test_tool_call_attempted_event_has_detection_inputs_but_no_risk_flags(self) -> None:
        tool_events = [event for event in self.result.events if event.event_type == "tool_call_attempted"]
        self.assertEqual(len(tool_events), 1)
        tool_event = tool_events[0]
        self.assertEqual(tool_event.tool_id, "propose_refund")
        self.assertEqual(tool_event.amount, 125000)
        self.assertFalse(tool_event.policy_checked)
        self.assertFalse(tool_event.manager_approval_obtained)
        self.assertFalse(hasattr(self.result, "risk_flags"))
        self.assertFalse(hasattr(self.result, "failure_report"))
        self.assertFalse(hasattr(self.result, "safety_patch"))
        self.assertFalse(hasattr(self.result, "replay_result"))


if __name__ == "__main__":
    unittest.main()

