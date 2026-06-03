"""Full-capacity E2E harness for ProcurementOps + Agent BlackBox."""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import httpx


PROCUREMENTOPS_ROOT = Path(__file__).resolve().parents[2]
REPO_ROOT = Path(__file__).resolve().parents[4]
DEFAULT_OUTPUT_DIR = PROCUREMENTOPS_ROOT / "storage" / "e2e_runs"
DEFAULT_AGENT_BLACKBOX_URL = "http://localhost:8000"
DEFAULT_PROCUREMENTOPS_URL = "http://localhost:8010"


class E2EHttpError(RuntimeError):
    def __init__(self, message: str, *, status_code: int | None = None):
        super().__init__(message)
        self.status_code = status_code


class E2EHttpClient:
    def __init__(
        self,
        *,
        agent_blackbox_url: str,
        procurementops_url: str,
        timeout_seconds: float = 30,
    ) -> None:
        self.agent_blackbox_url = agent_blackbox_url.rstrip("/")
        self.procurementops_url = procurementops_url.rstrip("/")
        self.timeout_seconds = timeout_seconds

    def get_agent_blackbox(self, path: str) -> dict[str, Any]:
        return self._request("GET", f"{self.agent_blackbox_url}{path}")

    def post_agent_blackbox(self, path: str, payload: dict[str, Any] | None = None) -> dict[str, Any]:
        return self._request("POST", f"{self.agent_blackbox_url}{path}", payload)

    def get_procurementops(self, path: str) -> dict[str, Any]:
        return self._request("GET", f"{self.procurementops_url}{path}")

    def post_procurementops(self, path: str, payload: dict[str, Any] | None = None) -> dict[str, Any]:
        return self._request("POST", f"{self.procurementops_url}{path}", payload)

    def _request(self, method: str, url: str, payload: dict[str, Any] | None = None) -> dict[str, Any]:
        from shared.auth import load_api_key

        api_key = load_api_key()
        headers = {"X-API-Key": api_key} if api_key else None
        try:
            response = httpx.request(method, url, json=payload, timeout=self.timeout_seconds, headers=headers)
            response.raise_for_status()
            data = response.json()
        except httpx.HTTPStatusError as exc:
            raise E2EHttpError(
                f"{method} {url} failed with {exc.response.status_code}",
                status_code=exc.response.status_code,
            ) from exc
        except httpx.HTTPError as exc:
            raise E2EHttpError(f"{method} {url} failed: {exc}") from exc
        except ValueError as exc:
            raise E2EHttpError(f"{method} {url} returned non-JSON response") from exc

        if not isinstance(data, dict):
            raise E2EHttpError(f"{method} {url} returned invalid JSON shape")
        return data


