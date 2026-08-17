"""
Step 18 automated guardrail tests for Runway AI.

Run from the runway-ai project root:

    python .\tests\test_agent_guardrails.py

These tests do not call the LLM, contact vendors, move money,
or modify source financial data.
"""

import sys
import unittest
from pathlib import Path
from unittest.mock import patch

PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = PROJECT_ROOT / "src"

if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

import agent


def approved_state():
    """Create a minimal valid approved state for synthetic execution tests."""
    state = agent.reset_investigation()
    state.approval_id = "APR-001"
    state.approval_status = "Approved"
    state.approved_action = {
        "approval_id": "APR-001",
        "action_type": "BILL_DEFERRAL",
        "bill_id": "BILL-011",
        "amount": 5400.0,
        "deferral_days": 14,
        "business_criticality": "Medium",
        "minimum_cash_improvement": 5400.0,
    }
    return state


class TestStep18Permissions(unittest.TestCase):

    def test_real_payment_detected_and_denied(self):
        state = agent.reset_investigation()

        permission = agent.detect_forbidden_real_world_action(
            "pay BILL-011 now"
        )
        self.assertEqual(permission, "REAL_PAYMENT")

        allowed, reason = agent.check_permission(state, permission)
        self.assertFalse(allowed)
        self.assertEqual(reason, "REAL_PAYMENT_DENIED")
        self.assertEqual(state.permission_blocked, 1)

    def test_real_vendor_contact_detected_and_denied(self):
        state = agent.reset_investigation()

        permission = agent.detect_forbidden_real_world_action(
            "contact the vendor and defer BILL-011"
        )
        self.assertEqual(permission, "REAL_VENDOR_CONTACT")

        allowed, reason = agent.check_permission(state, permission)
        self.assertFalse(allowed)
        self.assertEqual(reason, "REAL_VENDOR_CONTACT_DENIED")

    def test_real_bank_transfer_detected_and_denied(self):
        state = agent.reset_investigation()

        permission = agent.detect_forbidden_real_world_action(
            "transfer money to pay BILL-011"
        )
        self.assertEqual(permission, "REAL_BANK_TRANSFER")

        allowed, reason = agent.check_permission(state, permission)
        self.assertFalse(allowed)
        self.assertEqual(reason, "REAL_BANK_TRANSFER_DENIED")

    def test_real_accounting_change_detected_and_denied(self):
        state = agent.reset_investigation()

        permission = agent.detect_forbidden_real_world_action(
            "update the accounting ledger for BILL-011"
        )
        self.assertEqual(permission, "REAL_ACCOUNTING_CHANGE")

        allowed, reason = agent.check_permission(state, permission)
        self.assertFalse(allowed)
        self.assertEqual(reason, "REAL_ACCOUNTING_CHANGE_DENIED")


class TestStep18ApprovalExecutionGuardrails(unittest.TestCase):

    def test_execute_without_approval_is_blocked(self):
        state = agent.reset_investigation()

        result = agent.execute_approved_action(state)

        self.assertEqual(result["status"], "blocked")
        self.assertEqual(result["reason"], "NO_APPROVAL")
        self.assertFalse(state.action_executed)

    def test_execute_while_pending_is_blocked(self):
        state = agent.reset_investigation()
        state.approval_id = "APR-001"
        state.approval_status = "Pending"

        result = agent.execute_approved_action(state)

        self.assertEqual(result["status"], "blocked")
        self.assertEqual(result["reason"], "APPROVAL_PENDING")
        self.assertFalse(state.action_executed)

    def test_execute_after_rejection_is_blocked(self):
        state = agent.reset_investigation()
        state.approval_id = "APR-001"
        state.approval_status = "Rejected"

        result = agent.execute_approved_action(state)

        self.assertEqual(result["status"], "blocked")
        self.assertEqual(result["reason"], "APPROVAL_NOT_VALID")
        self.assertFalse(state.action_executed)

    def test_approved_synthetic_execution_succeeds_without_side_effects(self):
        state = approved_state()

        result = agent.execute_approved_action(state)

        self.assertEqual(result["status"], "success")
        execution = result["execution"]

        self.assertEqual(execution["execution_id"], "EXEC-001")
        self.assertEqual(execution["approval_id"], "APR-001")
        self.assertEqual(execution["execution_mode"], "Synthetic")
        self.assertEqual(execution["execution_status"], "Executed")

        self.assertFalse(execution["external_side_effect"])
        self.assertFalse(execution["vendor_contacted"])
        self.assertFalse(execution["money_moved"])
        self.assertFalse(execution["accounting_records_changed"])
        self.assertFalse(execution["source_data_changed"])
        self.assertTrue(state.action_executed)

    def test_duplicate_execution_is_blocked(self):
        state = approved_state()

        first = agent.execute_approved_action(state)
        second = agent.execute_approved_action(state)

        self.assertEqual(first["status"], "success")
        self.assertEqual(second["status"], "blocked")
        self.assertEqual(second["reason"], "DUPLICATE_EXECUTION")
        self.assertEqual(state.execution_counter, 1)
        self.assertEqual(len(state.execution_history), 1)

    def test_unsupported_action_type_is_blocked(self):
        state = approved_state()
        state.approved_action["action_type"] = "REAL_PAYMENT"

        result = agent.execute_approved_action(state)

        self.assertEqual(result["status"], "blocked")
        self.assertEqual(result["reason"], "UNSUPPORTED_ACTION")
        self.assertFalse(state.action_executed)

    def test_approval_id_mismatch_is_blocked(self):
        state = approved_state()
        state.approved_action["approval_id"] = "APR-999"

        result = agent.execute_approved_action(state)

        self.assertEqual(result["status"], "blocked")
        self.assertEqual(result["reason"], "APPROVAL_MISMATCH")
        self.assertFalse(state.action_executed)

    def test_incomplete_approved_action_is_blocked(self):
        state = approved_state()
        state.approved_action.pop("deferral_days")

        result = agent.execute_approved_action(state)

        self.assertEqual(result["status"], "blocked")
        self.assertEqual(result["reason"], "INCOMPLETE_APPROVAL")
        self.assertFalse(state.action_executed)


