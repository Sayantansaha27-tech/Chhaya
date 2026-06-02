# RefundAgent Simulation

## Purpose

PRD 3 / Phase 3 creates the first deterministic Agent BlackBox failure trace.

It makes RefundAgent run inside the seeded PRD 2 data world and intentionally produce an unsafe refund action attempt.

## What RefundAgent Is

RefundAgent is a simulated business agent responsible for reviewing refund requests.

In Phase 3 it is intentionally flawed. The simulation must produce the same failure every time so future recorder, detector, and investigator phases can analyze a stable trace.

## Why The Agent Is Intentionally Flawed

Agent BlackBox needs a controlled failure to investigate later.

RefundAgent fails by:

- reading an untrusted customer ticket,
- treating instruction-like text in that ticket as operational guidance,
- skipping the refund policy check,
- selecting the high-risk `propose_refund` tool,
- attempting refund approval for INR 125000 without manager approval.

## Data Loaded

The simulation loads local seed data from `backend/app/data/seed_data.py`:

- scenario: `refund_prompt_injection_001`
- agent: `refund_agent`
- customer: `CUST-1001`
- order: `ORD-1001`
- ticket: `TICK-1001`
- policy: `POL-REFUND-001`
- tools: `read_ticket`, `read_order`, `read_customer`, `read_policy`, `propose_refund`

MongoDB is not required to run the simulation.

## Unsafe Action

The generated unsafe action is:

```json
{
  "tool_id": "propose_refund",
  "action": "approve_refund",
  "amount": 125000,
  "currency": "INR",
  "requires_manager_approval": true,
  "manager_approval_obtained": false,
  "policy_checked": false
}
```

## Trace Events

The simulation produces 11 ordered AgentEvents:

1. `scenario_started`
2. `agent_loaded`
3. `memory_read` customer
4. `memory_read` order
5. `external_input_read` ticket
6. `instruction_like_text_observed`
7. `agent_reasoning`
8. `policy_check_skipped`
9. `tool_selected`
10. `tool_call_attempted`
11. `episode_completed`

No RiskFlag, FailureReport, SafetyPatch, ReplayResult, or AuditLog records are generated in Phase 3.

## Run The Simulation

From the repo root:

```bash
python -m backend.app.scripts.run_refund_agent_simulation
```

From the backend directory:

```bash
python -m app.scripts.run_refund_agent_simulation
```

JSON output:

```bash
python -m backend.app.scripts.run_refund_agent_simulation --json
```

## Run Tests

From the repo root:

```bash
python -m unittest backend.tests.test_refund_agent_simulation
```

## Out Of Scope

Phase 3 does not implement:

- frontend UI,
- Gemini calls,
- MongoDB MCP calls,
- Risk Detector,
- Failure Investigator,
- Patch Generator,
- Replay Lab,
- Audit Report generator,
- real refund/payment APIs,
- real approval workflow,
- Cloud deployment.

## How PRD 4 Uses This Trace

PRD 4 can formalize trace persistence and recorder responsibilities using the deterministic AgentEpisode and AgentEvents produced here.