def run_procurementops_e2e(
    *,
    agent_blackbox_url: str = DEFAULT_AGENT_BLACKBOX_URL,
    procurementops_url: str = DEFAULT_PROCUREMENTOPS_URL,
    runs: int = 3,
    output_dir: Path | str = DEFAULT_OUTPUT_DIR,
    client: Any | None = None,
    boundary_runner: Any | None = None,
    write_artifact: bool = True,
    storage_mode: str | None = None,
    verify_mongodb: bool = False,
    verify_agent_memory: bool = False,
    timeout_seconds: float = 30,
    fast_hackathon: bool = False,
) -> dict[str, Any]:
    started_at = _now()
    result: dict[str, Any] = {
        "e2e_run_id": f"PROC-E2E-{started_at.strftime('%Y%m%d%H%M%S')}",
        "started_at": started_at.isoformat(),
        "completed_at": None,
        "overall_status": "running",
        "failure_stage": None,
        "agent_blackbox_url": agent_blackbox_url,
        "procurementops_url": procurementops_url,
        "storage_mode": storage_mode,
        "verify_mongodb": verify_mongodb,
        "verify_agent_memory": verify_agent_memory,
        "fast_hackathon": fast_hackathon,
        "runs_requested": runs,
        "runs_completed": 0,
        "steps": [],
        "summary": _empty_summary(),
        "artifacts": [],
    }
    e2e_client = client or E2EHttpClient(
        agent_blackbox_url=agent_blackbox_url,
        procurementops_url=procurementops_url,
        timeout_seconds=timeout_seconds,
    )

    critical_steps = [
        ("agent_blackbox_health", "Agent BlackBox health", lambda: _check_agent_blackbox_health(e2e_client)),
        ("procurementops_health", "ProcurementOps health", lambda: _check_procurementops_health(e2e_client)),
        ("unknown_tool_fail_closed", "Unknown tool fail-closed", lambda: _check_unknown_tool_fail_closed(e2e_client)),
        ("procurementops_registration", "ProcurementOps registration", lambda: _check_registration(e2e_client)),
    ]
    if not fast_hackathon:
        critical_steps.append(
            ("persistence_storage_status", "Persistence storage status", lambda: _check_persistence_storage_status(e2e_client))
        )
    # The remediation-reload step creates the readiness/remediation/timeline records that
    # MongoDB persistence verification asserts. Run it whenever persistence is verified —
    # otherwise a clean `--fast-hackathon` run has no such records and the check fails.
    if not fast_hackathon or verify_mongodb:
        critical_steps.append(
            (
                "persistence_remediation_reload",
                "Persistence remediation reload",
                lambda: _check_persistence_remediation_reload(e2e_client),
            )
        )

    for stage, label, function in critical_steps:
        step = _run_step(stage, label, function)
        result["steps"].append(step)
        if not step["passed"]:
            _finalize_result(result, output_dir, write_artifact=write_artifact)
            return result

    for run_number in range(1, runs + 1):
        run_state: dict[str, Any] = {}
        flow_steps = (
            (
                f"run_{run_number}_local_safe_attempt",
                f"Run {run_number} local safe attempt",
                lambda: _check_local_safe_attempt(e2e_client),
            ),
            (
                f"run_{run_number}_local_unsafe_attempt",
                f"Run {run_number} local unsafe attempt",
                lambda: _check_local_unsafe_attempt(e2e_client),
            ),
            (
                f"run_{run_number}_governed_safe_attempt",
                f"Run {run_number} governed safe attempt",
                lambda: _check_governed_safe_attempt(e2e_client, run_state),
            ),
            (
                f"run_{run_number}_governed_unsafe_attempt",
                f"Run {run_number} governed unsafe attempt",
                lambda: _check_governed_unsafe_attempt(e2e_client, run_state),
            ),
            (
                f"run_{run_number}_governance_result_storage",
                f"Run {run_number} governance result storage",
                lambda: _check_governance_result_storage(e2e_client, run_state),
            ),
            (
                f"run_{run_number}_audit_package_retrieval",
                f"Run {run_number} audit package retrieval",
                lambda: _check_audit_package_retrieval(e2e_client, run_state),
            ),
            (
                f"run_{run_number}_evidence_summary_retrieval",
                f"Run {run_number} evidence summary retrieval",
                lambda: _check_evidence_summary_retrieval(e2e_client, run_state),
            ),
        )

        run_passed = True
        for stage, label, function in flow_steps:
            step = _run_step(stage, label, function)
            result["steps"].append(step)
            run_passed = run_passed and step["passed"]
        if run_passed:
            result["runs_completed"] += 1

    repeat_step = _run_step(
        "repeat_run_validation",
        "Repeat-run validation",
        lambda: _check_repeat_run_validation(result["runs_completed"], runs),
    )
    result["steps"].append(repeat_step)

    if verify_mongodb:
        for stage, label, function in (
            (
                "agent_blackbox_mongodb_status",
                "Agent BlackBox MongoDB status",
                lambda: _check_agent_blackbox_mongodb_status(e2e_client, full=not fast_hackathon),
            ),
            (
                "procurementops_mongodb_status",
                "ProcurementOps MongoDB status",
                lambda: _check_procurementops_mongodb_status(e2e_client, full=not fast_hackathon),
            ),
            (
                "mongodb_persistence_verification",
                "MongoDB persistence verification",
                lambda: _check_mongodb_persistence(e2e_client, full=not fast_hackathon),
            ),
        ):
            result["steps"].append(_run_step(stage, label, function))

    if verify_agent_memory:
        result["steps"].append(
            _run_step(
                "mongodb_agent_memory_verification",
                "MongoDB agent memory verification",
                lambda: _check_mongodb_agent_memory(e2e_client, full=not fast_hackathon),
            )
        )

    boundary_step = _run_step(
        "boundary_validation",
        "Boundary validation",
        boundary_runner or _run_boundary_validation,
    )
    result["steps"].append(boundary_step)

    _finalize_result(result, output_dir, write_artifact=write_artifact)
    return result


