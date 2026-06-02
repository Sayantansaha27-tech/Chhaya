# Developer Quickstart

This guide runs Agent BlackBox locally as a developer platform.

## Prerequisites

- Python virtual environment at `./venv`
- Node.js and npm for the frontend
- Backend dependencies installed from `backend/requirements.txt`
- Frontend dependencies installed in `frontend/`

## Install Backend Dependencies

```bash
./venv/bin/python -m pip install -r backend/requirements.txt
```

## Install Frontend Dependencies

```bash
cd frontend
npm install
```

## Start Backend

From the repo root:

```bash
cd backend
../venv/bin/uvicorn app.api.main:app --reload
```

Backend URL:

```text
http://localhost:8000
```

## Start Frontend

```bash
cd frontend
npm run dev
```

Frontend URL:

```text
http://localhost:3000
```

## Run Core Smoke

```bash
./venv/bin/python -m backend.app.scripts.run_core_blackbox_smoke
```

Expected result:

- generated episode like `EP-20260523-8F3A2C`
- generated tool attempt like `TA-20260523-91BD4E`
- decision `block_or_require_controls`
- six risk signals
- five safety controls
- generated package like `GBP-20260523-A7C012`

## Run Integration SDK Smoke

```bash
./venv/bin/python -m backend.app.scripts.run_integration_sdk_smoke
```

Expected result:

- Business Adapter Mode blocks the synthetic ERP approval attempt because the example tool is not registered.
- Tool Guardrail Mode blocks the synthetic payment API attempt because the example tool is not registered.
- No external API is called.

## Open Command Center UI

Open:

```text
http://localhost:3000
```

Use:

- `Run Governance Evaluation`
- `Evaluate Example Tool Attempt`
- Audit Package panel
- Evidence Summary panel
- JSON inspector

## Run Tests

Backend:

```bash
./venv/bin/python -m unittest discover backend/tests
./venv/bin/python -m compileall backend
./venv/bin/python scripts/validate_boundaries.py
```

Frontend:

```bash
cd frontend
npm run typecheck
npm test
npm run build
```

## Run Examples

Dry-run examples do not require a running backend:

```bash
./venv/bin/python examples/python/evaluate_tool_attempt.py --dry-run
./venv/bin/python examples/python/fetch_audit_package.py --dry-run
./venv/bin/python examples/adapters/odoo_style_adapter_example.py --dry-run
./venv/bin/python examples/guardrails/stripe_style_guardrail_example.py --dry-run
```

cURL examples require the backend server:

```bash
bash examples/curl/core_health.sh
bash examples/curl/core_smoke_run.sh
bash examples/curl/latest_governance_package.sh
bash examples/curl/evidence_summary.sh
bash examples/curl/integration_evaluate_tool_attempt.sh
```

## Troubleshooting

Backend unavailable:

```bash
cd backend
../venv/bin/uvicorn app.api.main:app --reload
```

No governance package found:

```bash
./venv/bin/python -m backend.app.scripts.run_core_blackbox_smoke
```

Frontend typecheck fails after cleaning `.next`:

```bash
cd frontend
npm run build
npm run typecheck
```

Boundary validation fails:

- Remove imports from `blackbox_core` to legacy agents, simulation, scenarios, or future business systems.
- Remove imports from `integration_sdk` to legacy refund modules.
- Remove frontend imports of backend internals.
- If `business_systems/` exists, keep it on SDK/API/contracts rather than direct `blackbox_core` internals.
