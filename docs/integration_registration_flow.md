# Integration Registration Flow

PRD 24 enables a generic external registration flow.

```text
External system registers agent
-> External system registers tool
-> External system registers policy
-> External system submits tool attempt
-> Agent BlackBox loads default registries + active external JSON registries
-> Governance engine evaluates known tool against registered policies
-> Audit package is stored
```

## Before Registration

An unknown high-risk or side-effect tool fails closed:

```text
decision = block_or_require_registration
recommended_action = register_tool_first
can_execute = false
```

Unknown attempts do not mutate the registry.

## After Registration With Missing Controls

A registered tool with an applicable policy and missing controls should fail for controls:

```text
decision = block_or_require_controls
can_execute = false
```

## After Registration With Controls Satisfied

If all required controls are satisfied:

```text
decision = allow
recommended_action = execute
can_execute = true
```

External policy controls can use the built-in generic control mappings or a same-id boolean precondition. For example, an external policy requiring `vendor_risk_approval_required` is satisfied when the submitted tool attempt includes `"vendor_risk_approval_required": true`.

## Current Limits

- Registry storage is local JSON.
- No reset endpoint exists.
- No auth or tenant isolation exists.
- Adapter manifest registration remains separate from tool/policy registration.
- No business-system-specific registrations are hardcoded into Agent BlackBox.
