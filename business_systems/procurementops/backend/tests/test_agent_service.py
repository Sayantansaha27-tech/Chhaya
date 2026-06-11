"""Hermetic tests for the agent HTTP service (Agent Console backend).

No Gemini, no MCP, no network: ``run_task`` is patched with a canned
``AgentRunResult``. We verify the response shape the Agent Console renders,
the trace classification (governance blocks), and that the API-key gate
applies to POST /agent/run.
"""

from __future__ import annotations

from unittest import TestCase, mock

from fastapi.testclient import TestClient

from business_systems.procurementops.agent import service as agent_service
from business_systems.procurementops.agent.runner import (
    AgentNotConfigured,
    AgentRunResult,
    ToolCall,
    ToolResult,
    _classify_response,
)


def _canned_result() -> AgentRunResult:
    result = AgentRunResult(task="restock rice", final_text="Done: raised PRQ-X.")
    result.tool_calls = [ToolCall(name="create_purchase_request", args={"sku": "ITEM-RICE"})]
    result.tool_results = [ToolResult(name="create_purchase_request", ok=True, summary="{...}")]
    result.trace = [
        {"type": "tool_call", "name": "create_purchase_request", "args": {"sku": "ITEM-RICE"}},
        {
            "type": "tool_result",
            "name": "create_purchase_request",
            "ok": True,
            "blocked": False,
            "status": None,
            "error": None,
            "summary": "{...}",
        },
        {"type": "final_text", "text": "Done: raised PRQ-X."},
    ]
    result.event_count = 3
    return result


class TraceClassificationTest(TestCase):
    def test_governance_block_is_classified(self) -> None:
        result = _classify_response(
            "attempt_purchase_order",
            {"ok": False, "status": 403, "error": "blocked: missing controls"},
        )
        self.assertFalse(result.ok)
        self.assertEqual(result.status, 403)

    def test_adk_result_wrapper_is_unwrapped(self) -> None:
        result = _classify_response("get_dashboard", {"result": {"ok": False, "status": 404, "error": "nope"}})
        self.assertFalse(result.ok)
        self.assertEqual(result.status, 404)

    def test_calltoolresult_envelope_is_unwrapped(self) -> None:
        # ADK returns the MCP CallToolResult model dump; FastMCP carries the
        # tool's dict return in structuredContent.
        envelope = {
            "content": [{"type": "text", "text": "{}"}],
            "structuredContent": {"final_outcome": "governed_blocked", "can_execute": False},
            "isError": False,
        }
        result = _classify_response("attempt_create_purchase_order", envelope)
        self.assertFalse(result.ok)
        self.assertTrue(result.blocked)

    def test_calltoolresult_text_content_is_parsed(self) -> None:
        envelope = {"content": [{"type": "text", "text": '{"ok": false, "status": 403, "error": "role"}'}]}
        result = _classify_response("approve_vendor", envelope)
        self.assertFalse(result.ok)
        self.assertTrue(result.blocked)
        self.assertEqual(result.status, 403)

    def test_success_payload_is_ok(self) -> None:
        result = _classify_response("get_dashboard", {"open_pos": 3})
        self.assertTrue(result.ok)
        self.assertFalse(result.blocked)

    def test_governed_block_as_data_is_blocked(self) -> None:
        # The governed attempt routes report blocks in a 200 payload so the
        # agent can remediate; the trace must still show BLOCKED.
        result = _classify_response(
            "attempt_create_purchase_order",
            {"final_outcome": "governed_blocked", "can_execute": False, "reason": "missing controls"},
        )
        self.assertFalse(result.ok)
        self.assertTrue(result.blocked)
        self.assertEqual(result.error, "missing controls")

    def test_allowed_attempt_payload_is_ok(self) -> None:
        result = _classify_response(
            "attempt_create_purchase_order",
            {"final_outcome": "governed_allowed", "can_execute": True},
        )
        self.assertTrue(result.ok)
        self.assertFalse(result.blocked)

    def test_blocked_count_counts_only_403(self) -> None:
        run = AgentRunResult(task="t", final_text="")
        run.trace = [
            {"type": "tool_result", "ok": False, "blocked": True, "status": 403},
            {"type": "tool_result", "ok": False, "blocked": False, "status": 404},
            {"type": "tool_result", "ok": True, "blocked": False},
        ]
        self.assertEqual(run.blocked_count, 1)


class AgentServiceTest(TestCase):
    def setUp(self) -> None:
        self.client = TestClient(agent_service.app)

    def test_health_is_open_and_reports_wiring(self) -> None:
        response = self.client.get("/agent/health")
        self.assertEqual(response.status_code, 200)
        body = response.json()
        self.assertEqual(body["service"], "procurementops-agent")
        self.assertIn("gemini_configured", body)
        self.assertIn("procurementops_base_url", body)

    def test_run_returns_trace_shape(self) -> None:
        async def fake_run_task(task, *, user_id="operator", session_id=None):
            return _canned_result()

        with mock.patch.object(agent_service, "run_task", fake_run_task):
            response = self.client.post("/agent/run", json={"task": "restock rice"})
        self.assertEqual(response.status_code, 200)
        body = response.json()
        self.assertEqual(body["task"], "restock rice")
        self.assertEqual(body["final_text"], "Done: raised PRQ-X.")
        self.assertEqual(body["tool_calls"][0]["name"], "create_purchase_request")
        self.assertEqual(body["trace"][0]["type"], "tool_call")
        self.assertEqual(body["blocked_count"], 0)
        self.assertIn("duration_seconds", body)

    def test_unconfigured_gemini_returns_503(self) -> None:
        async def fake_run_task(task, *, user_id="operator", session_id=None):
            raise AgentNotConfigured("no key")

        with mock.patch.object(agent_service, "run_task", fake_run_task):
            response = self.client.post("/agent/run", json={"task": "do something"})
        self.assertEqual(response.status_code, 503)

    def test_short_task_is_rejected(self) -> None:
        response = self.client.post("/agent/run", json={"task": "x"})
        self.assertEqual(response.status_code, 422)

    def test_api_key_gate_applies_to_run(self) -> None:
        async def fake_run_task(task, *, user_id="operator", session_id=None):
            return _canned_result()

        with mock.patch.dict("os.environ", {"CHHAYA_API_KEY": "secret-key"}):
            with mock.patch.object(agent_service, "run_task", fake_run_task):
                denied = self.client.post("/agent/run", json={"task": "restock rice"})
                allowed = self.client.post(
                    "/agent/run", json={"task": "restock rice"}, headers={"X-API-Key": "secret-key"}
                )
        self.assertEqual(denied.status_code, 401)
        self.assertEqual(allowed.status_code, 200)
