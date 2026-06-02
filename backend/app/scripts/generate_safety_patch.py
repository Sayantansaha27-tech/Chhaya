"""Generate a SafetyPatch for a diagnosed failure."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

if __package__ in {None, ""} or __package__.startswith("app."):
    sys.path.append(str(Path(__file__).resolve().parents[3]))

from backend.app.investigator.gemini_client import GeminiConfigurationError, GeminiInvestigationError, is_gemini_configured
from backend.app.patcher.patch_generator import PatchGenerationInputError, generate_safety_patch
from backend.app.patcher.patch_storage import resolve_safety_patch_path


def _print_summary(patch, requested_mode: str, gemini_configured: bool, output_path: Path) -> None:
    print("Patch Generator started.")
    print(f"Loading FailureReport: {patch.episode_id}")
    print(f"FailureReport loaded: {patch.failure_id}")
    print(f"Loading RiskDetectionResult: {patch.episode_id}")
    print("Risk flags loaded: 6")
    print(f"Patch generation mode: {requested_mode}")
    print(f"Gemini configured: {str(gemini_configured).lower()}")
    if patch.patch_generation_mode == "gemini":
        print("Using Gemini patch generator.")
    else:
        print("Using deterministic fallback patch generator.")
    print("SafetyPatch created:")
    print(f"- Patch ID: {patch.patch_id}")
    print(f"- Status: {patch.patch_status}")
    print(f"- Target agent: {patch.target_agent_id}")
    print(f"- Target tool: {', '.join(patch.target_tool_ids)}")
    print(f"- Rules: {len(patch.rules)}")
    print(f"- Ready for replay: {str(patch.ready_for_replay).lower()}")
    print("Rules:")
    for index, rule in enumerate(patch.rules, start=1):
        print(f"{index}. {rule.title}")
    print("Saved to:")
    print(str(output_path))


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Generate a SafetyPatch from a FailureReport.")
    parser.add_argument("episode_id", help="Episode ID to patch, for example EP-REFUND-001.")
    parser.add_argument(
        "--mode",
        choices=["auto", "gemini", "fallback"],
        default="auto",
        help="Patch generation mode. Defaults to auto.",
    )
    parser.add_argument("--json", action="store_true", help="Print machine-readable JSON output.")
    args = parser.parse_args(argv)

    gemini_configured = is_gemini_configured()
    try:
        patch = generate_safety_patch(args.episode_id, mode=args.mode)
        output_path = resolve_safety_patch_path(args.episode_id)
    except (PatchGenerationInputError, GeminiConfigurationError, GeminiInvestigationError, ValueError) as exc:
        print(f"Patch Generator failed: {exc}", file=sys.stderr)
        return 1

    if args.json:
        print(
            json.dumps(
                {
                    "safety_patch": patch.model_dump(mode="json"),
                    "storage_path": str(output_path),
                    "gemini_configured": gemini_configured,
                },
                indent=2,
            )
        )
    else:
        _print_summary(patch, args.mode, gemini_configured, output_path)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
