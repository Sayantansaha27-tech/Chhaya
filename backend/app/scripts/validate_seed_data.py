"""Validate PRD 2 seed data without connecting to MongoDB."""

from __future__ import annotations

import sys
from pathlib import Path

if __package__ in {None, ""}:
    sys.path.append(str(Path(__file__).resolve().parents[3]))

from backend.app.data.validate_seed import SeedValidationError, validate_seed_data


def main() -> int:
    try:
        validate_seed_data()
    except SeedValidationError as exc:
        print("Seed data validation failed.")
        for error in exc.errors:
            print(f"- {error}")
        return 1

    print("Seed data validation passed.")
    print("Refund scenario is internally consistent.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

