# Browser QA + UI Polish Report

## Phase

- Product: Agent BlackBox
- Phase: PRD 18 / Phase 18
- Phase name: Browser QA + UI Polish + Product Experience Hardening
- Date: 2026-05-23
- Status: Completed

## Browser And Tool Availability

Browser QA was performed with the Codex in-app browser against the local frontend at `http://localhost:3000`.

Local services used:

- Backend: `./venv/bin/python -m uvicorn backend.app.api.main:app --host 127.0.0.1 --port 8000`
- Frontend: `npm run dev` from `frontend/`

Screenshot capture was attempted, but the browser screenshot command timed out on `Page.captureScreenshot`. The QA pass therefore used DOM snapshots, browser console logs, computed layout checks, viewport overrides, and real button/drawer interactions.

## What Was Tested

- Initial page load and product identity
- Core health, registry status, integration health, and audit package boot flow
- `Run Governance Evaluation`
- Action attempt row update
- Action attempt detail drawer open and close
- Governance decision panel
- Risk signals panel
- Safety controls panel
- Audit package metadata
- Evidence summary and audit readiness
- Raw JSON inspector open state
- `Evaluate Example Tool Attempt`
- Odoo-style and Stripe-style integration example labels
- Backend offline state
- Browser console warnings/errors
- Responsive behavior at 1280 px, 820 px, and 390 px viewport widths

## Issues Found

1. The browser console reported a duplicate React key warning in the sidebar.
   - Root cause: `Agents` and `Tools` shared the same `href` and `Sidebar` used `href` as the React key.

2. Narrow viewport navigation was structurally weak.
   - Root cause: the desktop sidebar is hidden below the large breakpoint, but no mobile command navigation was rendered in the top bar.

3. The raw CoreGovernancePackage JSON was open by default.
   - Impact: the audit section could become visually dominated by raw JSON instead of the audit summary.

4. Audit readiness was too coarse.
   - Root cause: readiness rows inferred decision, risk, and control availability from generic raw JSON availability instead of the actual package fields.

5. Progress bars had visible labels, but no progressbar ARIA semantics.

## Fixes Applied

- Fixed sidebar React keys by using a label-plus-href key.
- Added a mobile horizontal command navigation in the top bar.
- Kept the main governance package JSON inspector collapsed by default.
- Updated audit readiness checks to use actual package evidence:
  - governance decision,
  - risk signals,
  - safety controls,
  - replay request,
  - replay verification status.
- Added progressbar ARIA attributes to the shared progress component.
- Marked decorative badge dots as `aria-hidden`.
- Added subtle card transition polish for hover/focus visual feel.

## Browser QA Results

Initial load:

- Page title: `Agent BlackBox`
- Product surface: Agent Governance Command Center
- Console after reload: no warnings or errors
- Duplicate React key warning after fix: 0

Core evaluation:

- `Run Governance Evaluation` completed.
- `EP-0001`, `TA-0001`, and `GBP-0001` rendered.
- Decision rendered as `BLOCK OR REQUIRE CONTROLS`.
- Risk signals, safety controls, and audit evidence rendered.

Drawer:

- Action attempt detail drawer opened.
- Drawer close button worked.
- Drawer transitioned from `translate-x-0` to `translate-x-full` after close.

JSON inspector:

- Full CoreGovernancePackage JSON is collapsed by default.
- Opening the inspector revealed `package_id` and `governance_decision` JSON fields.

Integration example:

- `Evaluate Example Tool Attempt` completed.
- `TA-STRIPE-0001` and `stripe_create_refund` rendered.
- Integration cards are labeled `EXAMPLE ONLY` and `NO EXTERNAL CALL`.
- No real external API call was made.

Backend offline:

- Stopping the backend and refreshing the UI produced:
  - `CORE RUNTIME OFFLINE`,
  - `INTEGRATION SDK OFFLINE`,
  - `Backend unavailable`,
  - retry action,
  - neutral empty metric values.

## Responsive QA

Viewport checks:

| Viewport | Horizontal overflow | Run button visible | Audit panel visible | Mobile nav |
| --- | --- | --- | --- | --- |
| 1280 x 800 | No | Yes | Yes | Hidden |
| 820 x 900 | No | Yes | Yes | Visible |
| 390 x 844 | No | Yes | Yes | Visible |

No horizontal page overflow was detected at the checked desktop, tablet, or mobile widths.

## Accessibility And Duotone-Friendly Notes

- Statuses remain text-labeled rather than color-only.
- Key labels include `BLOCK OR REQUIRE CONTROLS`, `CAN EXECUTE: NO`, `AVAILABLE`, `UNAVAILABLE`, `NOT CONNECTED`, `NOT STARTED`, `EXAMPLE ONLY`, and `NO EXTERNAL CALL`.
- Progress bars now expose progressbar semantics and numeric values.
- Badge decorative dots are hidden from assistive technology.
- Integration examples explicitly say example-only and no external call.

## Motion And Interaction Notes

- Drawer transition is smooth and stateful.
- Progress bars animate through existing CSS transition.
- Cards now have subtle hover transition polish.
- No slow, bouncy, or decorative animation was added.

## Deferred

- Screenshot capture through the in-app browser timed out, so visual verification is documented through DOM, console, and viewport evidence rather than attached screenshots.
- Legacy refund demo components still exist in the repository for historical compatibility, but they are not rendered by the active Command Center page.
- The UI still depends on local JSON audit storage; production persistence remains intentionally deferred.
- The mobile layout is usable and avoids overflow, but a future phase could add a fully collapsible sidebar if the app grows more sections.

## Validation Commands

- `npm run typecheck`: passed.
- `npm test`: passed.
- `npm run build`: passed.
- `./venv/bin/python -m unittest discover backend/tests`: passed.
- `./venv/bin/python -m compileall backend`: passed.
- `./venv/bin/python scripts/validate_boundaries.py`: passed.
- `./venv/bin/python -m backend.app.scripts.run_core_blackbox_smoke`: passed.
- `./venv/bin/python -m backend.app.scripts.run_integration_sdk_smoke`: passed.
- `python3 -m json.tool graphify/project_graph.json`: passed.

## Out Of Scope Confirmation

- No RefundOps, ProcurementOps, ClaimsOps, FinanceOps, or other business system was built.
- No scenarios or scenario UI were built.
- No MongoDB/MCP integration was added.
- No deployment or authentication was added.
- No real Odoo, Stripe, or external API calls were added.
- `/demo/*` remains non-primary and is not used by the active Command Center page.
