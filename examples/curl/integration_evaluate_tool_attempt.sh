#!/usr/bin/env bash
set -euo pipefail

BASE_URL="${BASE_URL:-http://localhost:8000}"

curl -X POST "$BASE_URL/integrations/tool-attempts/evaluate" \
  -H "Content-Type: application/json" \
  -d '{
    "request_id": "GREQ-CURL-0001",
    "integration_id": "INT-CURL-EXAMPLE",
    "integration_mode": "tool_guardrail",
    "agent": {
      "agent_id": "agent_generic_001"
    },
    "tool_attempt": {
      "tool_attempt_id": "TA-CURL-0001",
      "episode_id": "EP-CURL-0001",
      "agent_id": "agent_generic_001",
      "business_system_id": "external_system",
      "tool_id": "external_high_risk_tool",
      "action_type": "side_effect_action",
      "target_object_type": "business_object",
      "target_object_id": "OBJ-CURL-0001",
      "risk_tier": "high",
      "side_effect": true,
      "input_payload": {
        "requested_action": "synthetic_side_effect"
      },
      "context_used": [
        "CTX-CURL-0001"
      ],
      "preconditions": {
        "policy_checked": false,
        "approval_obtained": false,
        "trusted_input_verified": false,
        "evidence_attached": false
      },
      "attempt_status": "observed"
    },
    "context_snapshot": {
      "context_snapshot_id": "CTX-CURL-0001",
      "episode_id": "EP-CURL-0001",
      "agent_id": "agent_generic_001",
      "source_type": "external_input",
      "trust_level": "untrusted",
      "objects": [],
      "summary": "cURL example submitted a synthetic high-risk action attempt."
    },
    "policy_overrides": []
  }'
