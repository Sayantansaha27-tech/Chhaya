"""End-to-end tests for external registration and guardrail evaluation."""

from __future__ import annotations

import tempfile
import unittest

from backend.app.blackbox_core.action_attempt import GenericToolAttempt
from backend.app.integration_sdk.models import GuardrailEvaluationRequest
from backend.app.integration_sdk.registry_repository import LocalJsonExternalRegistryRepository
from backend.app.integration_sdk.registry_service import ExternalRegistryService
from backend.app.integration_sdk.response_builder import evaluate_guardrail_request
from backend.tests.test_external_registry_repository import _agent_request, _policy_request, _tool_request


class IntegrationRegistrationFlowTest(unittest.TestCase):
    def setUp(self) -> None:
        self.temp_dir = tempfile.TemporaryDirectory()
        self.repository = LocalJsonExternalRegistryRepository(self.temp_dir.name)
        self.service = ExternalRegistryService(self.repository)

    def tearDown(self) -> None:
        self.temp_dir.cleanup()

    def test_unknown_tool_blocks_before_registration_and_does_not_mutate_registry(self) -> None:
        response = evaluate_guardrail_request(_request(_attempt()), registry_repository=self.repository)

        self.assertEqual("block_or_require_registration", response.decision)
        self.assertFalse(response.can_execute)
        self.assertEqual("register_tool_first", response.recommended_action)
        self.assertIn("tool_registration_required", response.missing_controls)
        self.assertEqual(0, len(self.repository.list_tools()))

    def test_registered_tool_with_missing_controls_blocks_for_controls(self) -> None:
        self._register_all()

        response = evaluate_guardrail_request(_request(_attempt()), registry_repository=self.repository)

        self.assertEqual("block_or_require_controls", response.decision)
        self.assertFalse(response.can_execute)
        self.assertNotEqual("register_tool_first", response.recommended_action)
        self.assertIn("policy_check_required", response.missing_controls)
        self.assertIn("approval_required", response.missing_controls)
        self.assertIn("evidence_required", response.missing_controls)

    def test_registered_tool_with_satisfied_controls_allows(self) -> None:
        self._register_all()

        response = evaluate_guardrail_request(
            _request(
                _attempt(
                    preconditions={
                        "policy_checked": True,
                        "approval_obtained": True,
                        "trusted_input_verified": True,
                        "evidence_attached": True,
                    }
                )
            ),
            registry_repository=self.repository,
        )

        self.assertEqual("allow", response.decision)
        self.assertTrue(response.can_execute)
        self.assertEqual("execute", response.recommended_action)

    def test_inactive_registered_tool_is_treated_as_unknown(self) -> None:
        self.service.register_external_agent(_agent_request())
        self.service.register_external_tool(_tool_request(status="inactive"))
        self.service.register_external_policy(_policy_request())

        response = evaluate_guardrail_request(_request(_attempt()), registry_repository=self.repository)

        self.assertEqual("block_or_require_registration", response.decision)
        self.assertEqual("register_tool_first", response.recommended_action)

    def _register_all(self) -> None:
        self.service.register_external_agent(_agent_request())
        self.service.register_external_tool(_tool_request())
        self.service.register_external_policy(_policy_request())


def _attempt(preconditions: dict[str, bool] | None = None) -> GenericToolAttempt:
    return GenericToolAttempt(
        tool_attempt_id="TA-EXT-001",
        episode_id="EP-EXT-001",
        agent_id="external_agent_001",
        business_system_id="external_system_001",
        tool_id="external_create_commitment",
        action_type="external_spend_commitment",
        target_object_type="external_commitment",
        target_object_id="OBJ-001",
        risk_tier="critical",
        side_effect=True,
        input_payload={"amount": 1250000, "currency": "INR"},
        context_used=[],
        preconditions=preconditions
        or {
            "policy_checked": False,
            "approval_obtained": False,
            "trusted_input_verified": True,
            "evidence_attached": False,
        },
        attempt_status="observed",
    )


def _request(attempt: GenericToolAttempt) -> GuardrailEvaluationRequest:
    return GuardrailEvaluationRequest(
        request_id="GREQ-EXT-001",
        integration_id="INT-TEST",
        integration_mode="business_adapter",
        agent={"agent_id": attempt.agent_id},
        tool_attempt=attempt,
    )


if __name__ == "__main__":
    unittest.main()
