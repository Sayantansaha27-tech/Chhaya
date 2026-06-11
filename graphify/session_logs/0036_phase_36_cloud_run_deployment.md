# Session 0036 — Phase 36: Cloud Run Deployment (2026-06-11)

Deadline day (Thu 2026-06-11, 2:00pm PDT). Goal: stabilize, verify the UI/workflow live, deploy to Cloud Run.

## Stabilization (pre-deploy)

- All suites green: backend 211, ProcurementOps 163, frontend typecheck + 19 tests + production build, boundary validation.
- Live scenario suite 18/18 against local services (Atlas connected, vector index ready).
- Fixed: `.env` was missing `PROCUREMENTOPS_ALLOW_STATE_RESET=true` (the console Reset-scenario button needs it). Local-only fix; the var is set on the Cloud Run service too.
- Local UI click-through of all three surfaces: Command Center `/`, Governance Console `/procurementops` (full Reset → Run governed flow → Ask Gemini demo path: BLOCK → remediate → ALLOW → grounded explanation with 3 vector-retrieved cases), Operations Console `/procurementops/ops` (dashboard KPIs, Onboarding readiness tab all green). No browser console errors, no failed requests.

## Code changes for deployment

- `CORS_ALLOW_ORIGINS` env var (comma-separated) extends the localhost origins in both `backend/app/api/main.py` and `business_systems/procurementops/backend/app/main.py`. Defaults unchanged → tests stay hermetic.
- Root `Dockerfile` (python:3.14-slim): shared by both backend services; ProcurementOps overrides the container command at deploy (`--command uvicorn --args business_systems...main:app,--host,0.0.0.0,--port,8080`).
- `frontend/next.config.js`: `output: "standalone"`. `frontend/Dockerfile` (node:20-alpine multi-stage) runs the standalone server.
- `NEXT_PUBLIC_*` values bake at build time from git-ignored `frontend/.env.production`. Gotchas encoded in the repo: `frontend/.gcloudignore` must NOT ignore `.env.production` (gcloud otherwise derives ignores from `.gitignore` and would drop it); `frontend/.dockerignore` MUST ignore `.env.local` (it would override `.env.production` at `next build`).
- `.gitignore`: added `.env.production`.

## Deployment (project `devpost-hackathon-496211`, region `asia-south1`)

1. Enabled run/cloudbuild/artifactregistry/aiplatform APIs.
2. Granted `roles/aiplatform.user` to the default compute SA (Vertex Gemini from Cloud Run).
3. `gcloud run deploy agent-blackbox --source . --env-vars-file ...` (1Gi) → https://agent-blackbox-159833773363.asia-south1.run.app
4. `gcloud run deploy procurementops --source . --command uvicorn --args ...` (1Gi, + `AGENT_BLACKBOX_BASE_URL`) → https://procurementops-159833773363.asia-south1.run.app
5. Wrote `frontend/.env.production` (deployed URLs + console key) → `gcloud run deploy chhaya-console --source frontend` (512Mi) → https://chhaya-console-159833773363.asia-south1.run.app
6. Updated both backends with `CORS_ALLOW_ORIGINS=<console URL>`.

Env-vars-file note: values must be YAML-quoted (json.dumps); `CHHAYA_API_KEYS` contains commas so `--set-env-vars` is unusable.

## Cloud verification

- Health: ABB core + intelligence (`gemini_configured: true`, `live_ready: true`, model gemini-3.1-pro-preview); ProcurementOps + `mongodb-status` connected, indexes ready.
- CLI proof on cloud: reset → register → attempt PREQ-002 → ABB `block_or_require_controls` → orchestrate-remediation → `remediation_applied_and_governed_allowed` (can_execute true). Note: the attempt response key is `agent_blackbox_result`, not `governance_result`.
- Intelligence on cloud: similar-cases 3 Atlas Vector Search hits; explain-case `generated`. First explain-case in a fresh instance returned `status: failed` once (Vertex cold start) and succeeded on retry — warm up before demoing.
- Browser click-through of the deployed console: all 5 demo stages + vector panel + grounded explanation; Operations Console dashboard live; CORS preflight green.

## Operational notes

- Atlas IP allowlist must stay open (0.0.0.0/0) during judging — Cloud Run egress IPs are dynamic.
- Recommend `--min-instances 1` on the two backends for judging day to avoid cold starts (billing decision left to the user).
- Remaining for submission: ≤3-min demo video, Devpost write-up (hosted URL + public repo), submit before 2:00pm PDT.