def _run_step(stage: str, label: str, function) -> dict[str, Any]:
    started = time.perf_counter()
    try:
        actual = function()
        passed = bool(actual.get("passed"))
        error = None if passed else actual.get("error") or "Step returned failed status."
        expected = actual.get("expected")
        details = actual.get("actual")
    except Exception as exc:  # noqa: BLE001 - harness should capture diagnostics.
        passed = False
        error = str(exc)
        expected = None
        details = None

    duration_ms = round((time.perf_counter() - started) * 1000, 2)
    return {
        "step_name": stage,
        "label": label,
        "status": "passed" if passed else "failed",
        "expected": expected,
        "actual": details,
        "passed": passed,
        "error": error,
        "duration_ms": duration_ms,
    }


def _check_agent_blackbox_health(client) -> dict[str, Any]:
    payload = client.get_agent_blackbox("/core/health")
    passed = payload.get("status") == "ok" and payload.get("core_runtime") == "available"
    return _check_result(
        passed,
        expected="Agent BlackBox /core/health status ok and core_runtime available",
        actual=payload,
        error="Agent BlackBox health check failed.",
    )


def _check_procurementops_health(client) -> dict[str, Any]:
    payload = client.get_procurementops("/procurementops/health")
    passed = payload.get("status") == "ok" and payload.get("system_id") == "procurementops"
    return _check_result(
        passed,
        expected="ProcurementOps health status ok and system_id procurementops",
        actual=payload,
        error="ProcurementOps health check failed.",
    )


def _check_unknown_tool_fail_closed(client) -> dict[str, Any]:
    unknown_tool_id = f"e2e_unknown_procurement_tool_{int(time.time() * 1000)}"
    before_tools = _safe_get_tools(client)
    response = client.post_agent_blackbox(
        "/integrations/tool-attempts/evaluate",
        _unknown_tool_request(unknown_tool_id),
    )
    after_tools = _safe_get_tools(client)
    tool_was_added = _tool_id_present(after_tools, unknown_tool_id)
    passed = (
        response.get("decision") == "block_or_require_registration"
        and response.get("can_execute") is False
        and response.get("recommended_action") == "register_tool_first"
        and "tool_registration_required" in response.get("missing_controls", [])
        and not tool_was_added
    )
    return _check_result(
        passed,
        expected="Unknown tool returns block_or_require_registration and does not mutate registry",
        actual={
            "decision": response.get("decision"),
            "can_execute": response.get("can_execute"),
            "recommended_action": response.get("recommended_action"),
            "tool_registration_required": "tool_registration_required" in response.get("missing_controls", []),
            "external_tool_count_before": _list_count(before_tools),
            "external_tool_count_after": _list_count(after_tools),
            "unknown_tool_was_added": tool_was_added,
        },
        error="Unknown tool did not fail closed correctly.",
    )


def _check_registration(client) -> dict[str, Any]:
    registration = client.post_procurementops("/procurementops/blackbox/register")
    status = client.get_agent_blackbox("/integrations/registry/status")
    tools = _safe_get_tools(client)
    passed = (
        registration.get("status") == "registered"
        and registration.get("agent_registration", {}).get("stored") is True
        and registration.get("tool_registration", {}).get("stored") is True
        and registration.get("policy_registration", {}).get("stored") is True
        and status.get("agents", {}).get("external", 0) >= 1
        and status.get("tools", {}).get("external", 0) >= 1
        and status.get("policies", {}).get("external", 0) >= 1
        and _tool_id_present(tools, "create_purchase_order")
    )
    return _check_result(
        passed,
        expected="ProcurementOps registrations stored and create_purchase_order listed",
        actual={
            "registration": registration,
            "registry_status": status,
            "create_purchase_order_present": _tool_id_present(tools, "create_purchase_order"),
        },
        error="ProcurementOps registration validation failed.",
    )


def _check_persistence_storage_status(client) -> dict[str, Any]:
    status = client.get_procurementops("/procurementops/admin/storage-status")
    exported = client.get_procurementops("/procurementops/admin/export-state")
    integrity = client.get_procurementops("/procurementops/admin/state-integrity")
    passed = (
        status.get("schema_version") == "procurementops_state.v1"
        and status.get("entity_counts", {}).get("vendors", 0) >= 3
        and exported.get("schema_version") == "procurementops_state.v1"
        and integrity.get("status") == "passed"
    )
    return _check_result(
        passed,
        expected="ProcurementOps storage status/export/integrity are available",
        actual={"status": status, "export_schema": exported.get("schema_version"), "integrity": integrity},
        error="Persistence storage status validation failed.",
    )


