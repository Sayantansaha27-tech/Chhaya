"""Local JSON storage for FailureReport artifacts."""

from __future__ import annotations

import json
from pathlib import Path

from backend.app.data.schemas import FailureReport


DEFAULT_INVESTIGATIONS_DIR = Path(__file__).resolve().parents[2] / "storage" / "investigations"


class InvestigationStorageError(RuntimeError):
    """Raised when a FailureReport cannot be stored or retrieved."""


def resolve_failure_report_path(episode_id: str, storage_dir: str | Path | None = None) -> Path:
    base_dir = Path(storage_dir) if storage_dir else DEFAULT_INVESTIGATIONS_DIR
    return base_dir / f"{episode_id}_failure_report.json"


def save_failure_report(
    report: FailureReport,
    storage_dir: str | Path | None = None,
) -> Path:
    output_path = resolve_failure_report_path(report.episode_id, storage_dir)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(
        json.dumps(report.model_dump(mode="json"), indent=2),
        encoding="utf-8",
    )
    return output_path


def load_failure_report(
    episode_id: str,
    storage_dir: str | Path | None = None,
) -> FailureReport:
    input_path = resolve_failure_report_path(episode_id, storage_dir)
    if not input_path.exists():
        raise InvestigationStorageError(f"FailureReport not found: {input_path}")
    return FailureReport.model_validate_json(input_path.read_text(encoding="utf-8"))

