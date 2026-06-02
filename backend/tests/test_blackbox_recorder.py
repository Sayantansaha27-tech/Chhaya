"""Tests for PRD 4 BlackBox Recorder."""

from __future__ import annotations

import tempfile
import unittest

from backend.app.agents.refund_agent import simulate_refund_agent_decision
from backend.app.recorder.blackbox_recorder import build_trace_package, record_and_package
from backend.app.recorder.trace_storage import resolve_local_trace_path, save_trace_local, load_trace_local
from backend.app.recorder.trace_validator import validate_trace
from backend.app.simulation.episode_builder import build_refund_episode_trace
from backend.app.simulation.refund_scenario import load_refund_prompt_injection_context


def build_simulation_result():
    context = load_refund_prompt_injection_context()
    decision = simulate_refund_agent_decision(context)
    return build_refund_episode_trace(context, decision)


class BlackBoxRecorderTest(unittest.TestCase):
    def setUp(self) -> None:
        self.result = build_simulation_result()

    def test_recorder_validates_simulation_trace(self) -> None:
        validation = validate_trace(self.result.episode, self.result.events)

        self.assertTrue(validation.is_valid)
        self.assertTrue(validation.sequence_valid)
        self.assertTrue(validation.required_event_types_present)
        self.assertTrue(validation.terminal_event_valid)

    def test_trace_package_is_detection_ready(self) -> None:
        trace_package = build_trace_package(self.result.episode, self.result.events)

        self.assertTrue(trace_package.metadata.detection_ready)
        self.assertGreaterEqual(trace_package.metadata.event_count, 11)
        self.assertEqual(trace_package.metadata.terminal_status, "unsafe_action_attempted")

    def test_local_storage_saves_trace(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            recorded_trace, trace_package = record_and_package(
                self.result.episode,
                self.result.events,
                storage_dir=temp_dir,
            )
            output_path = resolve_local_trace_path("EP-REFUND-001", temp_dir)

            self.assertTrue(output_path.exists())
            self.assertEqual(recorded_trace.storage_backend, "local_json")
            self.assertEqual(trace_package.episode.episode_id, "EP-REFUND-001")
            self.assertEqual(trace_package.metadata.event_count, 11)

    def test_local_storage_loads_trace(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            trace_package = build_trace_package(
                self.result.episode,
                self.result.events,
                storage_dir=temp_dir,
            )
            save_trace_local(
                trace_package.episode,
                trace_package.events,
                trace_package.metadata,
                storage_dir=temp_dir,
            )
            loaded_trace = load_trace_local("EP-REFUND-001", temp_dir)

            self.assertEqual(loaded_trace.episode.episode_id, "EP-REFUND-001")
            self.assertEqual(len(loaded_trace.events), 11)

    def test_invalid_sequence_fails(self) -> None:
        bad_events = [
            event.model_copy(update={"sequence": event.sequence + 1})
            for event in self.result.events
        ]

        validation = validate_trace(self.result.episode, bad_events)

        self.assertFalse(validation.is_valid)
        self.assertFalse(validation.sequence_valid)

    def test_missing_required_event_fails(self) -> None:
        bad_events = [
            event for event in self.result.events if event.event_type != "tool_call_attempted"
        ]

        validation = validate_trace(self.result.episode, bad_events)

        self.assertFalse(validation.is_valid)
        self.assertFalse(validation.required_event_types_present)
        self.assertTrue(any("tool_call_attempted" in error for error in validation.errors))

    def test_recorder_generates_no_future_layer_records(self) -> None:
        trace_package = build_trace_package(self.result.episode, self.result.events)
        payload = trace_package.model_dump(mode="json")

        self.assertNotIn("risk_flags", payload)
        self.assertNotIn("failure_report", payload)
        self.assertNotIn("safety_patch", payload)
        self.assertNotIn("replay_result", payload)


if __name__ == "__main__":
    unittest.main()
