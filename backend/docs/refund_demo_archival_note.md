# Refund Demo Archival Note

The refund demo was the original proof-of-concept for Agent BlackBox.

It proved the loop:

```text
agent failure -> trace -> risks -> investigation -> patch -> replay
```

But it is no longer the core product path.

## Current Status

The old refund files remain in the repository as legacy proof/demo code. They are not deleted in PRD 12.1 because removing them aggressively would create unnecessary churn.

The new core runtime lives under:

```text
backend/app/blackbox_core/
```

The new core smoke command is:

```bash
venv/bin/python -m backend.app.scripts.run_core_blackbox_smoke
```

## Architectural Rule

Do not make future core architecture decisions to preserve refund demo compatibility.

The priority is:

```text
Clean Agent BlackBox core > old refund demo compatibility
```

Mini RefundOps may be built later as a separate business-system integration, not as the core runtime.