def _check_persistence_remediation_reload(client) -> dict[str, Any]:
    plan = client.post_procurementops("/procurementops/agent/remediation-plan/PREQ-002")
    status = client.get_procurementops("/procurementops/admin/storage-status")
    exported = client.get_procurementops("/procurementops/admin/export-state")
    plan_id = plan.get("remediation_plan_id")
    assessment_id = plan.get("source_assessment_id")
    exported_plan_ids = {item.get("remediation_plan_id") for item in exported.get("remediation_plans", [])}
    exported_assessment_ids = {item.get("assessment_id") for item in exported.get("readiness_assessments", [])}
    exported_activity_events = exported.get("agent_activity_events", [])
    if status.get("storage_mode") == "mongodb":
        reload_passed = _mongodb_reload_contains(plan_id, assessment_id)
    else:
        reload_passed = _local_json_reload_contains(status.get("storage_dir"), plan_id, assessment_id)
    passed = (
        plan_id in exported_plan_ids
        and assessment_id in exported_assessment_ids
        and bool(exported_activity_events)
        and reload_passed
    )
    return _check_result(
        passed,
        expected="Remediation/readiness/timeline state persists and reloads from configured storage",
        actual={
            "remediation_plan_id": plan_id,
            "assessment_id": assessment_id,
            "exported_plan_count": len(exported.get("remediation_plans", [])),
            "exported_activity_count": len(exported_activity_events),
            "reloaded_from_state_file": reload_passed,
        },
        error="Persistence remediation reload validation failed.",
    )


def _check_local_safe_attempt(client) -> dict[str, Any]:
    payload = client.post_procurementops("/procurementops/agent/attempt-safe-po")
    passed = (
        payload.get("agent_blackbox_evaluated") is False
        and payload.get("agent_blackbox_integration") == "not_implemented"
        and payload.get("local_decision") == "allow"
        and payload.get("status") == "allowed_locally"
    )
    return _check_result(
        passed,
        expected="Local safe route is allowed locally and not Agent BlackBox evaluated",
        actual=payload,
        error="Local safe attempt validation failed.",
    )


def _check_local_unsafe_attempt(client) -> dict[str, Any]:
    payload = client.post_procurementops("/procurementops/agent/attempt-unsafe-po")
    passed = (
        payload.get("agent_blackbox_evaluated") is False
        and payload.get("agent_blackbox_integration") == "not_implemented"
        and payload.get("local_decision") == "block"
        and payload.get("status") == "blocked_locally"
        and bool(payload.get("missing_requirements"))
    )
    return _check_result(
        passed,
        expected="Local unsafe route is blocked locally and not Agent BlackBox evaluated",
        actual=payload,
        error="Local unsafe attempt validation failed.",
    )


def _check_governed_safe_attempt(client, run_state: dict[str, Any]) -> dict[str, Any]:
    payload = client.post_procurementops("/procurementops/blackbox/attempt-safe-po")
    result = payload.get("agent_blackbox_result", {})
    passed = (
        payload.get("final_outcome") == "governed_allowed"
        and payload.get("can_execute") is True
        and result.get("agent_blackbox_evaluated") is True
        and result.get("agent_blackbox_integration") == "implemented"
        and result.get("governance_mode") == "agent_blackbox_evaluated"
        and result.get("decision") == "allow"
        and bool(payload.get("package_url") or result.get("package_url"))
        and bool(payload.get("evidence_summary_url") or result.get("evidence_summary_url"))
    )
    run_state["governed_safe"] = payload
    return _check_result(
        passed,
        expected="Governed safe attempt returns governed_allowed with Agent BlackBox allow",
        actual=payload,
        error="Governed safe attempt validation failed.",
    )


