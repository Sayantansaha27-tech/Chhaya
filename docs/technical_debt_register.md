# Agent BlackBox Technical Debt Register

## Metadata

- Product: Agent BlackBox
- Phase: PRD 19 / Phase 19
- Date: 2026-05-23
- Scope: Current technical debt after PRD 18

Severity scale:

- Critical: likely to block the next major platform step or cause architectural regression.
- High: should be addressed before business-system implementation or public integration.
- Medium: important but can wait until after the next cleanup gate.
- Low: cleanup or maintainability improvement.

## Debt Table

PRD 20 resolved or reduced several PRD 19 debts: generated IDs, storage repository boundary, registry source boundary, schema versions, strict unknown-tool/no-policy behavior, legacy route warnings, and expanded boundary validation. Items below remain useful history; current status is noted where materially changed.

| ID | Severity | Area | Debt | Impact | Recommended Fix | Timing |
| --- | --- | --- | --- | --- | --- | --- |
| TD-001 | Resolved in PRD 20 | Core runtime | Fixed IDs in core smoke and package generation | Multiple real episodes will overwrite or collide; audit history becomes unreliable | Runtime ID provider added; deterministic provider kept for tests | Completed |
| TD-002 | Reduced in PRD 20 | Storage | Local JSON is the only active persistence | No concurrency, query, indexing, retention, corruption handling, or multi-user isolation | Repository interface added; durable DB still future | Before MongoDB/business scale |
| TD-003 | Reduced in PRD 20 | Registries | Registries are local seed/in-memory only | Cannot register real agents/tools/policies durably | Registry source abstraction added; durable registry persistence still future | Before real integration registration |
| TD-004 | High | Integration SDK | Adapter/agent/tool/policy registration returns accepted but `stored=false` | Developers may assume registrations persist when they do not | Rename as validation-only or implement local registry persistence | Before business systems |
| TD-005 | Resolved in PRD 20 | Policy engine | Unknown tool behavior and no-policy behavior are not production-hardened | A missing policy can become `allow_with_warning`; unknown tools can be auto-registered in integration evaluation | Unknown tools require registration; high-risk/side-effect no-policy attempts fail closed | Completed |
| TD-006 | Reduced in PRD 20 | API surface | Legacy `/demo/*` and `/episodes/*` routes remain mounted | New developers may use legacy proof-flow routes by mistake | Runtime legacy warnings added; route relocation/feature flag still optional future cleanup | Before public deployment |
| TD-007 | High | Frontend | Legacy refund demo components/types remain in active frontend tree | Search and maintenance noise; future UI work may accidentally resurrect demo assumptions | Move legacy components/types under `frontend/legacy` or remove once compatibility is no longer needed | Before major UI expansion |
| TD-008 | High | Risk engine | Risk taxonomy trigger conditions are descriptive strings, not executable definitions | Risk detection is not fully definition-driven | Add small trigger evaluator or document risk engine as code-driven with taxonomy metadata | Before complex policies |
| TD-009 | Medium | Failure engine | Failure taxonomy is underused | Multiple failure types exist but runtime emits one main finding | Map risk clusters to failure taxonomy entries | After cleanup gate |
| TD-010 | Medium | Control lifecycle | Safety controls are generated but not verified | Control status cannot progress meaningfully beyond `generated_unverified` | Add verification lifecycle and evidence of satisfaction | Before production governance claims |
| TD-011 | Resolved in PRD 20 | Audit package | No schema/package version field | Future package changes may break stored audit reads | Schema versions added to major artifacts; migration policy still future | Completed |
| TD-012 | Medium | Audit retrieval | Latest package uses filesystem modification time | Latest can be surprising after tests/examples run | Store created_at index/manifest or query by package metadata | Before multiple sources |
| TD-013 | Medium | SDK client | `base_url` exists but client is local-mode only | Developers cannot use it as a real HTTP SDK yet | Implement HTTP mode or split `LocalBlackBoxClient` and `HttpBlackBoxClient` | Before external developer release |
| TD-014 | Medium | API contracts | No generated OpenAPI client or schema contract tests | Frontend/API drift could grow | Add contract snapshots or typed client generation | Before deployment |
| TD-015 | Resolved in PRD 20 | Boundary validation | Future `business_systems/*` rules are documented but not enforced | Business systems may import core internals directly | Validator now checks `business_systems/` when present and skips gracefully when absent | Completed |
| TD-016 | Medium | Deployment | No Docker/Cloud Run/process config | App is local-only despite passing builds | Add deployment plan and runtime config after platform cleanup | Later |
| TD-017 | Medium | Auth | No auth/API key enforcement | Guardrail endpoints would be open if deployed | Add minimal API key or service-token model before deployment | Later |
| TD-018 | Medium | Observability | No structured logs/trace IDs for governance evaluation | Hard to debug production decisions | Add request IDs, episode IDs, structured log events | Before deployment |
| TD-019 | Low | Docs | Older backend docs still explain refund-era modules in detail | Good for history but noisy for product docs | Add stronger legacy banner to refund-era docs or move under legacy docs | Can wait |
| TD-020 | Low | Repo hygiene | Generated `__pycache__`, `.next`, and `node_modules` exist in workspace though ignored | Local noise; not architecturally harmful | Clean before packaging or first commit if desired | Can wait |

## Highest Priority Debt

The top five debts to address before building business systems:

1. TD-001: fixed IDs.
2. TD-002: storage repository abstraction.
3. TD-003: registry persistence/source abstraction.
4. TD-005: strict unknown/no-policy semantics.
5. TD-006: legacy route isolation.

## Debt That Can Wait

These should not block the next cleanup phase:

- production deployment,
- auth,
- MongoDB/MCP,
- narrative Gemini audit reports,
- real Odoo/Stripe connectors,
- full policy DSL,
- full frontend admin console.

## Cleanup Principle

Do not solve all debt at once. The next cleanup phase should focus only on debt that prevents safe business-system integration:

```text
stable IDs
+ repository boundaries
+ registry source abstraction
+ strict guardrail semantics
+ legacy isolation
+ boundary checks
```
