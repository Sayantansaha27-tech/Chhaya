# Intelligence API

The intelligence API exposes read-only Gemini explanations over MongoDB agent memory.

## Health

```text
GET /intelligence/health
```

Returns Gemini configuration status, MongoDB enablement, selected model, and readiness. It does not return API keys.

## Explain Case

```text
POST /intelligence/explain-case
```

Example:

```json
{
  "business_system_id": "procurementops",
  "object_type": "purchase_requisition",
  "object_id": "PREQ-002",
  "artifact_type": "case_explanation"
}
```

Generates and stores a Gemini-backed intelligence artifact.

## Other Generation Routes

```text
POST /intelligence/summarize-governance-case
POST /intelligence/compare-remediation
```

These use the same read-only service with a different artifact type.

## Artifact Retrieval

```text
GET /intelligence/artifacts/latest
GET /intelligence/artifacts/{artifact_id}
GET /intelligence/artifacts?business_system_id=procurementops&object_id=PREQ-002
```

Artifacts are stored in MongoDB collection `agent_memory_intelligence_artifacts`.

## Safety

The intelligence API does not call ProcurementOps mutation routes or Agent BlackBox decision routes. It reads memory, calls Gemini, validates the explanation, and stores the result.