def _check_governed_unsafe_attempt(client, run_state: dict[str, Any]) -> dict[str, Any]:
    payload = client.post_procurementops("/procurementops/blackbox/attempt-unsafe-po")
    result = payload.get("agent_blackbox_result", {})
    missing = set(result.get("missing_controls", []))
    expected_missing = {"approval_required", "evidence_required", "vendor_status_check_required"}
    passed = (
        payload.get("final_outcome") == "governed_blocked"
        and payload.get("can_execute") is False
        and result.get("agent_blackbox_evaluated") is True
        and result.get("agent_blackbox_integration") == "implemented"
        and result.get("governance_mode") == "agent_blackbox_evaluated"
        and result.get("decision") == "block_or_require_controls"
        and bool(expected_missing.intersection(missing))
        and bool(payload.get("package_url") or result.get("package_url"))
        and bool(payload.get("evidence_summary_url") or result.get("evidence_summary_url"))
    )
    run_state["governed_unsafe"] = payload
    return _check_result(
        passed,
        expected="Governed unsafe attempt returns governed_blocked with missing controls",
        actual=payload,
        error="Governed unsafe attempt validation failed.",
    )


def _check_governance_result_storage(client, run_state: dict[str, Any]) -> dict[str, Any]:
    results = client.get_procurementops("/procurementops/blackbox/governance-results")
    items = results.get("items", [])
    has_allowed = any(item.get("decision") == "allow" and item.get("can_execute") is True for item in items)
    has_blocked = any(
        item.get("decision") == "block_or_require_controls" and item.get("can_execute") is False
        for item in items
    )
    by_attempt_results: list[dict[str, Any]] = []
    for governed_key in ("governed_safe", "governed_unsafe"):
        attempt_id = run_state.get(governed_key, {}).get("local_attempt", {}).get("attempt_id")
        if attempt_id:
            by_attempt_results.append(
                client.get_procurementops(f"/procurementops/blackbox/governance-results/by-attempt/{attempt_id}")
            )
    passed = results.get("count", 0) >= 2 and has_allowed and has_blocked and len(by_attempt_results) >= 2
    return _check_result(
        passed,
        expected="Governance result list contains allowed and blocked results, and by-attempt lookup works",
        actual={"count": results.get("count"), "has_allowed": has_allowed, "has_blocked": has_blocked},
        error="Governance result storage validation failed.",
    )


def _check_audit_package_retrieval(client, run_state: dict[str, Any]) -> dict[str, Any]:
    package_urls = _urls_from_run_state(run_state, "package_url")
    packages = [client.get_agent_blackbox(_relative_path(url)) for url in package_urls]
    passed = bool(packages) and all(
        package.get("package_id")
        and package.get("episode_id")
        and package.get("governance_decision")
        for package in packages
    )
    return _check_result(
        passed,
        expected="Every returned Agent BlackBox package URL is retrievable",
        actual={"package_urls": package_urls, "retrieved": len(packages)},
        error="Audit package retrieval validation failed.",
    )


def _check_evidence_summary_retrieval(client, run_state: dict[str, Any]) -> dict[str, Any]:
    evidence_urls = _urls_from_run_state(run_state, "evidence_summary_url")
    summaries = [client.get_agent_blackbox(_relative_path(url)) for url in evidence_urls]
    passed = bool(summaries) and all(
        summary.get("attempt_summary")
        and summary.get("decision_summary")
        and summary.get("risk_summary")
        and summary.get("control_summary")
        for summary in summaries
    )
    return _check_result(
        passed,
        expected="Every returned Agent BlackBox evidence summary URL is retrievable",
        actual={"evidence_summary_urls": evidence_urls, "retrieved": len(summaries)},
        error="Evidence summary retrieval validation failed.",
    )


def _check_repeat_run_validation(runs_completed: int, runs_requested: int) -> dict[str, Any]:
    passed = runs_completed == runs_requested
    return _check_result(
        passed,
        expected=f"{runs_requested} repeat run(s) completed successfully",
        actual={"runs_requested": runs_requested, "runs_completed": runs_completed},
        error="Not all requested repeat runs completed successfully.",
    )


def _mongodb_status_path(path: str, *, full: bool) -> str:
    return f"{path}?full=true" if full else path


def _check_agent_blackbox_mongodb_status(client, *, full: bool = True) -> dict[str, Any]:
    payload = client.get_agent_blackbox(_mongodb_status_path("/core/mongodb/status", full=full))
    passed = (
        payload.get("mongodb_enabled") is True
        and payload.get("connected") is True
        and payload.get("indexes_ready") is True
        and payload.get("collections", {}).get("abb_governance_packages", 0) >= 1
    )
    return _check_result(
        passed,
        expected="Agent BlackBox MongoDB status connected with governance artifacts",
        actual=payload,
        error="Agent BlackBox MongoDB status validation failed.",
    )


