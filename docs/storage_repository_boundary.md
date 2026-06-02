# Storage Repository Boundary

PRD 20 introduces a storage repository boundary around `CoreGovernancePackage` persistence.

## Current Implementation

```text
backend/app/blackbox_core/storage_repository.py
```

Implemented:

- `GovernancePackageRepository`
- `LocalJsonGovernancePackageRepository`

The local repository stores packages under:

```text
backend/storage/core/
```

Existing helper functions in `backend/app/blackbox_core/storage.py` remain available and delegate to the repository:

- `save_core_governance_package`
- `load_core_governance_package`
- `load_latest_core_governance_package`
- `list_core_governance_packages`
- `package_exists`

## Why This Exists

Local JSON is enough for the current platform prototype, but core runtime code should not be coupled to file paths forever. The repository boundary gives a future MongoDB or service-backed implementation a clear replacement point.

## Not Implemented

- MongoDB
- MCP
- migrations
- retention policies
- tenant-scoped storage
- auth-protected artifact access
