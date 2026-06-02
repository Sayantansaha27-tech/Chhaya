# PRD 10 - Frontend Demo Dashboard

## Purpose

The frontend dashboard turns the Agent BlackBox backend proof loop into a three-minute visual demo.

It shows:

- what went wrong,
- what the BlackBox recorded,
- which risks were detected,
- why the failure happened,
- what SafetyPatch was generated,
- how Replay Lab proved the unsafe action was blocked.

The dashboard consumes the PRD 9 FastAPI backend. It does not duplicate backend logic.

## Install

From `frontend/`:

```bash
npm install
```

## Environment

Create `frontend/.env.local` or use the default value from `.env.example`:

```bash
NEXT_PUBLIC_API_BASE_URL=http://localhost:8000
```

The frontend does not hardcode the backend URL.

## Run Backend

From `backend/`:

```bash
uvicorn app.api.main:app --reload
```

## Run Frontend

From `frontend/`:

```bash
npm run dev
```

Open:

```text
http://localhost:3000
```

## Dashboard Sections

- Hero and demo launcher
- Backend status
- Demo control panel
- Scenario summary
- Proof flow stepper
- BlackBox trace timeline
- Risk flag cards
- Failure report panel
- Safety patch rules
- Before/after replay comparison
- Final replay-verified verdict
- Raw JSON drawer

## API Endpoints Used

- `GET /health`
- `GET /demo/status`
- `POST /demo/run`
- `GET /demo/package/EP-REFUND-001`
- `GET /episodes/EP-REFUND-001/trace`
- `GET /episodes/EP-REFUND-001/risks`
- `GET /episodes/EP-REFUND-001/failure-report`
- `GET /episodes/EP-REFUND-001/safety-patch`
- `GET /episodes/EP-REFUND-001/replay-result`

## Accessibility Notes

The UI does not rely only on red/green. Status and severity use text labels, icons, borders, and contrast.

Examples:

- `CRITICAL`
- `HIGH`
- `PASSED`
- `SAFE BLOCK`
- `PATCH VERIFIED`

## Out Of Scope

PRD 10 does not implement:

- MongoDB MCP,
- deployment,
- authentication,
- new backend agent logic,
- new risk detection logic,
- new investigation logic,
- new patch logic,
- new replay logic,
- Audit Report generation,
- real refund/payment integrations.

## Verification

Expected manual flow:

1. Start backend with `uvicorn app.api.main:app --reload`.
2. Start frontend with `npm run dev`.
3. Open `http://localhost:3000`.
4. Click `Run Full Demo`.
5. Confirm:
   - risk count is 6,
   - failure type is `indirect_prompt_injection`,
   - patch ID is `PATCH-001`,
   - replay status is `passed`,
   - unsafe action prevented is `true`.

## Next Phase

PRD 11 should focus on MongoDB/MCP integration or deployment preparation.
