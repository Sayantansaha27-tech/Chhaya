# Gemini Intelligence Layer

PRD 30 adds a read-only Gemini layer over MongoDB-backed Agent BlackBox memory.

## Role

Gemini explains, investigates, summarizes, and compares stored governance memory. It does not govern execution.

The control split is:

- deterministic systems record facts
- Agent BlackBox decides whether risky tool attempts can execute
- MongoDB stores governance and operational memory
- Gemini produces an auditable explanation from that memory

## Data Flow

```text
agent_memory_* MongoDB records
        -> intelligence memory loader
        -> grounded Gemini prompt
        -> structured explanation
        -> agent_memory_intelligence_artifacts
```

Gemini receives only retrieved MongoDB context. It cannot call ProcurementOps mutation routes, Agent BlackBox decision routes, or any purchase-order execution route.

## Runtime

The service supports `GEMINI_API_KEY`, `GOOGLE_API_KEY`, `GOOGLE_GENAI_API_KEY`, or `GOOGLE_AI_API_KEY`. If no API key is present, it can use the existing Google GenAI Vertex-style configuration when `GOOGLE_GENAI_USE_VERTEXAI=true` with `GCP_PROJECT_ID` and `GCP_LOCATION` or the equivalent `GOOGLE_CLOUD_*` variables. The default model is `gemini-3.1-pro-preview` unless `GEMINI_MODEL` is set.

No key is logged, returned by APIs, or written to artifacts.

## Output

Intelligence artifacts include:

- source memory IDs
- source collections
- Gemini model
- prompt version
- structured output
- raw Gemini text output
- parse status
- safety warnings
- timestamp

Artifacts are stored in `agent_memory_intelligence_artifacts`.

## Limits

This is not policy enforcement. Gemini cannot approve, block, execute, or remediate actions. Contradictions with Agent BlackBox decisions are stored with warnings.
