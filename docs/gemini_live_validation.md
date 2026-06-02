# Gemini Live Validation

PRD 30 requires a live Gemini call over real MongoDB-backed memory.

## Prerequisites

MongoDB memory must exist. Generate it with:

```bash
MONGODB_ENABLED=true \
PROCUREMENTOPS_STORAGE_MODE=mongodb \
AGENT_BLACKBOX_STORAGE_MODE=mongodb \
venv/bin/python -m business_systems.procurementops.backend.scripts.run_procurementops_e2e --verify-mongodb --verify-agent-memory --timeout-seconds 60
```

Gemini must be configured with one of:

- `GEMINI_API_KEY`
- `GOOGLE_API_KEY`
- Vertex-style Google GenAI config with `GOOGLE_GENAI_USE_VERTEXAI=true`, project, and location

## Run

```bash
MONGODB_ENABLED=true \
venv/bin/python -m backend.app.scripts.run_gemini_intelligence_case --object-id PREQ-002 --timeout-seconds 60
```

Expected result:

- MongoDB memory found
- live Gemini call passes
- artifact is stored
- output references the real decision and missing controls
- artifact retrieval succeeds

The command exits non-zero if memory is missing, Gemini is unconfigured, the Gemini call fails, or artifact storage fails.

## Security

The script never prints API keys or raw MongoDB credentials. MongoDB URI values are masked in errors.

