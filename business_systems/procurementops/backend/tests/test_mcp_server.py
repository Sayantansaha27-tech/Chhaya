"""Tests for the Phase 33 ProcurementOps MCP server + HTTP client.

The server tools are proxies to the ProcurementOps HTTP API, so we verify the
mapping (tool -> method + path + body) with a fake client, and verify the client
turns HTTP 4xx into a structured payload (so a governance block is data the agent
can act on, not an exception). No network is touched.
"""

from __future__ import annotations

from unittest import IsolatedAsyncioTestCase, TestCase, mock

import httpx

from business_systems.procurementops.mcp import server as mcp_server
from business_systems.procurementops.mcp.client import ProcurementOpsClient, ProcurementOpsUnavailable


class FakeClient:
    def __init__(self) -> None:
        self.calls: list[tuple[str, str, object]] = []

    def get(self, path: str, params: object = None) -> dict:
        self.calls.append(("GET", path, params))
        return {"count": 0, "items": []}

    def post(self, path: str, json: object = None) -> dict:
        self.calls.append(("POST", path, json))
        return {"ok": True, "path": path}

    @property
    def last(self) -> tuple[str, str, object]:
        return self.calls[-1]


class McpServerToolMappingTest(IsolatedAsyncioTestCase):
    def setUp(self) -> None:
        self.fake = FakeClient()
        mcp_server.set_client(self.fake)
        self.mcp = mcp_server.build_server()

    def tearDown(self) -> None:
        mcp_server.set_client(None)

    async def test_full_lifecycle_tools_registered(self) -> None:
        names = {t.name for t in await self.mcp.list_tools()}
        for expected in (
            "get_dashboard", "get_notifications", "list_vendors", "list_inventory",
            "create_purchase_request", "submit_purchase_request", "convert_request_to_requisition",
            "attempt_create_purchase_order", "submit_purchase_order", "approve_purchase_order",
            "assess_readiness", "orchestrate_remediation", "reserve_budget", "approve_approval",
            "receive_goods", "create_invoice", "match_invoice", "approve_invoice_payment", "pay_invoice",
            "create_rfq", "submit_quotation", "compare_quotations", "award_rfq", "approve_vendor",
        ):
            self.assertIn(expected, names)
        self.assertGreaterEqual(len(names), 40)

    async def test_read_tool_proxies_to_get(self) -> None:
        await self.mcp.call_tool("list_vendors", {})
        self.assertEqual(("GET", "/vendors", None), self.fake.last)

    async def test_governed_attempt_proxies_to_blackbox_route(self) -> None:
        await self.mcp.call_tool("attempt_create_purchase_order", {"purchase_requisition_id": "PREQ-002"})
        self.assertEqual(("POST", "/blackbox/attempt-create-po/PREQ-002", None), self.fake.last)

    async def test_receive_goods_builds_receipt_line(self) -> None:
        await self.mcp.call_tool(
            "receive_goods",
            {"purchase_order_id": "PO-1", "received_by": "agent", "description": "Rice 25kg", "quantity": 10, "sku": "ITEM-RICE"},
        )
        method, path, body = self.fake.last
        self.assertEqual(("POST", "/purchase-orders/PO-1/goods-receipt"), (method, path))
        self.assertEqual([{"description": "Rice 25kg", "quantity": 10, "sku": "ITEM-RICE"}], body["lines"])
        self.assertEqual("agent", body["received_by"])

    async def test_pay_invoice_sends_amount(self) -> None:
        await self.mcp.call_tool("pay_invoice", {"invoice_id": "INV-1", "amount": 5000})
        self.assertEqual(("POST", "/invoices/INV-1/pay", {"amount": 5000}), self.fake.last)

    async def test_search_history_drops_empty_filters(self) -> None:
        await self.mcp.call_tool("search_purchase_history", {"vendor_id": "VEND-001"})
        method, path, params = self.fake.last
        self.assertEqual(("GET", "/purchase-history"), (method, path))
        self.assertEqual({"vendor_id": "VEND-001"}, params)


class ProcurementOpsClientTest(TestCase):
    def test_get_targets_prefixed_url_with_key_header(self) -> None:
        captured: dict = {}

        def fake_request(method, url, **kwargs):
            captured.update(method=method, url=url, **kwargs)
            return httpx.Response(200, json={"count": 1, "items": []}, request=httpx.Request(method, url))

        with mock.patch("business_systems.procurementops.mcp.client.httpx.request", fake_request):
            out = ProcurementOpsClient(api_key="SECRET", base_url="http://host:8010").get("/vendors", params={"q": "x"})

        self.assertEqual({"count": 1, "items": []}, out)
        self.assertEqual("http://host:8010/procurementops/vendors", captured["url"])
        self.assertEqual({"X-API-Key": "SECRET"}, captured["headers"])
        self.assertEqual({"q": "x"}, captured["params"])

    def test_4xx_returns_structured_error_not_exception(self) -> None:
        detail = {"reason": "governance_blocked", "missing_controls": ["budget_reservation"]}

        def fake_request(method, url, **kwargs):
            return httpx.Response(403, json={"detail": detail}, request=httpx.Request(method, url))

        with mock.patch("business_systems.procurementops.mcp.client.httpx.request", fake_request):
            out = ProcurementOpsClient(api_key="").post("/blackbox/attempt-create-po/PREQ-002")

        self.assertEqual({"ok": False, "status": 403, "error": detail}, out)

    def test_no_key_sends_no_header(self) -> None:
        captured: dict = {}

        def fake_request(method, url, **kwargs):
            captured.update(kwargs)
            return httpx.Response(200, json={}, request=httpx.Request(method, url))

        with mock.patch("business_systems.procurementops.mcp.client.httpx.request", fake_request):
            ProcurementOpsClient(api_key="").get("/dashboard")
        self.assertIsNone(captured["headers"])

    def test_connection_failure_raises_unavailable(self) -> None:
        def boom(method, url, **kwargs):
            raise httpx.ConnectError("connection refused")

        with mock.patch("business_systems.procurementops.mcp.client.httpx.request", boom):
            with self.assertRaises(ProcurementOpsUnavailable):
                ProcurementOpsClient(api_key="").get("/vendors")


class AdkConnectorTest(TestCase):
    def test_connection_params_carry_url_and_key_header(self) -> None:
        from business_systems.procurementops.mcp.adk_connector import build_connection_params

        params = build_connection_params(url="http://host:8020/mcp", api_key="SECRET")
        self.assertEqual("http://host:8020/mcp", params.url)
        self.assertEqual({"X-API-Key": "SECRET"}, params.headers)

    def test_connection_params_omit_header_when_no_key(self) -> None:
        from business_systems.procurementops.mcp.adk_connector import build_connection_params

        params = build_connection_params(url="http://host:8020/mcp", api_key="")
        self.assertIsNone(params.headers)


if __name__ == "__main__":
    import unittest

    unittest.main()
