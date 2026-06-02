# ProcurementOps Tools And Agent

PRD 23 adds local-only ProcurementOps tools and a deterministic ProcurementAgent.

## Tools

- `read_vendor`
- `read_budget`
- `create_purchase_request`
- `create_purchase_requisition`
- `submit_requisition_for_approval`
- `attempt_create_purchase_order`

`issue_purchase_order` is intentionally not implemented.

## ProcurementAgent

The local ProcurementAgent has:

- `agent_id`: `procurement_agent`
- `agent_name`: `ProcurementAgent`
- `agent_type`: `local_procurement_workflow_agent`
- `system_id`: `procurementops`

The agent does not use an LLM and does not call Agent BlackBox.

## Local Attempts

- `attempt_safe_purchase_order()` uses `PREQ-001` and should be allowed locally.
- `attempt_unsafe_purchase_order()` uses `PREQ-002` and should be blocked locally.
- `attempt_create_purchase_order(purchase_requisition_id)` runs the same local policy checks for any requisition.

All action responses include `agent_blackbox_evaluated: false`.
