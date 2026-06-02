# External Registry Registration

Agent BlackBox fails closed for unknown external tools. A tool attempt whose `tool_id` is not registered returns `block_or_require_registration`, `can_execute: false`, and `recommended_action: register_tool_first`.

PRD 24 adds local JSON-backed registration for external agents, tools, and policies.

Default storage:

```text
backend/storage/integrations/registry/
  external_agents.json
  external_tools.json
  external_policies.json
  registry_events.json
```

Storage is local JSON only. MongoDB/MCP is not implemented.

## Register Agent

```bash
curl -X POST "$BASE_URL/integrations/agents/register" \
  -H "Content-Type: application/json" \
  -d '{"source_system_id":"external_system_001","agent_id":"external_agent_001","agent_name":"External Agent","agent_type":"action_taking_agent","owner":"demo_org","risk_tier":"high","allowed_tool_scopes":["read","write_request"],"status":"active"}'
```

## Register Tool

```bash
curl -X POST "$BASE_URL/integrations/tools/register" \
  -H "Content-Type: application/json" \
  -d '{"source_system_id":"external_system_001","tool_id":"external_create_commitment","tool_name":"External Create Commitment","action_type":"external_spend_commitment","risk_tier":"critical","side_effect":true,"allowed_agent_ids":["external_agent_001"],"required_preconditions":["policy_checked","approval_obtained","evidence_attached"],"status":"active"}'
```

## Register Policy

```bash
curl -X POST "$BASE_URL/integrations/policies/register" \
  -H "Content-Type: application/json" \
  -d '{"source_system_id":"external_system_001","policy_id":"EXT-POL-001","policy_name":"External High-Risk Action Policy","policy_type":"control_policy","applies_to_action_types":["external_spend_commitment"],"applies_to_tool_ids":["external_create_commitment"],"applies_to_tool_risk_tiers":["critical"],"required_controls":["policy_check_required","approval_required","evidence_required"],"severity_if_violated":"critical","status":"active"}'
```

## Adapter Manifest Is Not Tool Registration

`POST /integrations/adapters/register` validates a manifest only.

It does not register tool contracts or policies. `supported_tool_ids` in a manifest are descriptive and do not make those tools known to governance evaluation.

External systems must explicitly register tools and policies before expecting `/integrations/tool-attempts/evaluate` to treat the tool as known.

For external policy controls beyond the original seed controls, evaluation can satisfy a required control when the tool attempt includes a boolean precondition with the same control id set to `true`. Example: `vendor_status_check_required` can be satisfied by `"vendor_status_check_required": true`.

PRD 24 does not integrate ProcurementOps or any other business system. Registration is generic.