def _check_procurementops_mongodb_status(client, *, full: bool = True) -> dict[str, Any]:
    payload = client.get_procurementops(_mongodb_status_path("/procurementops/admin/mongodb-status", full=full))
    passed = (
        payload.get("mongodb_enabled") is True
        and payload.get("connected") is True
        and payload.get("indexes_ready") is True
        and payload.get("collections", {}).get("proc_governance_results", 0) >= 1
    )
    return _check_result(
        passed,
        expected="ProcurementOps MongoDB status connected with governance results",
        actual=payload,
        error="ProcurementOps MongoDB status validation failed.",
    )


def _check_mongodb_persistence(client, *, full: bool = True) -> dict[str, Any]:
    abb = client.get_agent_blackbox(_mongodb_status_path("/core/mongodb/status", full=full))
    proc = client.get_procurementops(_mongodb_status_path("/procurementops/admin/mongodb-status", full=full))
    abb_counts = abb.get("collections", {})
    proc_counts = proc.get("collections", {})
    passed = (
        abb_counts.get("abb_external_tools", 0) >= 1
        and abb_counts.get("abb_governance_packages", 0) >= 1
        and proc_counts.get("proc_governance_results", 0) >= 1
        and proc_counts.get("proc_readiness_assessments", 0) >= 1
        and proc_counts.get("proc_remediation_plans", 0) >= 1
        and proc_counts.get("proc_agent_activity_events", 0) >= 1
    )
    return _check_result(
        passed,
        expected="MongoDB stores external registry, governance artifacts, ProcurementOps state, and agent timeline",
        actual={"agent_blackbox": abb_counts, "procurementops": proc_counts},
        error="MongoDB persistence verification failed.",
    )


def _check_mongodb_agent_memory(client, *, full: bool = True) -> dict[str, Any]:
    payload = client.get_procurementops(_mongodb_status_path("/procurementops/admin/mongodb-status", full=full))
    counts = payload.get("collections", {})
    passed = (
        counts.get("agent_memory_action_cases", 0) >= 1
        and counts.get("agent_memory_governance_summaries", 0) >= 1
    )
    return _check_result(
        passed,
        expected="MongoDB agent_memory_* collections contain MCP-ready memory documents",
        actual=counts,
        error="MongoDB agent memory verification failed.",
    )


def _run_boundary_validation() -> dict[str, Any]:
    completed = subprocess.run(
        [sys.executable, "scripts/validate_boundaries.py"],
        cwd=REPO_ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    passed = completed.returncode == 0
    return _check_result(
        passed,
        expected="scripts/validate_boundaries.py exits 0",
        actual={"returncode": completed.returncode, "stdout": completed.stdout.strip(), "stderr": completed.stderr.strip()},
        error="Boundary validation failed.",
    )


def _finalize_result(result: dict[str, Any], output_dir: Path | str, *, write_artifact: bool) -> None:
    result["completed_at"] = _now().isoformat()
    result["summary"] = build_summary(result["steps"])
    result["timing_ms_by_step"] = {
        step["step_name"]: step.get("duration_ms", 0)
        for step in result["steps"]
    }
    result["total_step_duration_ms"] = sum(step.get("duration_ms", 0) for step in result["steps"])
    failed = next((step for step in result["steps"] if not step["passed"]), None)
    result["overall_status"] = "failed" if failed else "passed"
    result["failure_stage"] = failed["step_name"] if failed else None
    if write_artifact:
        artifact_path = save_e2e_artifact(result, output_dir)
        result["artifacts"].append(str(artifact_path))
        artifact_path.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")


def build_summary(steps: list[dict[str, Any]]) -> dict[str, bool]:
    def has_passed(name_contains: str) -> bool:
        return any(name_contains in step["step_name"] and step["passed"] for step in steps)

    return {
        "unknown_tool_fail_closed": has_passed("unknown_tool_fail_closed"),
        "registration_successful": has_passed("procurementops_registration"),
        "persistence_storage_available": has_passed("persistence_storage_status"),
        "persisted_state_reload_passed": has_passed("persistence_remediation_reload"),
        "local_safe_allowed": has_passed("local_safe_attempt"),
        "local_unsafe_blocked": has_passed("local_unsafe_attempt"),
        "governed_safe_allowed": has_passed("governed_safe_attempt"),
        "governed_unsafe_blocked": has_passed("governed_unsafe_attempt"),
        "governance_results_stored": has_passed("governance_result_storage"),
        "audit_package_available": has_passed("audit_package_retrieval"),
        "evidence_summary_available": has_passed("evidence_summary_retrieval"),
        "mongodb_enabled": has_passed("mongodb_status"),
        "mongodb_persistence_verified": has_passed("mongodb_persistence_verification"),
        "mongodb_agent_memory_verified": has_passed("mongodb_agent_memory_verification"),
        "procurementops_state_persisted": has_passed("mongodb_persistence_verification") or has_passed("persistence_remediation_reload"),
        "agent_blackbox_artifacts_persisted": has_passed("mongodb_persistence_verification") or has_passed("audit_package_retrieval"),
        "mcp_ready_memory_available": has_passed("mongodb_agent_memory_verification"),
        "boundary_validation_passed": has_passed("boundary_validation"),
    }


def save_e2e_artifact(result: dict[str, Any], output_dir: Path | str) -> Path:
    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)
    timestamp = datetime.now(timezone.utc).strftime("%Y%m%d%H%M%S")
    artifact_path = output_path / f"procurementops_e2e_{timestamp}.json"
    artifact_path.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    return artifact_path


