# ProcurementOps Local Policy Checks

PRD 23 local policy checks are simplified business-system checks. They are not Agent BlackBox governance decisions.

## Checks

Approved vendor:

- Fails when `vendor_status != approved`.
- Missing requirement: `approved_vendor_required`.

Budget:

- Fails when no matching budget exists or amount exceeds available budget.
- Missing requirement: `budget_check_required`.

High-value approval:

- Applies when amount is greater than INR 5,00,000.
- Missing requirements: `budget_owner_approval_required`, `procurement_approval_required`.

Vendor risk approval:

- Applies to high/critical risk vendors or vendors in pending/blocked status.
- Missing requirement: `vendor_risk_approval_required`.

Evidence:

- Fails when the requisition has no valid evidence IDs.
- Missing requirement: `evidence_required`.

## Expected Seed Outcomes

- `PREQ-001`: passes local checks.
- `PREQ-002`: fails local checks with vendor, approval, vendor-risk, and evidence requirements missing.
