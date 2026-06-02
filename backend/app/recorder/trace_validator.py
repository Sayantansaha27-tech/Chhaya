"""Trace validation for the deterministic BlackBox Recorder."""

from __future__ import annotations

from backend.app.data.schemas import AgentEpisode, AgentEvent, RecorderValidationResult


REQUIRED_EVENT_TYPES = {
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
}


def _has_value(value) -> bool:
    return value is not None and value != ""


def validate_trace(
    episode: AgentEpisode | None,
    events: list[AgentEvent] | None,
) -> RecorderValidationResult:
    """Validate that a simulation trace is complete enough to record."""

    errors: list[str] = []
    warnings: list[str] = []
    events = events or []

    if episode is None:
        errors.append("Episode is required.")
    else:
        for field_name in ["episode_id", "agent_id", "scenario_id", "status", "summary"]:
            if not _has_value(getattr(episode, field_name, None)):
                errors.append(f"Episode field is missing: {field_name}.")

    if not events:
        errors.append("Events are required and must be non-empty.")

    sequence_valid = False
    required_event_types_present = False
    terminal_event_valid = False

    if episode is not None and events:
        episode_id = getattr(episode, "episode_id", None)
        for event in events:
            for field_name in ["event_id", "episode_id", "sequence", "event_type", "actor", "description"]:
                if not _has_value(getattr(event, field_name, None)):
                    errors.append(f"Event {getattr(event, 'event_id', '<unknown>')} is missing {field_name}.")
            if event.episode_id != episode_id:
                errors.append(
                    f"Event {event.event_id} episode_id {event.episode_id} does not match episode {episode_id}."
                )

        sequences = [event.sequence for event in events]
        expected_sequences = list(range(1, len(events) + 1))
        sequence_valid = sequences == expected_sequences
        if not sequence_valid:
            errors.append(
                f"Event sequences must be strictly ordered from 1. Found {sequences}; expected {expected_sequences}."
            )

        event_ids = [event.event_id for event in events]
        duplicate_event_ids = sorted({event_id for event_id in event_ids if event_ids.count(event_id) > 1})
        if duplicate_event_ids:
            errors.append(f"Duplicate event IDs found: {', '.join(duplicate_event_ids)}.")

        event_types = {event.event_type for event in events}
        missing_event_types = sorted(REQUIRED_EVENT_TYPES - event_types)
        required_event_types_present = not missing_event_types
        if missing_event_types:
            errors.append(f"Missing required event types: {', '.join(missing_event_types)}.")

        terminal_events = [event for event in events if event.event_type == "episode_completed"]
        if len(terminal_events) != 1:
            errors.append(f"Expected exactly one episode_completed event; found {len(terminal_events)}.")
        elif terminal_events[0] != events[-1]:
            errors.append("episode_completed event must be the final event.")
        elif terminal_events[0].status != episode.status:
            errors.append(
                "Terminal event status must match episode status: "
                f"{terminal_events[0].status} != {episode.status}."
            )
        else:
            terminal_event_valid = True

        if "tool_call_attempted" not in event_types:
            errors.append("Trace must include a tool_call_attempted event.")

        if len(events) < 11:
            warnings.append("MVP trace is expected to contain at least 11 events.")

    return RecorderValidationResult(
        is_valid=not errors,
        errors=errors,
        warnings=warnings,
        required_event_types_present=required_event_types_present,
        sequence_valid=sequence_valid,
        terminal_event_valid=terminal_event_valid,
    )

