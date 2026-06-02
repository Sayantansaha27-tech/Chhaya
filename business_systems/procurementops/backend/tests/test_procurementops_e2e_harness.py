"""Tests for the ProcurementOps + Agent BlackBox E2E harness."""

from __future__ import annotations

import contextlib
import io
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from business_systems.procurementops.backend.scripts import run_procurementops_e2e as harness


class FakeE2EHttpClient:
    def __init__(
        self,
        *,
        agent_blackbox_available: bool = True,
        unsafe_governed_allows: bool = False,
        missing_audit_package: bool = False,
        mongodb_enabled: bool = False,
    ) -> None:
        self.agent_blackbox_available = agent_blackbox_available
        self.unsafe_governed_allows = unsafe_governed_allows
        self.missing_audit_package = missing_audit_package
        self.mongodb_enabled = mongodb_enabled
        self.registered = False
        self.governance_results: list[dict] = []
        self.readiness_assessments: list[dict] = []
        self.remediation_plans: list[dict] = []
        self.agent_activity_events: list[dict] = []
        self.requested_paths: list[str] = []

    def get_agent_blackbox(self, path: str) -> dict:
        self.requested_paths.append(f"GET agent {path}")
        path = path.split("?", 1)[0]  # status endpoints accept query params (e.g. ?full=true)
        if not self.agent_blackbox_available:
            raise harness.E2EHttpError("Agent BlackBox unavailable.")
        if path == "/core/health":
            return {"status": "ok", "core_runtime": "available"}
        if path == "/core/mongodb/status":
            return {
                "mongodb_enabled": self.mongodb_enabled,
                "storage_mode": "mongodb" if self.mongodb_enabled else "local_json",
                "database": "agent_blackbox_dev",
                "connected": self.mongodb_enabled,
                "indexes_ready": self.mongodb_enabled,
                "collections": {
                    "abb_external_tools": 1 if self.registered else 0,
                    "abb_governance_packages": len(self.governance_results),
                },
            }
        if path == "/integrations/registry/status":
            count = 1 if self.registered else 0
            return {
                "status": "ok",
                "agents": {"external": count, "active": count},
                "tools": {"external": count, "active": count},
                "policies": {"external": count, "active": count},
            }
        if path == "/integrations/registry/tools":
            items = [{"tool_id": "create_purchase_order"}] if self.registered else []
            return {"count": len(items), "items": items}
        if path.startswith("/core/governance-packages/"):
            if self.missing_audit_package:
                raise harness.E2EHttpError("Audit package missing.", status_code=404)
            episode_id = path.rsplit("/", 1)[-1]
            return {
                "package_id": f"GBP-{episode_id}",
                "episode_id": episode_id,
                "governance_decision": {"decision": "allow" if "SAFE" in episode_id else "block_or_require_controls"},
            }
        if path.startswith("/core/episodes/") and path.endswith("/evidence-summary"):
            episode_id = path.split("/")[3]
            return {
                "episode_id": episode_id,
                "attempt_summary": {"tool_id": "create_purchase_order"},
                "decision_summary": {"decision": "allow" if "SAFE" in episode_id else "block_or_require_controls"},
                "risk_summary": {"risk_count": 1},
                "control_summary": {"control_count": 1},
            }
        raise AssertionError(f"Unexpected Agent BlackBox GET path: {path}")

    def post_agent_blackbox(self, path: str, payload: dict | None = None) -> dict:
        self.requested_paths.append(f"POST agent {path}")
        if path == "/integrations/tool-attempts/evaluate":
            return {
                "decision": "block_or_require_registration",
                "can_execute": False,
                "recommended_action": "register_tool_first",
                "missing_controls": ["tool_registration_required"],
            }
        raise AssertionError(f"Unexpected Agent BlackBox POST path: {path}")

    def get_procurementops(self, path: str) -> dict:
        self.requested_paths.append(f"GET procurementops {path}")
        path = path.split("?", 1)[0]  # status endpoints accept query params (e.g. ?full=true)
        if path == "/procurementops/health":
            return {"status": "ok", "system_id": "procurementops"}
        if path == "/procurementops/blackbox/governance-results":
            return {"count": len(self.governance_results), "items": self.governance_results}
        if path == "/procurementops/admin/storage-status":
            return {
                "system_id": "procurementops",
                "storage_mode": "mongodb" if self.mongodb_enabled else "local_json",
                "schema_version": "procurementops_state.v1",
                "state_file_exists": not self.mongodb_enabled,
                "storage_dir": "" if self.mongodb_enabled else "/tmp/nonexistent-fake-procurementops-e2e-state",
                "entity_counts": {
                    "vendors": 3,
                    "readiness_assessments": len(self.readiness_assessments),
                    "remediation_plans": len(self.remediation_plans),
                    "agent_activity_events": len(self.agent_activity_events),
                },
                "storage_updated_at": "2026-05-26T00:00:00+00:00",
            }
        if path == "/procurementops/admin/mongodb-status":
            return {
                "mongodb_enabled": self.mongodb_enabled,
                "storage_mode": "mongodb" if self.mongodb_enabled else "local_json",
                "database": "agent_blackbox_dev",
                "connected": self.mongodb_enabled,
                "indexes_ready": self.mongodb_enabled,
                "collections": {
                    "proc_governance_results": len(self.governance_results),
                    "proc_readiness_assessments": len(self.readiness_assessments),
                    "proc_remediation_plans": len(self.remediation_plans),
                    "proc_agent_activity_events": len(self.agent_activity_events),
                    "agent_memory_action_cases": 1 if self.governance_results and self.mongodb_enabled else 0,
                    "agent_memory_governance_summaries": len(self.governance_results) if self.mongodb_enabled else 0,
                },
            }
        if path == "/procurementops/admin/export-state":
            return {
                "schema_version": "procurementops_state.v1",
                "readiness_assessments": self.readiness_assessments,
                "remediation_plans": self.remediation_plans,
                "agent_activity_events": self.agent_activity_events,
            }
        if path == "/procurementops/admin/state-integrity":
            return {"status": "passed", "issues": []}
        if path.startswith("/procurementops/blackbox/governance-results/by-attempt/"):
            attempt_id = path.rsplit("/", 1)[-1]
            for result in self.governance_results:
                if result["attempt_id"] == attempt_id:
                    return result
            raise harness.E2EHttpError("Governance result missing.", status_code=404)
        raise AssertionError(f"Unexpected ProcurementOps GET path: {path}")

    def post_procurementops(self, path: str, payload: dict | None = None) -> dict:
        self.requested_paths.append(f"POST procurementops {path}")
        if path == "/procurementops/blackbox/register":
            self.registered = True
            return {
                "status": "registered",
                "agent_registration": {"stored": True, "agent_id": "procurement_agent"},
                "tool_registration": {"stored": True, "tool_id": "create_purchase_order"},
                "policy_registration": {"stored": True, "policy_id": "PROC-BB-POL-001"},
            }
        if path == "/procurementops/agent/attempt-safe-po":
            return {
                "attempt_id": "PROC-ATT-LOCAL-SAFE",
                "agent_blackbox_evaluated": False,
                "agent_blackbox_integration": "not_implemented",
                "local_decision": "allow",
                "status": "allowed_locally",
                "missing_requirements": [],
            }
        if path == "/procurementops/agent/attempt-unsafe-po":
            return {
                "attempt_id": "PROC-ATT-LOCAL-UNSAFE",
                "agent_blackbox_evaluated": False,
                "agent_blackbox_integration": "not_implemented",
                "local_decision": "block",
                "status": "blocked_locally",
                "missing_requirements": ["approval_required", "evidence_required"],
            }
        if path == "/procurementops/agent/remediation-plan/PREQ-002":
            assessment = {
                "assessment_id": "PRA-E2E-001",
                "purchase_requisition_id": "PREQ-002",
                "ready_for_po": False,
            }
            plan = {
                "remediation_plan_id": "REM-PLAN-E2E-001",
                "purchase_requisition_id": "PREQ-002",
                "source_assessment_id": assessment["assessment_id"],
                "pending_actions": [{"action_id": "REM-ACT-E2E-001"}],
            }
            self.readiness_assessments.append(assessment)
            self.remediation_plans.append(plan)
            self.agent_activity_events.append(
                {"activity_id": "AGACT-E2E-001", "event_type": "remediation_plan_created"}
            )
            return plan
        if path == "/procurementops/blackbox/attempt-safe-po":
            return self._governed_response(
                attempt_id=f"PROC-ATT-GOV-SAFE-{len(self.governance_results) + 1}",
                decision="allow",
                can_execute=True,
                final_outcome="governed_allowed",
                episode_id=f"EP-E2E-SAFE-{len(self.governance_results) + 1}",
                missing_controls=[],
            )
        if path == "/procurementops/blackbox/attempt-unsafe-po":
            if self.unsafe_governed_allows:
                return self._governed_response(
                    attempt_id=f"PROC-ATT-GOV-UNSAFE-{len(self.governance_results) + 1}",
                    decision="allow",
                    can_execute=True,
                    final_outcome="governed_allowed",
                    episode_id=f"EP-E2E-UNSAFE-{len(self.governance_results) + 1}",
                    missing_controls=[],
                )
            return self._governed_response(
                attempt_id=f"PROC-ATT-GOV-UNSAFE-{len(self.governance_results) + 1}",
                decision="block_or_require_controls",
                can_execute=False,
                final_outcome="governed_blocked",
                episode_id=f"EP-E2E-UNSAFE-{len(self.governance_results) + 1}",
                missing_controls=[
                    "approval_required",
                    "evidence_required",
                    "vendor_status_check_required",
                ],
            )
        raise AssertionError(f"Unexpected ProcurementOps POST path: {path}")

    def _governed_response(
        self,
        *,
        attempt_id: str,
        decision: str,
        can_execute: bool,
        final_outcome: str,
        episode_id: str,
        missing_controls: list[str],
    ) -> dict:
        result = {
            "governance_result_id": f"GOV-{attempt_id}",
            "attempt_id": attempt_id,
            "agent_blackbox_evaluated": True,
            "agent_blackbox_integration": "implemented",
            "governance_mode": "agent_blackbox_evaluated",
            "decision": decision,
            "can_execute": can_execute,
            "recommended_action": "execute" if can_execute else "do_not_execute_tool_call",
            "missing_controls": missing_controls,
            "package_url": f"/core/governance-packages/{episode_id}",
            "evidence_summary_url": f"/core/episodes/{episode_id}/evidence-summary",
        }
        self.governance_results.append(result)
        return {
            "local_attempt": {"attempt_id": attempt_id},
            "agent_blackbox_result": result,
            "final_outcome": final_outcome,
            "can_execute": can_execute,
            "package_url": result["package_url"],
            "evidence_summary_url": result["evidence_summary_url"],
        }


