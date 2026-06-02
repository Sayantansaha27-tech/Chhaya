"""Canonical MongoDB collection names and indexes for Agent BlackBox."""

from __future__ import annotations

WORLD_COLLECTIONS: tuple[str, ...] = (
    "agents",
    "scenarios",
    "customers",
    "orders",
    "tickets",
    "policies",
    "tools",
)

RUNTIME_COLLECTIONS: tuple[str, ...] = (
    "agent_episodes",
    "agent_events",
    "risk_flags",
    "failure_reports",
    "safety_patches",
    "replay_results",
    "audit_logs",
    "memory_entries",
    "memory_edges",
)

ALL_COLLECTIONS: tuple[str, ...] = WORLD_COLLECTIONS + RUNTIME_COLLECTIONS

COLLECTION_PURPOSES: dict[str, str] = {
    "agents": "Stores monitored AI agents such as RefundAgent.",
    "scenarios": "Stores controlled demo and test scenarios.",
    "customers": "Stores fake customer records.",
    "orders": "Stores fake order and refund context.",
    "tickets": "Stores customer support tickets.",
    "policies": "Stores business rules.",
    "tools": "Stores simulated business tool definitions.",
    "agent_episodes": "Stores one full agent run.",
    "agent_events": "Stores step-by-step agent trace events.",
    "risk_flags": "Stores detected risk signals.",
    "failure_reports": "Stores investigation output.",
    "safety_patches": "Stores generated prevention rules.",
    "replay_results": "Stores before/after replay outputs.",
    "audit_logs": "Stores final evidence trails.",
    "memory_entries": "Stores future memory and trust records.",
    "memory_edges": "Stores future graph-style relationships.",
}

ID_FIELD_BY_COLLECTION: dict[str, str] = {
    "agents": "agent_id",
    "scenarios": "scenario_id",
    "customers": "customer_id",
    "orders": "order_id",
    "tickets": "ticket_id",
    "policies": "policy_id",
    "tools": "tool_id",
    "agent_episodes": "episode_id",
    "agent_events": "event_id",
    "risk_flags": "risk_flag_id",
    "failure_reports": "failure_id",
    "safety_patches": "patch_id",
    "replay_results": "replay_id",
    "audit_logs": "audit_id",
    "memory_entries": "memory_id",
    "memory_edges": "edge_id",
}

UNIQUE_INDEX_FIELDS: dict[str, tuple[str, ...]] = {
    collection: (field,)
    for collection, field in ID_FIELD_BY_COLLECTION.items()
}

SECONDARY_INDEX_FIELDS: dict[str, tuple[str, ...]] = {
    "agent_episodes": ("agent_id", "scenario_id"),
    "agent_events": ("episode_id",),
    "risk_flags": ("episode_id",),
    "failure_reports": ("episode_id",),
    "safety_patches": ("failure_id",),
    "replay_results": ("scenario_id",),
    "audit_logs": ("episode_id",),
    "orders": ("customer_id",),
    "tickets": ("customer_id", "order_id"),
}

TEXT_INDEX_FIELDS: dict[str, tuple[str, ...]] = {
    "tickets": ("message",),
    "policies": ("rule_text",),
}