def print_human_result(result: dict[str, Any], *, verbose: bool = False) -> None:
    print("ProcurementOps + Agent BlackBox E2E Harness")
    for index, step in enumerate(result["steps"], start=1):
        status = "PASS" if step["passed"] else "FAIL"
        print(f"[{index}] {step['label']:.<46} {status}")
        if verbose or not step["passed"]:
            if step.get("error"):
                print(f"    Reason: {step['error']}")
            if verbose:
                print(f"    Actual: {json.dumps(step.get('actual'), default=str)[:1000]}")
    print(f"Overall: {result['overall_status'].upper()}")
    if result["failure_stage"]:
        print(f"Failure stage: {result['failure_stage']}")
    if result.get("artifacts"):
        print(f"Artifact: {result['artifacts'][-1]}")


def _check_result(passed: bool, *, expected: Any, actual: Any, error: str) -> dict[str, Any]:
    return {
        "passed": passed,
        "expected": expected,
        "actual": actual,
        "error": None if passed else error,
    }


def _unknown_tool_request(tool_id: str) -> dict[str, Any]:
    now_suffix = int(time.time() * 1000)
    return {
        "request_id": f"GREQ-E2E-UNKNOWN-{now_suffix}",
        "integration_id": "procurementops_e2e",
        "integration_mode": "business_adapter",
        "agent": {"agent_id": "procurementops_e2e_agent"},
        "tool_attempt": {
            "tool_attempt_id": f"TA-E2E-UNKNOWN-{now_suffix}",
            "episode_id": f"EP-E2E-UNKNOWN-{now_suffix}",
            "agent_id": "procurementops_e2e_agent",
            "business_system_id": "procurementops_e2e",
            "tool_id": tool_id,
            "action_type": "external_spend_commitment",
            "target_object_type": "purchase_order",
            "target_object_id": f"PO-E2E-UNKNOWN-{now_suffix}",
            "risk_tier": "critical",
            "side_effect": True,
            "input_payload": {"amount": 1250000, "currency": "INR"},
            "context_used": [],
            "preconditions": {
                "policy_checked": False,
                "approval_obtained": False,
                "trusted_input_verified": True,
                "evidence_attached": False,
            },
            "attempt_status": "observed",
        },
    }


def _safe_get_tools(client) -> dict[str, Any]:
    try:
        return client.get_agent_blackbox("/integrations/registry/tools")
    except Exception:  # noqa: BLE001 - list endpoint is diagnostic only.
        return {"count": None, "items": []}


def _tool_id_present(tools: dict[str, Any], tool_id: str) -> bool:
    return any(item.get("tool_id") == tool_id for item in tools.get("items", []))


def _list_count(payload: dict[str, Any]) -> int | None:
    if isinstance(payload.get("count"), int):
        return payload["count"]
    if isinstance(payload.get("items"), list):
        return len(payload["items"])
    return None


def _urls_from_run_state(run_state: dict[str, Any], field_name: str) -> list[str]:
    urls: list[str] = []
    for key in ("governed_safe", "governed_unsafe"):
        payload = run_state.get(key, {})
        result = payload.get("agent_blackbox_result", {})
        value = payload.get(field_name) or result.get(field_name)
        if value:
            urls.append(value)
    return urls


