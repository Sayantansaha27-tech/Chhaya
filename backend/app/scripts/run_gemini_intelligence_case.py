"""Run a live Gemini intelligence explanation for a MongoDB-backed case."""

from __future__ import annotations

import argparse
import json
import sys
from typing import Any

from backend.app.intelligence.gemini_config import load_gemini_config
from backend.app.intelligence.gemini_client import GeminiClient
from backend.app.intelligence.intelligence_memory_loader import IntelligenceMemoryLoader
from backend.app.intelligence.intelligence_models import IntelligenceCaseRequest
from backend.app.intelligence.intelligence_service import IntelligenceService
from backend.app.intelligence.intelligence_storage import IntelligenceArtifactStorage
from shared.mongodb.client import get_mongo_database, ping_database
from shared.mongodb.config import load_mongodb_config


def main(argv: list[str] | None = None) -> int:
    args = _parse_args(argv)
    request = IntelligenceCaseRequest(
        business_system_id=args.business_system_id,
        object_type=args.object_type,
        object_id=args.object_id,
        artifact_type=args.artifact_type,
        include_raw_context=args.include_raw_text,
    )
    try:
        db = get_mongo_database()
        ping_database(db)
        loader = IntelligenceMemoryLoader(db=db)
        bundle = loader.load_case_context(request)
        gemini_config = load_gemini_config()
        if bundle.context_missing:
            _emit(args, {"status": "FAIL", "reason": "MongoDB memory not found", "object_id": args.object_id})
            return 1
        if not gemini_config.configured:
            _emit(args, {"status": "FAIL", "reason": "Gemini is not configured", "model": gemini_config.model})
            return 1

        service = IntelligenceService(
            memory_loader=loader,
            gemini_client=GeminiClient(timeout_seconds=args.timeout_seconds),
            storage=IntelligenceArtifactStorage(db=db),
        )
        artifact = service.generate_case_explanation(request)
        retrieved = service.get_artifact(artifact.artifact_id)
        passed = retrieved is not None and artifact.status in {"generated", "generated_with_warnings"}
        output = {
            "status": "PASS" if passed else "FAIL",
            "artifact_id": artifact.artifact_id,
            "artifact_status": artifact.status,
            "model": artifact.gemini_model,
            "object_id": artifact.object_id,
            "source_memory_ids": artifact.source_memory_ids,
            "source_collections": artifact.source_collections,
            "decision": artifact.structured_output.get("agent_blackbox_decision"),
            "can_execute": artifact.structured_output.get("can_execute"),
            "missing_controls": artifact.structured_output.get("missing_controls", []),
            "remediation_summary": artifact.structured_output.get("remediation_summary"),
            "timeline_summary": artifact.context_summary.get("timeline_summary", []),
            "warnings": artifact.warnings,
            "reason": artifact.error,
            "retrieved": retrieved is not None,
        }
        _emit(args, output)
        return 0 if passed else 1
    except Exception as exc:  # noqa: BLE001 - CLI should return sanitized diagnostics.
        _emit(args, {"status": "FAIL", "reason": _sanitize(str(exc))})
        return 1


def _parse_args(argv: list[str] | None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Run live Gemini intelligence over MongoDB agent memory.")
    parser.add_argument("--business-system-id", default="procurementops")
    parser.add_argument("--object-type", default="purchase_requisition")
    parser.add_argument("--object-id", default="PREQ-002")
    parser.add_argument("--artifact-type", default="case_explanation")
    parser.add_argument("--timeout-seconds", type=int, default=60)
    parser.add_argument("--include-raw-text", action="store_true")
    parser.add_argument("--json", action="store_true")
    return parser.parse_args(argv)


def _emit(args: argparse.Namespace, payload: dict[str, Any]) -> None:
    if args.json:
        print(json.dumps(payload, indent=2, sort_keys=True))
        return

    if payload.get("status") == "PASS":
        print(f"Gemini Intelligence Case: {payload.get('object_id')}")
        print("MongoDB memory: found")
        print(f"Gemini model: {payload.get('model')}")
        print("Live Gemini call: passed")
        print(f"Artifact stored: {payload.get('artifact_id')}")
        print(f"Decision explained: {payload.get('decision')}")
        print("Missing controls: " + ", ".join(payload.get("missing_controls") or []))
        remediation = payload.get("remediation_summary")
        if remediation:
            print(f"Remediation summary: {remediation}")
        timeline = payload.get("timeline_summary") or []
        if timeline:
            print("Timeline: " + ", ".join(str(item) for item in timeline))
        if payload.get("warnings"):
            print("Warnings: " + "; ".join(payload["warnings"]))
        print("Status: PASS")
        return

    print("Gemini Intelligence Case: FAIL")
    print(f"Reason: {payload.get('reason', 'unknown failure')}")


def _sanitize(message: str) -> str:
    gemini_config = load_gemini_config()
    mongodb_config = load_mongodb_config()
    sanitized = message
    if gemini_config.api_key:
        sanitized = sanitized.replace(gemini_config.api_key, "****")
    if mongodb_config.uri:
        sanitized = sanitized.replace(mongodb_config.uri, mongodb_config.masked_uri or "<masked>")
    return sanitized


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