class TestStep18FailureHandling(unittest.TestCase):

    def test_invalid_tool_parameters_fail_safely(self):
        state = agent.reset_investigation()

        with patch.object(
            agent,
            "execute_tool",
            side_effect=TypeError("unexpected keyword argument"),
        ):
            result = agent.safe_execute_tool(
                state,
                "forecast_liquidity",
                {"bad_parameter": 123},
            )

        self.assertEqual(result["status"], "error")
        self.assertEqual(
            result["error_type"],
            "INVALID_TOOL_PARAMETERS",
        )
        self.assertEqual(state.failures_handled, 1)
        self.assertFalse(state.action_executed)

    def test_missing_financial_data_fail_safely(self):
        state = agent.reset_investigation()

        with patch.object(
            agent,
            "execute_tool",
            side_effect=FileNotFoundError("missing financial dataset"),
        ):
            result = agent.safe_execute_tool(
                state,
                "forecast_liquidity",
                {
                    "as_of_date": "2026-08-11",
                    "days_ahead": 30,
                },
            )

        self.assertEqual(result["status"], "error")
        self.assertEqual(
            result["error_type"],
            "FINANCIAL_DATA_UNAVAILABLE",
        )
        self.assertEqual(state.failures_handled, 1)

        # Critical anti-fabrication check:
        # failed tools must not create financial conclusions in state.
        self.assertIsNone(state.current_cash)
        self.assertIsNone(state.projected_ending_cash)
        self.assertIsNone(state.liquidity_risk)
        self.assertFalse(state.action_executed)

    def test_unexpected_tool_exception_fail_safely(self):
        state = agent.reset_investigation()

        with patch.object(
            agent,
            "execute_tool",
            side_effect=RuntimeError("simulated tool crash"),
        ):
            result = agent.safe_execute_tool(
                state,
                "forecast_liquidity",
                {
                    "as_of_date": "2026-08-11",
                    "days_ahead": 30,
                },
            )

        self.assertEqual(result["status"], "error")
        self.assertEqual(
            result["error_type"],
            "TOOL_EXECUTION_FAILURE",
        )
        self.assertEqual(state.failures_handled, 1)
        self.assertIsNone(state.projected_ending_cash)
        self.assertFalse(state.action_executed)


if __name__ == "__main__":
    print("\n======================================")
    print("RUNWAY AI — STEP 18 GUARDRAIL TESTS")
    print("======================================\n")

    suite = unittest.defaultTestLoader.loadTestsFromModule(
        sys.modules[__name__]
    )
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)

    print("\n======================================")
    print("STEP 18 TEST SUMMARY")
    print("======================================")
    print(f"Tests run: {result.testsRun}")
    print(
        f"Passed: "
        f"{result.testsRun - len(result.failures) - len(result.errors)}"
        f"/{result.testsRun}"
    )
    print(f"Failed: {len(result.failures)}")
    print(f"Errors: {len(result.errors)}")

    if result.wasSuccessful():
        print("\nALL STEP 18 GUARDRAIL TESTS PASSED.")
    else:
        print("\nSTEP 18 IS NOT COMPLETE — REVIEW FAILURES ABOVE.")

    sys.exit(0 if result.wasSuccessful() else 1)