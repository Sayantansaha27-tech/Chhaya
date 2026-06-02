# Session Log - PRD 20 Pre-Business-System Cleanup Gate

Date: 2026-05-23

## Scope

PRD 20 hardened Agent BlackBox before standalone business systems are added.

No business systems, scenarios, MongoDB/MCP, deployment, auth, real external connectors, or frontend redesign were added.

## Implemented

- Runtime ID generation through `RuntimeIdProvider`.
- Deterministic ID generation through `DeterministicIdProvider`.
- `id_generator.py` convenience functions.
- Storage repository protocol and local JSON implementation.
- Existing storage helpers delegated to repository-backed storage.
- Registry source protocol and local seed implementation.
- Registry status includes `source_type` and `schema_version`.
- Schema version constants and schema fields on major core, evidence, registry, and integration artifacts.
- Strict governance decisions:
  - unknown tool -> `block_or_require_registration`,
  - high-risk or side-effect no-policy -> `insufficient_policy_context`,
  - low-risk non-side-effect no-policy -> `allow_with_warning`.
- Guardrail response mapping:
  - `block_or_require_registration` -> `register_tool_first`,
  - `insufficient_policy_context` -> `check_policy_first`.
- `tool_registration_control` added to control registry.
- Integration evaluation no longer silently auto-registers unknown tools.
- Legacy `/demo/*` and `/episodes/*` responses now include legacy warning metadata.
- Boundary validator expanded for frontend and future `business_systems/` rules.

## Tests Added

- `backend/tests/test_id_generation.py`
- `backend/tests/test_storage_repository.py`
- `backend/tests/test_registry_source.py`
- `backend/tests/test_schema_versions.py`
- `backend/tests/test_strict_guardrail_semantics.py`
- `backend/tests/test_legacy_route_isolation.py`

## Documentation Added

- `docs/pre_business_system_cleanup_gate.md`
- `docs/storage_repository_boundary.md`
- `docs/strict_guardrail_semantics.md`

## Validation

Validation was run for backend tests, compileall, boundary validation, core smoke, integration smoke, example dry-runs, frontend typecheck/tests/build, and project graph JSON.

## Remaining Limits

- Local JSON remains prototype-grade persistence.
- Registries still load from local seed definitions.
- SDK registration validates but does not persist definitions.
- No auth, deployment, MongoDB/MCP, or real connector exists.

## Next Phase

PRD 21 - First Standalone Business System Planning.
