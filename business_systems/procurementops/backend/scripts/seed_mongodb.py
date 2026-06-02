"""Seed ProcurementOps MongoDB collections without destructive overwrite."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

if __package__ in {None, ""}:
    sys.path.append(str(Path(__file__).resolve().parents[4]))

from business_systems.procurementops.backend.app.mongo_repository import MongoProcurementOpsRepository


def seed_mongodb(*, force: bool = False, db=None) -> dict:
    repository = MongoProcurementOpsRepository(db=db)
    if force:
        result = repository.reset_state(allow_reset=True)
    else:
        repository.persist_all("seed_mongodb")
        result = {"status": "seeded_if_empty", "entity_counts": repository.storage_status()["entity_counts"]}
    return result


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Seed ProcurementOps MongoDB collections.")
    parser.add_argument("--force", action="store_true", help="Reset ProcurementOps MongoDB collections to seed data.")
    parser.add_argument("--json", action="store_true")
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    result = seed_mongodb(force=args.force)
    if args.json:
        print(json.dumps(result, indent=2))
    else:
        print(f"ProcurementOps MongoDB seed status: {result['status']}")
        print(json.dumps(result.get("entity_counts", {}), indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