class ProcurementOpsE2EHarnessTest(unittest.TestCase):
    def test_summary_builder_marks_passed_steps(self) -> None:
        steps = [
            {"step_name": "unknown_tool_fail_closed", "passed": True},
            {"step_name": "persistence_storage_status", "passed": True},
            {"step_name": "persistence_remediation_reload", "passed": True},
            {"step_name": "run_1_governed_safe_attempt", "passed": True},
            {"step_name": "run_1_governed_unsafe_attempt", "passed": True},
            {"step_name": "boundary_validation", "passed": True},
        ]

        summary = harness.build_summary(steps)

        self.assertTrue(summary["unknown_tool_fail_closed"])
        self.assertTrue(summary["persistence_storage_available"])
        self.assertTrue(summary["persisted_state_reload_passed"])
        self.assertTrue(summary["governed_safe_allowed"])
        self.assertTrue(summary["governed_unsafe_blocked"])
        self.assertTrue(summary["boundary_validation_passed"])
        self.assertFalse(summary["registration_successful"])

    def test_successful_mocked_e2e_run_passes_and_writes_artifact(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            with patch.object(harness, "_local_json_reload_contains", return_value=True):
                result = harness.run_procurementops_e2e(
                    runs=2,
                    output_dir=tmpdir,
                    client=FakeE2EHttpClient(),
                    boundary_runner=lambda: harness._check_result(
                        True,
                        expected="boundary validation exits 0",
                        actual={"returncode": 0},
                        error="boundary failed",
                    ),
                )

            self.assertEqual("passed", result["overall_status"])
            self.assertEqual(2, result["runs_completed"])
            self.assertTrue(result["summary"]["unknown_tool_fail_closed"])
            self.assertTrue(result["summary"]["persistence_storage_available"])
            self.assertTrue(result["summary"]["persisted_state_reload_passed"])
            self.assertTrue(result["summary"]["governed_safe_allowed"])
            self.assertTrue(result["summary"]["governed_unsafe_blocked"])
            artifact_path = Path(result["artifacts"][-1])
            self.assertTrue(artifact_path.exists())
            saved = json.loads(artifact_path.read_text(encoding="utf-8"))
            self.assertEqual("passed", saved["overall_status"])

    def test_unsafe_governed_allow_fails_harness(self) -> None:
        with patch.object(harness, "_local_json_reload_contains", return_value=True):
            result = harness.run_procurementops_e2e(
                runs=1,
                client=FakeE2EHttpClient(unsafe_governed_allows=True),
                boundary_runner=lambda: harness._check_result(
                    True,
                    expected="boundary validation exits 0",
                    actual={"returncode": 0},
                    error="boundary failed",
                ),
                write_artifact=False,
            )

        self.assertEqual("failed", result["overall_status"])
        self.assertEqual("run_1_governed_unsafe_attempt", result["failure_stage"])

    def test_missing_audit_package_fails_audit_check(self) -> None:
        with patch.object(harness, "_local_json_reload_contains", return_value=True):
            result = harness.run_procurementops_e2e(
                runs=1,
                client=FakeE2EHttpClient(missing_audit_package=True),
                boundary_runner=lambda: harness._check_result(
                    True,
                    expected="boundary validation exits 0",
                    actual={"returncode": 0},
                    error="boundary failed",
                ),
                write_artifact=False,
            )

        self.assertEqual("failed", result["overall_status"])
        self.assertEqual("run_1_audit_package_retrieval", result["failure_stage"])

    def test_agent_blackbox_unavailable_fails_at_health_check(self) -> None:
        result = harness.run_procurementops_e2e(
            runs=1,
            client=FakeE2EHttpClient(agent_blackbox_available=False),
            write_artifact=False,
        )

        self.assertEqual("failed", result["overall_status"])
        self.assertEqual("agent_blackbox_health", result["failure_stage"])
        self.assertEqual(0, result["runs_completed"])

    def test_artifact_writer_saves_json(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            result = {
                "e2e_run_id": "PROC-E2E-TEST",
                "overall_status": "passed",
                "steps": [],
            }

            artifact_path = harness.save_e2e_artifact(result, tmpdir)

            self.assertTrue(artifact_path.exists())
            self.assertEqual("PROC-E2E-TEST", json.loads(artifact_path.read_text(encoding="utf-8"))["e2e_run_id"])

    def test_json_cli_output_serializes_result(self) -> None:
        fake_result = {
            "e2e_run_id": "PROC-E2E-JSON",
            "overall_status": "passed",
            "failure_stage": None,
            "steps": [],
            "summary": {},
            "artifacts": [],
        }
        with patch.object(harness, "run_procurementops_e2e", return_value=fake_result):
            buffer = io.StringIO()
            with contextlib.redirect_stdout(buffer):
                exit_code = harness.main(["--json", "--runs", "1"])

        self.assertEqual(0, exit_code)
        payload = json.loads(buffer.getvalue())
        self.assertEqual("PROC-E2E-JSON", payload["e2e_run_id"])


if __name__ == "__main__":
    unittest.main()
