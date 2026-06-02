#!/usr/bin/env python3
"""Fetch or build an Agent BlackBox audit package.

Default dry-run-safe mode builds a local core governance package. Use --http to
fetch the latest package from the running FastAPI backend.
"""

from __future__ import annotations

import argparse
import json
import sys
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from backend.app.blackbox_core.runtime import run_core_governance_smoke


def fetch_local_package() -> dict:
    package = run_core_governance_smoke(save=False)
    return package.model_dump(mode="json")


def fetch_http_package(base_url: str) -> dict:
    with urllib.request.urlopen(f"{base_url.rstrip('/')}/core/governance-packages/latest", timeout=10) as response:
        return json.loads(response.read().decode("utf-8"))


def print_package(package: dict) -> None:
    decision = package.get("governance_decision") or {}
    print("Agent BlackBox audit package")
    print(f"Package ID: {package['package_id']}")
    print(f"Episode ID: {package['episode']['episode_id']}")
    print(f"Decision: {decision.get('decision')}")
    print(f"Risk count: {len(package.get('risk_signals', []))}")
    print(f"Control count: {len(package.get('safety_controls', []))}")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--dry-run", action="store_true", help="Build a local package without HTTP.")
    parser.add_argument("--http", action="store_true", help="Fetch latest package from FastAPI.")
    parser.add_argument("--base-url", default="http://localhost:8000")
    args = parser.parse_args()

    try:
        package = fetch_http_package(args.base_url) if args.http and not args.dry_run else fetch_local_package()
    except urllib.error.URLError as exc:
        print(f"HTTP package fetch failed: {exc}", file=sys.stderr)
        return 1

    print_package(package)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
