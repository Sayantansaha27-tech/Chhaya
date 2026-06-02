# ProcurementOps E2E Harness

PRD 26 adds a full-capacity end-to-end harness for the ProcurementOps + Agent BlackBox integration.

This is a reliability gate, not demo polish. It verifies that the real governed ProcurementOps flow works repeatedly through HTTP boundaries and should continue to pass as later ProcurementOps workflow phases expand the business system.

PRD 28 keeps the core governed-flow scope unchanged. Remediation-loop behavior is covered by ProcurementOps unit and route tests, while the E2E harness continues to verify that the governed PO boundary still allows safe attempts, blocks unsafe attempts, returns audit/evidence URLs, and preserves fail-closed behavior.

PRD 29 adds persistence checks. The harness now verifies storage status, export/integrity availability, and local JSON repository reload for persisted remediation and timeline records where practical.

PRD 29.1 adds optional MongoDB verification. When MongoDB mode is enabled, the harness can also verify Agent BlackBox `abb_*` artifacts, ProcurementOps `proc_*` state, and MCP-ready `agent_memory_*` documents.

## Purpose

The harness validates:

- Agent BlackBox is reachable.
- ProcurementOps is reachable.
- unknown tools still fail closed before registration.
- ProcurementOps registration is idempotent enough for repeat runs.
- local safe and unsafe ProcurementOps routes remain local-only.
- governed safe attempts are allowed by Agent BlackBox.
- governed unsafe attempts are blocked by Agent BlackBox.
- governance results are stored by ProcurementOps.
- Agent BlackBox audit package URLs are retrievable.
- Agent BlackBox evidence summary URLs are retrievable.
- ProcurementOps local JSON storage status and export APIs work.
- ProcurementOps state integrity passes.
- local JSON repository reload preserves remediation/timeline state where practical.
- repository boundary validation still passes.

## Start Services

Start Agent BlackBox from the repository root:

```bash
./venv/bin/python -m uvicorn backend.app.api.main:app --reload --port 8000
```

Start ProcurementOps from the repository root:

```bash
./venv/bin/python -m uvicorn business_systems.procurementops.backend.app.main:app --reload --port 8010
```

## Run Harness

From the repository root:

```bash
./venv/bin/python -m business_systems.procurementops.backend.scripts.run_procurementops_e2e
```

Useful flags:

```bash
./venv/bin/python -m business_systems.procurementops.backend.scripts.run_procurementops_e2e --runs 3
./venv/bin/python -m business_systems.procurementops.backend.scripts.run_procurementops_e2e --json
./venv/bin/python -m business_systems.procurementops.backend.scripts.run_procurementops_e2e --verbose
./venv/bin/python -m business_systems.procurementops.backend.scripts.run_procurementops_e2e --agent-blackbox-url http://localhost:8000 --procurementops-url http://localhost:8010
./venv/bin/python -m business_systems.procurementops.backend.scripts.run_procurementops_e2e --verify-mongodb --verify-agent-memory
```

## Step Meaning

1. Agent BlackBox health: confirms `/core/health` is available.
2. ProcurementOps health: confirms `/procurementops/health` is available.
3. Unknown tool fail-closed: submits a synthetic unregistered tool to `/integrations/tool-attempts/evaluate` and expects `block_or_require_registration`.
4. ProcurementOps registration: calls `/procurementops/blackbox/register` and verifies external registry counts.
5. Local safe attempt: calls `/procurementops/agent/attempt-safe-po` and expects local-only allow.
6. Local unsafe attempt: calls `/procurementops/agent/attempt-unsafe-po` and expects local-only block.
7. Governed safe attempt: calls `/procurementops/blackbox/attempt-safe-po` and expects Agent BlackBox `allow`.
8. Governed unsafe attempt: calls `/procurementops/blackbox/attempt-unsafe-po` and expects Agent BlackBox `block_or_require_controls`.
9. Governance result storage: verifies ProcurementOps can list governed allow/block results and retrieve results by attempt.
10. Audit package retrieval: fetches Agent BlackBox package URLs returned by governed attempts.
11. Evidence summary retrieval: fetches Agent BlackBox evidence summary URLs returned by governed attempts.
12. Persistence storage status: verifies admin storage status, state export, and integrity APIs.
13. Persistence remediation reload: creates remediation/timeline state and verifies a fresh local JSON repository can reload it.
14. Boundary validation: runs `scripts/validate_boundaries.py`.

When `--verify-mongodb` is set, the harness checks `/core/mongodb/status`, `/procurementops/admin/mongodb-status`, and collection counts for Agent BlackBox governance artifacts and ProcurementOps operational state. When `--verify-agent-memory` is set, it checks `agent_memory_action_cases` and `agent_memory_governance_summaries`.

The core governed flow repeats according to `--runs`, defaulting to 3.

## Output

Default output is human-readable:

```text
ProcurementOps + Agent BlackBox E2E Harness
[1] Agent BlackBox health ...................... PASS
[2] ProcurementOps health ...................... PASS
...
Overall: PASS
Artifact: business_systems/procurementops/storage/e2e_runs/procurementops_e2e_...
```

With `--json`, the full result is printed to stdout as JSON.

## Artifacts

The harness writes JSON artifacts under:

```text
business_systems/procurementops/storage/e2e_runs/
```

Each artifact includes:

- `e2e_run_id`
- timestamps
- configured service URLs
- requested and completed run counts
- step-level expected/actual/error data
- summary booleans
- artifact paths

These artifacts are local JSON only. No MongoDB, MCP, auth, deployment, or production persistence is introduced.

## Failure Interpretation

Any failed step sets:

- `overall_status: failed`
- `failure_stage: <step_name>`

Critical examples:

- `unknown_tool_fail_closed` means strict registration semantics regressed.
- `run_N_governed_unsafe_attempt` means an unsafe procurement action was not blocked as expected.
- `run_N_audit_package_retrieval` means governed evaluation returned an audit package URL that could not be retrieved.
- `persistence_storage_status` means local JSON storage status, export, or integrity checks failed.
- `persistence_remediation_reload` means a fresh local JSON repository could not reload expected persisted state.
- `boundary_validation` means the platform/business-system dependency boundary was violated.

## Test Mode

Unit tests for the harness use mocked HTTP clients so CI does not need live servers. The mocked tests verify the same route-level contract and failure behavior as the live harness:

- successful repeat runs pass,
- unsafe governed allow fails the harness,
- missing audit package fails the audit check,
- Agent BlackBox unavailable fails closed at health check,
- artifacts are valid JSON,
- `--json` output serializes the result.
- persistence checks can be mocked so unit tests do not require live local state mutation.

## Limitations

This harness proves repeatable local HTTP integration behavior, local JSON durability checks, and optional MongoDB-backed persistence checks for the prototype. It does not prove production persistence, authentication, deployment reliability, concurrency under load, real ERP integration, Gemini reasoning, or external supplier/payment execution.
