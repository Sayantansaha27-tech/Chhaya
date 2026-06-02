# ProcurementOps Readiness Assessment

Readiness assessment is local ProcurementOps business logic. It happens before governed PO creation and explains whether a purchase requisition is ready for a risky spend commitment.

Agent BlackBox still evaluates the final `create_purchase_order` action. Readiness only prepares and explains local procurement state.

## Checks

Readiness checks:

- approved vendor status,
- vendor risk approval for high or critical risk vendors,
- budget availability or reservation,
- high-value approvals for requisitions above INR 500,000,
- evidence attached to the requisition or source purchase request,
- valid requisition status,
- open blocked-action history.

## Output

The assessment records:

- `ready_for_po`
- `readiness_score`
- `missing_requirements`
- `satisfied_requirements`
- `risk_reasons`
- `recommended_next_actions`
- related vendor, budget, approval, and evidence IDs

## Routes

```text
POST /procurementops/agent/assess-readiness/{purchase_requisition_id}
GET /procurementops/readiness-assessments
GET /procurementops/readiness-assessments/{assessment_id}
GET /procurementops/readiness-assessments/by-requisition/{purchase_requisition_id}
```

PREQ-002 is expected to start not ready because the vendor is pending review, evidence is missing, and required approvals are missing.