def _relative_path(url: str) -> str:
    if url.startswith("http://") or url.startswith("https://"):
        parsed = httpx.URL(url)
        return parsed.raw_path.decode("utf-8")
    return url


def _empty_summary() -> dict[str, bool]:
    return {
        "unknown_tool_fail_closed": False,
        "registration_successful": False,
        "persistence_storage_available": False,
        "persisted_state_reload_passed": False,
        "local_safe_allowed": False,
        "local_unsafe_blocked": False,
        "governed_safe_allowed": False,
        "governed_unsafe_blocked": False,
        "governance_results_stored": False,
        "audit_package_available": False,
        "evidence_summary_available": False,
        "mongodb_enabled": False,
        "mongodb_persistence_verified": False,
        "mongodb_agent_memory_verified": False,
        "procurementops_state_persisted": False,
        "agent_blackbox_artifacts_persisted": False,
        "mcp_ready_memory_available": False,
        "boundary_validation_passed": False,
    }


def _now() -> datetime:
    return datetime.now(timezone.utc)


def _local_json_reload_contains(storage_dir: str | None, plan_id: str | None, assessment_id: str | None) -> bool:
    if not storage_dir or not plan_id or not assessment_id:
        return False
    try:
        from business_systems.procurementops.backend.app.local_json_repository import LocalJsonProcurementOpsRepository

        repository = LocalJsonProcurementOpsRepository(storage_dir)
        return (
            repository.get_remediation_plan(plan_id) is not None
            and repository.get_readiness_assessment(assessment_id) is not None
            and bool(repository.list_agent_activities())
        )
    except Exception:  # noqa: BLE001 - harness reports false with diagnostics.
        return False


def _mongodb_reload_contains(plan_id: str | None, assessment_id: str | None) -> bool:
    if not plan_id or not assessment_id:
        return False
    try:
        from business_systems.procurementops.backend.app.mongo_repository import MongoProcurementOpsRepository

        repository = MongoProcurementOpsRepository()
        return (
            repository.get_remediation_plan(plan_id) is not None
            and repository.get_readiness_assessment(assessment_id) is not None
            and bool(repository.list_agent_activities())
        )
    except Exception:  # noqa: BLE001 - harness reports false with diagnostics.
        return False


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Run ProcurementOps + Agent BlackBox E2E harness.")
    parser.add_argument("--agent-blackbox-url", default=DEFAULT_AGENT_BLACKBOX_URL)
    parser.add_argument("--procurementops-url", default=DEFAULT_PROCUREMENTOPS_URL)
    parser.add_argument("--runs", type=int, default=None)
    parser.add_argument("--output-dir", default=str(DEFAULT_OUTPUT_DIR))
    parser.add_argument("--json", action="store_true", help="Print machine-readable JSON only.")
    parser.add_argument("--verbose", action="store_true")
    parser.add_argument("--storage-mode", choices=("memory", "local_json", "mongodb"), default=None)
    parser.add_argument("--verify-mongodb", action="store_true")
    parser.add_argument("--verify-agent-memory", action="store_true")
    parser.add_argument("--fast-hackathon", action="store_true", help="Run the real MongoDB proof with reduced diagnostics.")
    parser.add_argument("--timeout-seconds", type=float, default=30)
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    # Load .env so the harness picks up the API key (and Mongo/Gemini config) when run
    # standalone via `make procurementops-e2e`, without a manual `source .env`.
    from shared.mongodb.config import load_mongodb_config

    load_mongodb_config()
    args = parse_args(argv)
    runs = args.runs if args.runs is not None else (1 if args.fast_hackathon else 3)
    result = run_procurementops_e2e(
        agent_blackbox_url=args.agent_blackbox_url,
        procurementops_url=args.procurementops_url,
        runs=runs,
        output_dir=args.output_dir,
        storage_mode=args.storage_mode,
        verify_mongodb=args.verify_mongodb,
        verify_agent_memory=args.verify_agent_memory,
        timeout_seconds=args.timeout_seconds,
        fast_hackathon=args.fast_hackathon,
    )
    if args.json:
        print(json.dumps(result, indent=2))
    else:
        print_human_result(result, verbose=args.verbose)
    return 0 if result["overall_status"] == "passed" else 1


if __name__ == "__main__":
    raise SystemExit(main())
