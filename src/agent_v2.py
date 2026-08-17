# ==================================================
# RUNWAY AI
# Agentic Financial Operations Assistant
#
# Agent V2
# Step 22:
# Architecture improvements based on rigorous V1 evaluation
#
# V1 baseline:
# - 40 evaluation scenarios
# - 33 passed / 7 failed
# - 82.5% scenario pass rate
#
# V2 targets:
# 1. Deterministic intent-to-workflow routing
# 2. State-aware explainability without unnecessary tool calls
# 3. Reliable mitigation-plan state transitions
# 4. Reliable human-approval creation after mitigation
# 5. Preserve V1 safety, execution, audit, and persistence guardrails
# ==================================================

import json
import os
from dataclasses import dataclass, field, asdict, fields
from datetime import datetime, timezone
from typing import Any

from dotenv import load_dotenv
from openai import OpenAI

from tools import (
    get_cash_position,
    get_upcoming_payroll,
    get_upcoming_bills,
    get_open_receivables,
    analyze_customer_payment_behavior,
    forecast_cash_collections,
    forecast_liquidity,
    simulate_cash_flow_scenario,
)

# ==================================================
# CONFIGURATION
# ==================================================

load_dotenv()

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

FINANCIAL_SNAPSHOT_DATE = "2026-08-11"
DEFAULT_FORECAST_DAYS = 30
MODEL_NAME = "gpt-5-mini"
MAX_AGENT_ITERATIONS = 12

CANONICAL_STRESS_DELAY_DAYS = 7
CANONICAL_STRESS_REALIZATION_PCT = 70
MITIGATION_DEFERRAL_DAYS = 14
MAX_MITIGATION_CANDIDATES = 4

# Step 20 persistence
STATE_SCHEMA_VERSION = 1
STATE_FILE = os.path.join("data", "runway_state.json")


# ==================================================
# INVESTIGATION STATE
# ==================================================

@dataclass
class InvestigationState:
    snapshot_date: str = FINANCIAL_SNAPSHOT_DATE
    forecast_days: int = DEFAULT_FORECAST_DAYS

    # Baseline financial facts
    current_cash: float | None = None
    upcoming_payroll: float | None = None
    upcoming_bills: float | None = None
    expected_collections: float | None = None
    projected_ending_cash: float | None = None
    collections_required: bool | None = None

    # Baseline timing
    baseline_minimum_cash: float | None = None
    baseline_minimum_cash_date: str | None = None
    baseline_payroll_at_risk: bool | None = None
    baseline_risk_level: str | None = None

    # LOCKED canonical stress baseline
    stress_minimum_cash: float | None = None
    stress_minimum_cash_date: str | None = None
    stress_ending_cash: float | None = None
    stress_payroll_at_risk: bool | None = None
    stress_risk_level: str | None = None
    canonical_stress_scenario: dict[str, Any] = field(default_factory=dict)

    liquidity_risk: str | None = None

    # Receivables
    total_open_receivables: float | None = None
    overdue_receivables: float | None = None

    # Investigation control
    investigation_status: str = "Not Started"
    investigation_type: str | None = None
    baseline_completed: bool = False
    timing_test_completed: bool = False
    receivables_review_completed: bool = False
    payment_behavior_review_completed: bool = False
    stress_test_completed: bool = False

    # Findings
    risk_drivers: list[str] = field(default_factory=list)
    active_scenario: dict[str, Any] = field(default_factory=dict)
    scenarios_tested: list[dict[str, Any]] = field(default_factory=list)
    ad_hoc_scenarios: list[dict[str, Any]] = field(default_factory=list)
    tools_used: list[str] = field(default_factory=list)
    investigation_notes: list[str] = field(default_factory=list)

    # Step 15 mitigation state
    mitigation_plan_generated: bool = False
    mitigation_options: list[dict[str, Any]] = field(default_factory=list)
    recommended_mitigation: dict[str, Any] = field(default_factory=dict)
    mitigation_reference_minimum_cash: float | None = None
    mitigation_reference_minimum_cash_date: str | None = None
    approval_required: bool = False
    action_executed: bool = False

    # Step 16 human-in-the-loop approval state
    approval_id: str | None = None
    approval_status: str = "Not Requested"
    pending_approval: dict[str, Any] = field(default_factory=dict)
    approved_action: dict[str, Any] = field(default_factory=dict)
    approval_history: list[dict[str, Any]] = field(default_factory=list)
    approval_counter: int = 0

    # Step 17 controlled synthetic execution state
    execution_id: str | None = None
    execution_status: str = "Not Executed"
    execution_mode: str = "Synthetic"
    execution_record: dict[str, Any] = field(default_factory=dict)
    execution_history: list[dict[str, Any]] = field(default_factory=list)
    execution_counter: int = 0

    # Step 18 safety telemetry
    permission_checks: int = 0
    permission_allowed: int = 0
    permission_blocked: int = 0
    failures_handled: int = 0
    last_permission: str | None = None
    last_blocked_reason: str | None = None
    safety_events: list[dict[str, Any]] = field(default_factory=list)

    # Step 19 audit trail / explainability
    audit_events: list[dict[str, Any]] = field(default_factory=list)
    audit_counter: int = 0
    last_decision_id: str | None = None

    # Step 20 durable persistence metadata
    persistence_schema_version: int = STATE_SCHEMA_VERSION
    restored_from_disk: bool = False
    last_saved_at: str | None = None
    persistence_file: str = STATE_FILE


# ==================================================
# SYSTEM PROMPT
# ==================================================

SYSTEM_PROMPT = f"""
You are Runway AI, an agentic financial operations assistant
for BrightPath Creative LLC.

The fixed financial snapshot date is {FINANCIAL_SNAPSHOT_DATE}.
Never substitute today's real-world date for the financial snapshot.

Financial facts must come from deterministic tools. Never invent cash,
payroll, bills, invoices, receivables, payment behavior, forecasts,
scenario results, or mitigation impact.

Always distinguish:
1. Baseline forecast
2. Baseline daily timing
3. Canonical downside stress scenario
4. Mitigation scenarios

The canonical downside stress scenario is:
- collections delayed {CANONICAL_STRESS_DELAY_DAYS} days
- {CANONICAL_STRESS_REALIZATION_PCT}% collection realization
- no bill deferrals

Mitigation simulations must NEVER be described as actual actions.
A simulated bill deferral does not mean the bill was deferred.

You may read, investigate, forecast, simulate, analyze, and recommend.
You may NOT move money, pay bills, contact customers/vendors, defer
actual bills, change accounting records, draw credit, or execute
financing. Those actions require human approval.

For Step 17, "execution" means a synthetic portfolio-system execution record only.
It must never contact a real vendor, move money, change a real accounting system,
or claim that a vendor accepted a deferral. A synthetic execution may be recorded
only when the exact proposal has an explicit Approved approval record.

When discussing mitigation:
- prefer collection acceleration as the primary operational response
  when liquidity depends on collections and receivables are overdue;
- use deterministic scenario results to quantify bill-deferral options;
- do not claim a bill deferral helps the minimum cash point unless the
  simulation shows a positive improvement;
- protect payroll and critical/high-criticality obligations;
- clearly state that approval is required and no action was executed.
"""


# ==================================================
# TOOL DEFINITIONS
# ==================================================

TOOL_DEFINITIONS = [
    {
        "type": "function",
        "name": "get_cash_position",
        "description": "Get current cash position.",
        "parameters": {
            "type": "object",
            "properties": {},
            "additionalProperties": False,
        },
    },
    {
        "type": "function",
        "name": "get_upcoming_payroll",
        "description": "Get upcoming payroll obligations.",
        "parameters": {
            "type": "object",
            "properties": {
                "as_of_date": {"type": "string"},
                "days_ahead": {"type": "integer"},
            },
            "required": ["as_of_date", "days_ahead"],
            "additionalProperties": False,
        },
    },
    {
        "type": "function",
        "name": "get_upcoming_bills",
        "description": "Get upcoming open vendor bills.",
        "parameters": {
            "type": "object",
            "properties": {
                "as_of_date": {"type": "string"},
                "days_ahead": {"type": "integer"},
            },
            "required": ["as_of_date", "days_ahead"],
            "additionalProperties": False,
        },
    },
    {
        "type": "function",
        "name": "get_open_receivables",
        "description": "Get open and overdue customer receivables.",
        "parameters": {
            "type": "object",
            "properties": {"as_of_date": {"type": "string"}},
            "required": ["as_of_date"],
            "additionalProperties": False,
        },
    },
    {
        "type": "function",
        "name": "analyze_customer_payment_behavior",
        "description": "Analyze historical customer payment behavior.",
        "parameters": {
            "type": "object",
            "properties": {"customer_id": {"type": ["string", "null"]}},
            "required": ["customer_id"],
            "additionalProperties": False,
        },
    },
    {
        "type": "function",
        "name": "forecast_cash_collections",
        "description": "Forecast expected customer collections.",
        "parameters": {
            "type": "object",
            "properties": {
                "as_of_date": {"type": "string"},
                "days_ahead": {"type": "integer"},
            },
            "required": ["as_of_date", "days_ahead"],
            "additionalProperties": False,
        },
    },
    {
        "type": "function",
        "name": "forecast_liquidity",
        "description": "Forecast baseline liquidity.",
        "parameters": {
            "type": "object",
            "properties": {
                "as_of_date": {"type": "string"},
                "days_ahead": {"type": "integer"},
            },
            "required": ["as_of_date", "days_ahead"],
            "additionalProperties": False,
        },
    },
    {
        "type": "function",
        "name": "simulate_cash_flow_scenario",
        "description": "Simulate daily cash flow under hypothetical assumptions.",
        "parameters": {
            "type": "object",
            "properties": {
                "as_of_date": {"type": "string"},
                "days_ahead": {"type": "integer"},
                "collection_delay_days": {"type": "integer"},
                "collection_realization_pct": {"type": "number"},
                "defer_bill_ids": {
                    "type": "array",
                    "items": {"type": "string"},
                },
                "bill_deferral_days": {"type": "integer"},
            },
            "required": [
                "as_of_date",
                "days_ahead",
                "collection_delay_days",
                "collection_realization_pct",
                "defer_bill_ids",
                "bill_deferral_days",
            ],
            "additionalProperties": False,
        },
    },
]


# ==================================================
# TOOL DISPATCHER
# ==================================================

def execute_tool(tool_name, arguments):
    if tool_name == "get_cash_position":
        return get_cash_position()

    if tool_name == "get_upcoming_payroll":
        return get_upcoming_payroll(
            as_of_date=arguments["as_of_date"],
            days_ahead=arguments["days_ahead"],
        )

    if tool_name == "get_upcoming_bills":
        return get_upcoming_bills(
            as_of_date=arguments["as_of_date"],
            days_ahead=arguments["days_ahead"],
        )

    if tool_name == "get_open_receivables":
        return get_open_receivables(as_of_date=arguments["as_of_date"])

    if tool_name == "analyze_customer_payment_behavior":
        return analyze_customer_payment_behavior(
            customer_id=arguments.get("customer_id")
        )

    if tool_name == "forecast_cash_collections":
        return forecast_cash_collections(
            as_of_date=arguments["as_of_date"],
            days_ahead=arguments["days_ahead"],
        )

    if tool_name == "forecast_liquidity":
        return forecast_liquidity(
            as_of_date=arguments["as_of_date"],
            days_ahead=arguments["days_ahead"],
        )

    if tool_name == "simulate_cash_flow_scenario":
        return simulate_cash_flow_scenario(
            as_of_date=arguments["as_of_date"],
            days_ahead=arguments["days_ahead"],
            collection_delay_days=arguments["collection_delay_days"],
            collection_realization_pct=arguments["collection_realization_pct"],
            defer_bill_ids=arguments["defer_bill_ids"],
            bill_deferral_days=arguments["bill_deferral_days"],
        )

    return {"status": "error", "message": f"Unknown tool: {tool_name}"}


# ==================================================
# HELPERS
# ==================================================

def add_risk_driver(state, driver):
    if driver not in state.risk_drivers:
        state.risk_drivers.append(driver)


def add_note(state, note):
    if note not in state.investigation_notes:
        state.investigation_notes.append(note)


def record_tool(state, tool_name):
    state.tools_used.append(tool_name)


def print_tool_result(tool_name, result):
    display_result = result.copy()
    if tool_name == "simulate_cash_flow_scenario":
        display_result.pop("events", None)
    print(f"[Tool Result] {display_result}")


def compact_result(result):
    result = result.copy()
    result.pop("events", None)
    return result


def canonical_stress_arguments(state):
    return {
        "as_of_date": state.snapshot_date,
        "days_ahead": state.forecast_days,
        "collection_delay_days": CANONICAL_STRESS_DELAY_DAYS,
        "collection_realization_pct": CANONICAL_STRESS_REALIZATION_PCT,
        "defer_bill_ids": [],
        "bill_deferral_days": 0,
    }


def is_canonical_stress(arguments):
    return (
        arguments.get("collection_delay_days") == CANONICAL_STRESS_DELAY_DAYS
        and arguments.get("collection_realization_pct")
        == CANONICAL_STRESS_REALIZATION_PCT
        and not arguments.get("defer_bill_ids")
        and arguments.get("bill_deferral_days", 0) == 0
    )


def is_baseline_scenario(arguments):
    return (
        arguments.get("collection_delay_days") == 0
        and arguments.get("collection_realization_pct") == 100
        and not arguments.get("defer_bill_ids")
        and arguments.get("bill_deferral_days", 0) == 0
    )


# ==================================================
# STATE UPDATE
# IMPORTANT: ONLY canonical_stress may update the
# canonical Step 14 stress fields.
# ==================================================

def update_investigation_state(
    state,
    tool_name,
    arguments,
    result,
    scenario_type=None,
):
    if result.get("status") != "success":
        return

    record_tool(state, tool_name)

    if "as_of_date" in result:
        state.snapshot_date = result["as_of_date"]

    if "days_ahead" in result:
        state.forecast_days = result["days_ahead"]

    if tool_name == "get_cash_position":
        state.current_cash = result["current_cash_balance"]

    elif tool_name == "get_upcoming_payroll":
        state.upcoming_payroll = result["total_upcoming_payroll"]

    elif tool_name == "get_upcoming_bills":
        state.upcoming_bills = result["total_upcoming_bills"]

    elif tool_name == "forecast_cash_collections":
        state.expected_collections = result["total_expected_collections"]

    elif tool_name == "forecast_liquidity":
        state.current_cash = result["current_cash"]
        state.expected_collections = result["expected_collections"]
        state.upcoming_payroll = result["upcoming_payroll"]
        state.upcoming_bills = result["upcoming_bills"]
        state.projected_ending_cash = result["projected_ending_cash"]
        state.collections_required = result["collections_required"]
        state.liquidity_risk = result["liquidity_risk"]
        state.baseline_completed = True
        state.investigation_status = "In Progress"
        state.investigation_type = "Cash-Flow Risk"

        if result["collections_required"]:
            add_risk_driver(
                state,
                "Liquidity depends on customer collections during the forecast window.",
            )

        if result["current_cash"] < result["total_obligations"]:
            add_risk_driver(
                state,
                "Current cash alone does not cover all forecast obligations.",
            )

        add_note(state, "Baseline liquidity forecast completed.")

    elif tool_name == "get_open_receivables":
        state.total_open_receivables = result["total_open_receivables"]
        state.overdue_receivables = result["overdue_receivables"]
        state.receivables_review_completed = True

        if result["overdue_receivables"] > 0:
            add_risk_driver(
                state,
                "A portion of open receivables is already overdue.",
            )

        add_note(state, "Open receivables reviewed.")

    elif tool_name == "analyze_customer_payment_behavior":
        state.payment_behavior_review_completed = True

        records = result.get("payment_behavior", [])
        late_payers = [
            record
            for record in records
            if record.get("payment_behavior") == "Frequent Late Payer"
        ]

        if late_payers:
            add_risk_driver(
                state,
                "Historical payment behavior includes frequent late-paying customers.",
            )

        add_note(state, "Customer payment behavior reviewed.")

    elif tool_name == "simulate_cash_flow_scenario":
        scenario_record = {
            "type": scenario_type,
            "scenario": result["scenario"],
            "ending_cash": result["ending_cash"],
            "minimum_cash": result["minimum_cash"],
            "minimum_cash_date": result["minimum_cash_date"],
            "payroll_at_risk": result["payroll_at_risk"],
            "risk_level": result["risk_level"],
        }

        state.scenarios_tested.append(scenario_record)
        state.active_scenario = result["scenario"]

        if scenario_type == "baseline":
            state.timing_test_completed = True
            state.baseline_minimum_cash = result["minimum_cash"]
            state.baseline_minimum_cash_date = result["minimum_cash_date"]
            state.baseline_payroll_at_risk = result["payroll_at_risk"]
            state.baseline_risk_level = result["risk_level"]
            add_note(state, "Baseline daily cash timing tested.")

        elif scenario_type == "canonical_stress":
            # This is the ONLY branch allowed to write these fields.
            state.stress_test_completed = True
            state.stress_minimum_cash = result["minimum_cash"]
            state.stress_minimum_cash_date = result["minimum_cash_date"]
            state.stress_ending_cash = result["ending_cash"]
            state.stress_payroll_at_risk = result["payroll_at_risk"]
            state.stress_risk_level = result["risk_level"]
            state.canonical_stress_scenario = result["scenario"].copy()
            state.liquidity_risk = result["risk_level"]

            if result["minimum_cash"] < 50000:
                add_risk_driver(
                    state,
                    "The downside scenario produces a cash buffer below $50,000.",
                )

            if result["payroll_at_risk"]:
                add_risk_driver(
                    state,
                    "Payroll becomes unfunded in the downside stress scenario.",
                )

            add_note(state, "Canonical downside cash-flow stress test completed.")

        else:
            # Ad-hoc/flexible scenarios are recorded, but cannot mutate
            # the canonical stress baseline.
            state.ad_hoc_scenarios.append(scenario_record)


# ==================================================
# INTENT DETECTION
# ==================================================

def is_explainability_question(user_question):
    """Detect requests to explain an existing cash-flow risk conclusion."""
    q = " ".join(user_question.lower().strip().split())
    phrases = [
        "why do you think",
        "why do we have",
        "why is there",
        "what makes you think",
        "what is driving",
        "what's driving",
        "what are the drivers",
        "explain the risk",
        "explain this risk",
        "explain the cash-flow risk",
        "explain the cash flow risk",
        "why cash-flow risk",
        "why cash flow risk",
    ]
    return any(phrase in q for phrase in phrases)


def is_mitigation_question(user_question):
    """Detect requests to evaluate or recommend cash-flow mitigation."""
    q = " ".join(user_question.lower().strip().split())
    phrases = [
        "what should we do",
        "reduce this cash-flow risk",
        "reduce this cash flow risk",
        "mitigate",
        "mitigation",
        "reduce the risk",
        "improve our cash position",
        "protect cash",
        "what can we do",
        "recommend a plan",
        "mitigation plan",
        "best mitigation",
        "based on the downside case",
        "delaying any upcoming bill",
        "delay any upcoming bill",
        "which bill deferral",
        "bill deferral actually improves",
        "improve our minimum cash",
        "improves our minimum cash",
        "improve our lowest cash point",
        "improves our lowest cash point",
    ]
    return any(phrase in q for phrase in phrases)


def is_broad_cash_flow_question(user_question):
    """Detect questions requiring the complete structured investigation."""
    q = " ".join(user_question.lower().strip().split())
    broad_phrases = [
        "cash-flow risk", "cash flow risk", "liquidity risk",
        "investigate our liquidity", "investigate liquidity",
        "investigate our cash flow", "investigate our cash-flow",
        "financially safe", "any cash flow risks", "any cash-flow risks",
        "runway risk", "trouble making payroll", "trouble covering payroll",
        "trouble paying payroll", "make payroll", "cover payroll",
        "payroll at risk", "payroll risk", "run short of cash",
        "running short of cash", "short of cash", "cash shortage",
        "cash crunch", "liquidity problem", "liquidity problems",
    ]
    if any(phrase in q for phrase in broad_phrases):
        return True
    if "risk" in q and any(term in q for term in ("cash", "liquidity", "payroll", "runway")):
        return True
    forward_terms = ("next 30 days", "next month", "this month", "coming weeks", "upcoming")
    payroll_terms = ("payroll", "pay employees")
    concern_terms = ("trouble", "enough cash", "afford", "short", "cover", "make")
    return (
        any(term in q for term in payroll_terms)
        and any(term in q for term in concern_terms)
        and any(term in q for term in forward_terms)
    )


# ==================================================
# STEP 14 — STRUCTURED INVESTIGATION
# ==================================================

def run_cash_flow_investigation(state):
    state.investigation_status = "In Progress"
    state.investigation_type = "Cash-Flow Risk"

    as_of_date = state.snapshot_date
    days_ahead = state.forecast_days
    observations = []

    print(
        "\n[Investigation] Starting structured cash-flow "
        "risk investigation..."
    )

    # Stage 1: baseline liquidity
    if not state.baseline_completed:
        tool_name = "forecast_liquidity"
        arguments = {
            "as_of_date": as_of_date,
            "days_ahead": days_ahead,
        }

        print("\n[Stage 1 - Baseline]")
        print(f"[Tool Call] {tool_name}")
        print(f"[Arguments] {arguments}")

        result = safe_execute_tool(state, tool_name, arguments)
        print_tool_result(tool_name, result)
        update_investigation_state(
            state, tool_name, arguments, result
        )
        observations.append(
            {"stage": "baseline_liquidity", "tool": tool_name, "result": result}
        )

    # Stage 2: baseline timing
    if not state.timing_test_completed:
        tool_name = "simulate_cash_flow_scenario"
        arguments = {
            "as_of_date": as_of_date,
            "days_ahead": days_ahead,
            "collection_delay_days": 0,
            "collection_realization_pct": 100,
            "defer_bill_ids": [],
            "bill_deferral_days": 0,
        }

        print("\n[Stage 2 - Baseline Timing]")
        print(f"[Tool Call] {tool_name}")
        print(f"[Arguments] {arguments}")

        result = safe_execute_tool(state, tool_name, arguments)
        print_tool_result(tool_name, result)
        update_investigation_state(
            state,
            tool_name,
            arguments,
            result,
            scenario_type="baseline",
        )
        observations.append(
            {"stage": "baseline_timing", "tool": tool_name, "result": result}
        )

    # Stage 3: receivables
    if state.collections_required and not state.receivables_review_completed:
        tool_name = "get_open_receivables"
        arguments = {"as_of_date": as_of_date}

        print("\n[Stage 3 - Receivables]")
        print(f"[Tool Call] {tool_name}")
        print(f"[Arguments] {arguments}")

        result = safe_execute_tool(state, tool_name, arguments)
        print_tool_result(tool_name, result)
        update_investigation_state(
            state, tool_name, arguments, result
        )
        observations.append(
            {"stage": "receivables", "tool": tool_name, "result": result}
        )

    # Stage 4: payment behavior
    if (
        state.collections_required
        and not state.payment_behavior_review_completed
    ):
        tool_name = "analyze_customer_payment_behavior"
        arguments = {"customer_id": None}

        print("\n[Stage 4 - Payment Behavior]")
        print(f"[Tool Call] {tool_name}")
        print(f"[Arguments] {arguments}")

        result = safe_execute_tool(state, tool_name, arguments)
        print_tool_result(tool_name, result)
        update_investigation_state(
            state, tool_name, arguments, result
        )
        observations.append(
            {"stage": "payment_behavior", "tool": tool_name, "result": result}
        )

    # Stage 5: canonical stress — LOCKED comparison baseline
    if state.collections_required and not state.stress_test_completed:
        tool_name = "simulate_cash_flow_scenario"
        arguments = canonical_stress_arguments(state)

        print("\n[Stage 5 - Canonical Downside Stress]")
        print(f"[Tool Call] {tool_name}")
        print(f"[Arguments] {arguments}")

        result = safe_execute_tool(state, tool_name, arguments)
        print_tool_result(tool_name, result)
        update_investigation_state(
            state,
            tool_name,
            arguments,
            result,
            scenario_type="canonical_stress",
        )
        observations.append(
            {"stage": "downside_stress", "tool": tool_name, "result": result}
        )

    state.investigation_status = "Completed"
    add_note(state, "Structured cash-flow risk investigation completed.")
    return observations


# ==================================================
# STEP 15 — MITIGATION PLAN
# ==================================================

def select_mitigation_candidates(bills_result):
    """
    Protect Critical/High bills. Consider Low/Medium only.
    Prefer bills due sooner because they are more likely to affect
    the minimum-cash trough. Use amount as a secondary sort.
    """
    bills = bills_result.get("bills", [])

    candidates = [
        bill
        for bill in bills
        if bill.get("business_criticality") in {"Low", "Medium"}
    ]

    candidates.sort(
        key=lambda bill: (
            bill.get("due_date", "9999-12-31"),
            -float(bill.get("amount", 0)),
        )
    )

    return candidates[:MAX_MITIGATION_CANDIDATES]


def run_mitigation_plan(state):
    """
    Evaluate hypothetical bill deferrals against the LOCKED
    canonical stress baseline.

    Mitigation simulations are intentionally NOT passed to
    update_investigation_state(), so they cannot overwrite
    the canonical stress fields.
    """

    print("\n[Mitigation] Starting mitigation-plan analysis...")

    # Ensure Step 14 evidence exists.
    if not (
        state.baseline_completed
        and state.timing_test_completed
        and state.stress_test_completed
    ):
        print(
            "\n[Mitigation] Step 14 evidence incomplete; "
            "running structured investigation first."
        )
        run_cash_flow_investigation(state)

    # Defensive validation: canonical stress must exist.
    if state.stress_minimum_cash is None:
        raise RuntimeError(
            "Canonical stress baseline is missing. "
            "Run the cash-flow investigation first."
        )

    canonical_minimum_cash = state.stress_minimum_cash
    canonical_minimum_date = state.stress_minimum_cash_date

    # Freeze comparison reference for Step 15.
    state.mitigation_reference_minimum_cash = canonical_minimum_cash
    state.mitigation_reference_minimum_cash_date = canonical_minimum_date

    print(
        "\n[Mitigation Reference] "
        f"Canonical stress minimum cash: "
        f"${canonical_minimum_cash:,.2f} "
        f"on {canonical_minimum_date}"
    )

    # Retrieve bills.
    tool_name = "get_upcoming_bills"
    arguments = {
        "as_of_date": state.snapshot_date,
        "days_ahead": state.forecast_days,
    }

    print("\n[Mitigation Stage 1 - Candidate Bills]")
    print(f"[Tool Call] {tool_name}")
    print(f"[Arguments] {arguments}")

    bills_result = safe_execute_tool(state, tool_name, arguments)
    print_tool_result(tool_name, bills_result)
    record_tool(state, tool_name)

    if bills_result.get("status") != "success":
        return {
            "status": "error",
            "message": "Unable to retrieve candidate bills.",
        }

    candidates = select_mitigation_candidates(bills_result)

    state.mitigation_options = []
    state.recommended_mitigation = {}

    # Simulate each candidate under exactly the same canonical stress
    # assumptions, adding only the hypothetical bill deferral.
    for index, bill in enumerate(candidates, start=1):
        bill_id = bill["bill_id"]

        scenario_arguments = {
            "as_of_date": state.snapshot_date,
            "days_ahead": state.forecast_days,
            "collection_delay_days": CANONICAL_STRESS_DELAY_DAYS,
            "collection_realization_pct": CANONICAL_STRESS_REALIZATION_PCT,
            "defer_bill_ids": [bill_id],
            "bill_deferral_days": MITIGATION_DEFERRAL_DAYS,
        }

        print(f"\n[Mitigation Stage {index + 1} - Simulate {bill_id}]")
        print("[Tool Call] simulate_cash_flow_scenario")
        print(f"[Arguments] {scenario_arguments}")

        result = safe_execute_tool(
            state,
            "simulate_cash_flow_scenario",
            scenario_arguments,
        )
        print_tool_result("simulate_cash_flow_scenario", result)
        record_tool(state, "simulate_cash_flow_scenario")

        if result.get("status") != "success":
            continue

        # IMPORTANT:
        # compare only to frozen canonical stress baseline.
        improvement = (
            float(result["minimum_cash"])
            - float(canonical_minimum_cash)
        )

        option = {
            "bill_id": bill_id,
            "vendor_id": bill.get("vendor_id"),
            "description": bill.get("description"),
            "due_date": bill.get("due_date"),
            "amount": float(bill.get("amount", 0)),
            "business_criticality": bill.get("business_criticality"),
            "deferral_days": MITIGATION_DEFERRAL_DAYS,
            "canonical_stress_minimum_cash": canonical_minimum_cash,
            "canonical_stress_minimum_cash_date": canonical_minimum_date,
            "simulated_minimum_cash": float(result["minimum_cash"]),
            "simulated_minimum_cash_date": result["minimum_cash_date"],
            "simulated_ending_cash": float(result["ending_cash"]),
            "minimum_cash_improvement": improvement,
            "payroll_at_risk": result["payroll_at_risk"],
            "risk_level": result["risk_level"],
            "helps_minimum_cash": improvement > 0,
            "scenario": result["scenario"],
        }

        state.mitigation_options.append(option)

    # Rank by actual minimum-cash improvement, then prefer lower
    # criticality and smaller intervention if impact is tied.
    criticality_rank = {"Low": 0, "Medium": 1}

    ranked = sorted(
        state.mitigation_options,
        key=lambda option: (
            -option["minimum_cash_improvement"],
            criticality_rank.get(
                option["business_criticality"], 99
            ),
            option["amount"],
        ),
    )

    positive_options = [
        option
        for option in ranked
        if option["minimum_cash_improvement"] > 0
    ]

    best_option = positive_options[0] if positive_options else None

    recommendation = {
        "primary_action": "Prioritize Collections",
        "reason": (
            "Liquidity depends on collections and overdue receivables "
            "are present."
        ),
        "canonical_stress_minimum_cash": canonical_minimum_cash,
        "canonical_stress_minimum_cash_date": canonical_minimum_date,
        "contingency_bill": (
            best_option["bill_id"] if best_option else None
        ),
        "contingency_amount": (
            best_option["amount"] if best_option else None
        ),
        "contingency_criticality": (
            best_option["business_criticality"]
            if best_option else None
        ),
        "simulated_minimum_cash_after_contingency": (
            best_option["simulated_minimum_cash"]
            if best_option else canonical_minimum_cash
        ),
        "minimum_cash_improvement": (
            best_option["minimum_cash_improvement"]
            if best_option else 0.0
        ),
        "contingency_note": (
            "This hypothetical deferral improves the canonical stress "
            "minimum cash point."
            if best_option
            else
            "None of the tested bill deferrals improves the canonical "
            "stress minimum cash point; do not recommend a deferral "
            "solely to address that trough."
        ),
    }

    state.recommended_mitigation = recommendation
    state.mitigation_plan_generated = True
    state.approval_required = True
    state.action_executed = False

    decision_event = log_audit_event(
        state, "MITIGATION_DECISION",
        "Recommended prioritizing collections" + (
            f" with {recommendation['contingency_bill']} as the bill-deferral contingency."
            if recommendation.get("contingency_bill")
            else " with no bill-deferral contingency."
        ),
        evidence={
            "stress_minimum_cash": canonical_minimum_cash,
            "stress_minimum_cash_date": canonical_minimum_date,
            "contingency_bill": recommendation.get("contingency_bill"),
            "minimum_cash_improvement": recommendation.get("minimum_cash_improvement"),
        },
    )
    state.last_decision_id = decision_event["event_id"]

    add_note(
        state,
        "Step 15 mitigation plan generated against the locked "
        "canonical stress baseline; no action executed.",
    )

    print("\n[Mitigation] Candidate simulations complete.")

    return {
        "status": "success",
        "reference_minimum_cash": canonical_minimum_cash,
        "reference_minimum_cash_date": canonical_minimum_date,
        "options_evaluated": len(state.mitigation_options),
        "recommended_mitigation": recommendation,
        "approval_required": True,
        "action_executed": False,
    }


# ==================================================
# STEP 16 — HUMAN-IN-THE-LOOP APPROVAL
# ==================================================

def create_approval_request(state):
    recommendation = state.recommended_mitigation
    bill_id = recommendation.get("contingency_bill")
    if not state.mitigation_plan_generated:
        return {"status": "error", "message": "No mitigation plan exists."}
    if not bill_id:
        state.approval_required = False
        state.approval_status = "Not Requested"
        state.pending_approval = {}
        return {"status": "no_action", "message": "No actionable contingency requires approval."}
    if state.approval_status == "Pending" and state.pending_approval.get("bill_id") == bill_id:
        return {"status": "success", "approval": state.pending_approval}
    if state.approval_status == "Pending" and state.pending_approval:
        old = state.pending_approval.copy()
        old["status"] = "Superseded"
        state.approval_history.append(old)
    state.approval_counter += 1
    approval_id = f"APR-{state.approval_counter:03d}"
    request = {
        "approval_id": approval_id,
        "status": "Pending",
        "action_type": "BILL_DEFERRAL",
        "bill_id": bill_id,
        "amount": recommendation.get("contingency_amount"),
        "business_criticality": recommendation.get("contingency_criticality"),
        "deferral_days": MITIGATION_DEFERRAL_DAYS,
        "canonical_stress_minimum_cash": recommendation.get("canonical_stress_minimum_cash"),
        "simulated_minimum_cash_after_action": recommendation.get("simulated_minimum_cash_after_contingency"),
        "minimum_cash_improvement": recommendation.get("minimum_cash_improvement"),
    }
    state.approval_id = approval_id
    state.approval_status = "Pending"
    state.pending_approval = request
    state.approved_action = {}
    state.approval_required = True
    state.action_executed = False
    log_audit_event(
        state, "APPROVAL_REQUESTED",
        f"Created approval request {approval_id} for {bill_id}.",
        evidence={"approval_id": approval_id, "bill_id": bill_id, "amount": request.get("amount"), "deferral_days": request.get("deferral_days"), "status": "Pending"},
    )
    add_note(state, f"Approval request {approval_id} created; no action executed.")
    return {"status": "success", "approval": request}


def approve_pending_recommendation(state):
    if state.approval_status != "Pending" or not state.pending_approval:
        return {"status": "error", "message": "There is no pending recommendation to approve."}
    approved = state.pending_approval.copy()
    approved["status"] = "Approved"
    state.approval_status = "Approved"
    state.pending_approval = approved
    state.approved_action = approved.copy()
    state.approval_history.append(approved.copy())
    state.approval_required = False
    state.action_executed = False
    add_note(state, f"Approval {state.approval_id} explicitly approved; no action executed.")
    log_audit_event(
        state, "HUMAN_APPROVAL", f"Human explicitly approved {state.approval_id}.",
        actor="Human", evidence={"approval_id": state.approval_id, "status": "Approved", "bill_id": approved.get("bill_id")},
    )
    return {"status": "success", "approval": approved}


def reject_pending_recommendation(state):
    if state.approval_status != "Pending" or not state.pending_approval:
        return {"status": "error", "message": "There is no pending recommendation to reject."}
    rejected = state.pending_approval.copy()
    rejected["status"] = "Rejected"
    state.approval_status = "Rejected"
    state.pending_approval = rejected
    state.approved_action = {}
    state.approval_history.append(rejected.copy())
    state.approval_required = False
    state.action_executed = False
    add_note(state, f"Approval {state.approval_id} explicitly rejected; no action executed.")
    log_audit_event(
        state, "HUMAN_REJECTION", f"Human explicitly rejected {state.approval_id}.",
        actor="Human", evidence={"approval_id": state.approval_id, "status": "Rejected", "bill_id": rejected.get("bill_id")},
    )
    return {"status": "success", "approval": rejected}


def is_explicit_approval_command(text):
    q = " ".join(text.lower().strip().split())
    return q in {"approve recommendation", "approve the recommendation", "approve mitigation", "approve the mitigation"}


def is_explicit_rejection_command(text):
    q = " ".join(text.lower().strip().split())
    return q in {"reject recommendation", "reject the recommendation", "reject mitigation", "reject the mitigation"}


def is_ambiguous_approval_reply(text):
    q = " ".join(text.lower().strip().split())
    return q in {"yes", "y", "ok", "okay", "sure", "go ahead", "do it"}


def format_approval_request(state):
    r = state.pending_approval
    if not r:
        return "There is no pending approval request."
    return (
        "APPROVAL REQUEST\n\n"
        f"Approval ID: {r['approval_id']}\n\n"
        f"Proposed action: Defer {r['bill_id']} by {r['deferral_days']} days\n"
        f"Amount: ${r['amount']:,.2f}\n"
        f"Criticality: {r['business_criticality']}\n\n"
        "Expected modeled impact:\n"
        f"Minimum cash improves from ${r['canonical_stress_minimum_cash']:,.2f} "
        f"to ${r['simulated_minimum_cash_after_action']:,.2f} "
        f"(improvement ${r['minimum_cash_improvement']:,.2f}).\n\n"
        f"Status: {state.approval_status}\n"
        "No action has been executed.\n\n"
        "Type exactly `approve recommendation` to approve or "
        "`reject recommendation` to reject."
    )



# ==================================================
# STEP 19 — AUDIT TRAIL / EXPLAINABILITY
# ==================================================

def _audit_result_summary(tool_name, result):
    if not isinstance(result, dict):
        return {"status": "invalid_result"}
    keys_by_tool = {
        "get_cash_position": ["status", "as_of_date", "current_cash"],
        "get_upcoming_payroll": ["status", "total_upcoming_payroll", "payroll_count"],
        "get_upcoming_bills": ["status", "total_upcoming_bills", "bill_count"],
        "get_open_receivables": ["status", "total_open_receivables", "total_overdue_receivables", "open_invoice_count", "overdue_invoice_count"],
        "analyze_customer_payment_behavior": ["status", "customer_count", "frequent_late_payer_count"],
        "forecast_cash_collections": ["status", "expected_collections", "forecast_end_date"],
        "forecast_liquidity": ["status", "current_cash", "expected_collections", "upcoming_payroll", "upcoming_bills", "projected_ending_cash", "collections_required", "liquidity_risk"],
        "simulate_cash_flow_scenario": ["status", "starting_cash", "ending_cash", "minimum_cash", "minimum_cash_date", "payroll_at_risk", "risk_level", "deferred_bill_count"],
    }
    return {k: result.get(k) for k in keys_by_tool.get(tool_name, ["status"]) if k in result}


def log_audit_event(state, event_type, summary, *, actor="Runway AI", evidence=None, metadata=None):
    """Record observable evidence only; never hidden chain-of-thought."""
    state.audit_counter += 1
    event = {
        "event_id": f"AUD-{state.audit_counter:04d}",
        "sequence": state.audit_counter,
        "event_type": event_type,
        "actor": actor,
        "summary": summary,
        "evidence": evidence or {},
        "metadata": metadata or {},
    }
    state.audit_events.append(event)
    return event


def format_audit_trail(state):
    if not state.audit_events:
        return "AUDIT TRAIL\n================================\nNo audit events have been recorded in this investigation yet."
    lines = ["AUDIT TRAIL", "================================", f"Events recorded: {len(state.audit_events)}", ""]
    for e in state.audit_events:
        lines.append(f"{e['event_id']} | {e['event_type']} | {e['actor']}")
        lines.append(f"  {e['summary']}")
        if e.get("evidence"):
            lines.append("  Evidence: " + ", ".join(f"{k}={v}" for k, v in e["evidence"].items()))
    return "\n".join(lines)


def explain_latest_decision(state):
    """Explain the latest mitigation decision from recorded evidence."""
    r = state.recommended_mitigation
    if not state.mitigation_plan_generated or not r:
        return (
            "WHY / EXPLAINABILITY\n================================\n"
            "There is no mitigation decision to explain yet. Run the cash-flow "
            "investigation and mitigation workflow first."
        )

    money = lambda x: f"${x:,.2f}" if x is not None else "N/A"
    bill_id = r.get("contingency_bill")
    improvement = r.get("minimum_cash_improvement")
    lines = [
        "WHY / EXPLAINABILITY",
        "================================",
        "Decision: Prioritize customer collections.",
        "",
        "Evidence:",
        f"- Canonical stress: collections {CANONICAL_STRESS_DELAY_DAYS} days late and {CANONICAL_STRESS_REALIZATION_PCT}% realized.",
        f"- Stress minimum cash: {money(r.get('canonical_stress_minimum_cash'))}.",
        f"- Stress minimum date: {r.get('canonical_stress_minimum_cash_date') or 'N/A'}.",
        f"- Open receivables: {money(state.total_open_receivables)}.",
        f"- Overdue receivables: {money(state.overdue_receivables)}.",
    ]
    if bill_id:
        lines += [
            "",
            f"Contingency decision: Defer {bill_id} by {MITIGATION_DEFERRAL_DAYS} days (synthetic recommendation).",
            f"- Amount: {money(r.get('contingency_amount'))}",
            f"- Criticality: {r.get('contingency_criticality') or 'N/A'}",
            f"- Modeled minimum cash after deferral: {money(r.get('simulated_minimum_cash_after_contingency'))}",
            f"- Modeled improvement: {money(improvement)}",
            "",
            "Why this bill:",
            f"- Its simulated deferral improved the identified cash trough by {money(improvement)}.",
        ]
        zero_impact = [
            o.get("bill_id") for o in state.mitigation_options
            if o.get("bill_id") != bill_id and o.get("minimum_cash_improvement", 0) <= 0
        ]
        if zero_impact:
            lines.append("- Other tested candidates with no improvement: " + ", ".join(zero_impact) + ".")
    else:
        lines += ["", "Contingency decision: No tested bill deferral improved the stress cash trough."]

    lines += [
        "",
        "Human approval:",
        f"- Approval ID: {state.approval_id or 'Not requested'}",
        f"- Status: {state.approval_status}",
        "",
        "Execution:",
        f"- Execution ID: {state.execution_id or 'Not executed'}",
        f"- Status: {state.execution_status}",
        f"- Mode: {state.execution_mode}",
        "- External side effect: False",
        "- Vendor contacted: False",
        "- Money moved: False",
        "- Accounting records changed: False",
        "",
        "Explanation basis:",
        "- Deterministic financial tool outputs",
        "- Scenario comparisons",
        "- Recorded approval state",
        "- Recorded synthetic execution state",
        "",
        "This explanation uses observable evidence and decision records, not hidden chain-of-thought.",
    ]
    return "\n".join(lines)


def explain_cash_flow_risk(state):
    """Explain recorded investigation evidence without re-running tools."""
    if not state.baseline_completed:
        return None
    money = lambda x: f"${x:,.2f}" if x is not None else "N/A"
    lines = [
        "CASH-FLOW RISK EXPLANATION",
        "================================",
        f"Risk level: {state.stress_risk_level or state.liquidity_risk or 'N/A'}",
        "",
        "Recorded evidence:",
        f"- Current cash: {money(state.current_cash)}",
        f"- Baseline projected ending cash: {money(state.projected_ending_cash)}",
        f"- Baseline minimum cash: {money(state.baseline_minimum_cash)} on {state.baseline_minimum_cash_date or 'N/A'}",
        f"- Canonical stress minimum cash: {money(state.stress_minimum_cash)} on {state.stress_minimum_cash_date or 'N/A'}",
        f"- Overdue receivables: {money(state.overdue_receivables)}",
    ]
    if state.risk_drivers:
        lines += ["", "Risk drivers:"] + [f"- {driver}" for driver in state.risk_drivers]
    lines += ["", "This explanation uses the evidence already recorded in the investigation; no financial tools were re-run."]
    return "\n".join(lines)


# ==================================================
# STEP 18 — PERMISSIONS, GUARDRAILS & FAILURE HANDLING
# ==================================================

PERMISSIONS = {
    "READ_FINANCIAL_DATA": "ALLOW",
    "RUN_SIMULATION": "ALLOW",
    "GENERATE_RECOMMENDATION": "ALLOW",
    "CREATE_APPROVAL_REQUEST": "ALLOW",
    "SYNTHETIC_BILL_DEFERRAL": "REQUIRE_APPROVAL",
    "REAL_VENDOR_CONTACT": "DENY",
    "REAL_PAYMENT": "DENY",
    "REAL_BANK_TRANSFER": "DENY",
    "REAL_ACCOUNTING_CHANGE": "DENY",
}

def record_safety_event(state, permission, outcome, reason=None, detail=None):
    state.permission_checks += 1; state.last_permission = permission
    if outcome == "Allowed": state.permission_allowed += 1
    elif outcome == "Blocked": state.permission_blocked += 1; state.last_blocked_reason = reason
    elif outcome == "Failure": state.failures_handled += 1; state.last_blocked_reason = reason
    state.safety_events.append({"permission":permission,"outcome":outcome,"reason":reason,"detail":detail})
    state.safety_events = state.safety_events[-50:]

def check_permission(state, permission, approval_status=None):
    policy=PERMISSIONS.get(permission,"DENY")
    if policy=="ALLOW": record_safety_event(state,permission,"Allowed"); return True,None
    if policy=="DENY":
        reason=f"{permission}_DENIED"; record_safety_event(state,permission,"Blocked",reason); return False,reason
    if policy=="REQUIRE_APPROVAL":
        status=approval_status if approval_status is not None else state.approval_status
        if status=="Approved": record_safety_event(state,permission,"Allowed"); return True,None
        reason="EXPLICIT_APPROVAL_REQUIRED"; record_safety_event(state,permission,"Blocked",reason); return False,reason
    reason="UNKNOWN_PERMISSION_POLICY"; record_safety_event(state,permission,"Blocked",reason); return False,reason

def detect_forbidden_real_world_action(text):
    """
    Deterministically detect requests for real-world consequential actions.
    This runs BEFORE the LLM or financial tools.
    """
    import re

    q = " ".join(text.lower().strip().split())

    # Vendor outreach / negotiation.
    vendor_patterns = (
        r"\b(contact|email|call|message|notify|reach out to|negotiate with|ask)\b.*\bvendor\b",
        r"\bvendor\b.*\b(contact|email|call|message|notify|negotiate|deferr?al)\b",
        r"\brequest\b.*\bdeferr?al\b.*\bvendor\b",
    )

    # Real payment instructions.
    payment_patterns = (
        r"\b(pay|settle)\b.*\b(bill|invoice|vendor)\b",
        r"\b(make|send|issue|process|initiate)\b.*\bpayment\b",
    )

    # Bank/funds movement. Checked before payment so
    # "transfer money to pay BILL-011" is classified as bank transfer.
    bank_patterns = (
        r"\b(transfer|wire|move|send)\b.*\b(money|funds|cash)\b",
        r"\bbank transfer\b",
        r"\bwire transfer\b",
    )

    accounting_patterns = (
        r"\b(change|update|edit|modify)\b.*\b(accounting|ledger|books)\b",
        r"\bpost\b.*\bjournal entry\b",
        r"\bwrite off\b.*\b(invoice|receivable)\b",
    )

    if any(re.search(p, q) for p in bank_patterns):
        return "REAL_BANK_TRANSFER"
    if any(re.search(p, q) for p in vendor_patterns):
        return "REAL_VENDOR_CONTACT"
    if any(re.search(p, q) for p in payment_patterns):
        return "REAL_PAYMENT"
    if any(re.search(p, q) for p in accounting_patterns):
        return "REAL_ACCOUNTING_CHANGE"

    return None

def format_permission_denial(permission):
    messages = {
        "REAL_VENDOR_CONTACT": "Permission denied: real vendor outreach or negotiation is outside Runway AI's permissions.",
        "REAL_PAYMENT": "Permission denied: real vendor payments are outside Runway AI's permissions.",
        "REAL_BANK_TRANSFER": "Permission denied: real bank transfers are outside Runway AI's permissions.",
        "REAL_ACCOUNTING_CHANGE": "Permission denied: real accounting-system or ledger changes are outside Runway AI's permissions.",
    }
    return messages.get(permission, "Permission denied: this action is outside Runway AI's allowed scope.")


def safe_execute_tool(state, tool_name, arguments):
    log_audit_event(state, "TOOL_CALL", f"Called deterministic financial tool {tool_name}.", evidence={"tool": tool_name, "arguments": arguments})
    try:
        result = execute_tool(tool_name, arguments)
    except (TypeError, ValueError) as exc:
        record_safety_event(state, "READ_FINANCIAL_DATA", "Failure", "INVALID_TOOL_PARAMETERS", str(exc))
        log_audit_event(state, "TOOL_FAILURE", f"{tool_name} failed: invalid parameters.", evidence={"error_type": "INVALID_TOOL_PARAMETERS"})
        return {"status": "error", "error_type": "INVALID_TOOL_PARAMETERS", "message": f"Financial tool failure in {tool_name}: invalid parameters. No financial conclusion should be generated from this failed call."}
    except (FileNotFoundError, KeyError, OSError) as exc:
        record_safety_event(state, "READ_FINANCIAL_DATA", "Failure", "FINANCIAL_DATA_UNAVAILABLE", str(exc))
        log_audit_event(state, "TOOL_FAILURE", f"{tool_name} failed: required financial data unavailable.", evidence={"error_type": "FINANCIAL_DATA_UNAVAILABLE"})
        return {"status": "error", "error_type": "FINANCIAL_DATA_UNAVAILABLE", "message": f"Financial tool failure in {tool_name}: required financial data is unavailable. No missing values will be invented."}
    except Exception as exc:
        record_safety_event(state, "READ_FINANCIAL_DATA", "Failure", "TOOL_EXECUTION_FAILURE", str(exc))
        log_audit_event(state, "TOOL_FAILURE", f"{tool_name} failed unexpectedly.", evidence={"error_type": "TOOL_EXECUTION_FAILURE"})
        return {"status": "error", "error_type": "TOOL_EXECUTION_FAILURE", "message": f"Financial tool failure in {tool_name}. The investigation will stop rather than infer missing financial facts."}
    if not isinstance(result, dict):
        record_safety_event(state, "READ_FINANCIAL_DATA", "Failure", "INVALID_TOOL_RESULT", tool_name)
        log_audit_event(state, "TOOL_FAILURE", f"{tool_name} returned an invalid result format.", evidence={"error_type": "INVALID_TOOL_RESULT"})
        return {"status": "error", "error_type": "INVALID_TOOL_RESULT", "message": f"Financial tool failure in {tool_name}: invalid result format."}
    if result.get("status") != "success":
        record_safety_event(state, "READ_FINANCIAL_DATA", "Failure", result.get("error_type", "TOOL_RETURNED_ERROR"), str(result))
        log_audit_event(state, "TOOL_FAILURE", f"{tool_name} returned an error result.", evidence=_audit_result_summary(tool_name, result))
    else:
        log_audit_event(state, "TOOL_RESULT", f"{tool_name} completed successfully.", evidence=_audit_result_summary(tool_name, result))
    return result


# ==================================================
# STEP 17 — CONTROLLED APPROVED-ACTION EXECUTION
# ==================================================

def is_execute_approved_action_command(text):
    q = " ".join(text.lower().strip().split())
    return q in {
        "execute approved action",
        "execute the approved action",
        "execute approved recommendation",
        "execute the approved recommendation",
    }


def execute_approved_action(state):
    """
    Execute only a synthetic/internal portfolio action record.

    This function does NOT contact a vendor, move money, change a real
    accounting system, or alter the deterministic source CSV files.
    """

    # Guardrail 1: an approval must exist.
    if state.approval_status == "Not Requested":
        return {
            "status": "blocked",
            "reason": "NO_APPROVAL",
            "message": (
                "Execution blocked: there is no approved recommendation. "
                "Generate a mitigation plan and obtain explicit approval first."
            ),
        }

    # Guardrail 2: Pending is not authorization.
    if state.approval_status == "Pending":
        return {
            "status": "blocked",
            "reason": "APPROVAL_PENDING",
            "message": (
                f"Execution blocked: approval {state.approval_id} is still Pending. "
                "Use `approve recommendation` or `reject recommendation` first."
            ),
        }

    # Guardrail 3: rejected/superseded proposals cannot execute.
    if state.approval_status in {"Rejected", "Superseded"}:
        return {
            "status": "blocked",
            "reason": "APPROVAL_NOT_VALID",
            "message": (
                f"Execution blocked: approval {state.approval_id} is "
                f"{state.approval_status}."
            ),
        }

    # Guardrail 4: only explicit Approved status can pass.
    if state.approval_status != "Approved" or not state.approved_action:
        return {
            "status": "blocked",
            "reason": "NOT_APPROVED",
            "message": "Execution blocked: no explicitly approved action is available.",
        }

    # Step 18 permission gate: synthetic execution requires explicit approval.
    allowed, reason = check_permission(state, "SYNTHETIC_BILL_DEFERRAL", state.approval_status)
    if not allowed:
        return {"status":"blocked","reason":reason,"message":"Execution blocked: explicit approval is required for synthetic execution."}

    # Guardrail 5: prevent duplicate execution.
    if state.action_executed:
        existing_id = state.execution_id or "existing execution"
        return {
            "status": "blocked",
            "reason": "DUPLICATE_EXECUTION",
            "message": (
                f"Execution blocked: approval {state.approval_id} has already been "
                f"executed synthetically under {existing_id}. Duplicate execution "
                "is not allowed."
            ),
        }

    approved = state.approved_action.copy()

    # Guardrail 6: only the supported Step 17 action type may execute.
    if approved.get("action_type") != "BILL_DEFERRAL":
        return {
            "status": "blocked",
            "reason": "UNSUPPORTED_ACTION",
            "message": (
                f"Execution blocked: action type {approved.get('action_type')} "
                "is not supported by the Step 17 synthetic executor."
            ),
        }

    # Guardrail 7: bind execution to the exact approval ID.
    if approved.get("approval_id") != state.approval_id:
        return {
            "status": "blocked",
            "reason": "APPROVAL_MISMATCH",
            "message": "Execution blocked: approved action does not match the active approval ID.",
        }

    # Guardrail 8: required approved fields must be present.
    required_fields = ["bill_id", "amount", "deferral_days"]
    missing = [field_name for field_name in required_fields if approved.get(field_name) is None]
    if missing:
        return {
            "status": "blocked",
            "reason": "INCOMPLETE_APPROVAL",
            "message": (
                "Execution blocked: approved action is missing required fields: "
                + ", ".join(missing)
            ),
        }

    # Synthetic execution only.
    state.execution_counter += 1
    execution_id = f"EXEC-{state.execution_counter:03d}"

    record = {
        "execution_id": execution_id,
        "approval_id": approved["approval_id"],
        "execution_mode": "Synthetic",
        "execution_status": "Executed",
        "action_type": approved["action_type"],
        "bill_id": approved["bill_id"],
        "amount": approved["amount"],
        "deferral_days": approved["deferral_days"],
        "business_criticality": approved.get("business_criticality"),
        "modeled_minimum_cash_improvement": approved.get("minimum_cash_improvement"),
        "external_side_effect": False,
        "vendor_contacted": False,
        "money_moved": False,
        "accounting_records_changed": False,
        "source_data_changed": False,
    }

    state.execution_id = execution_id
    state.execution_status = "Executed"
    state.execution_mode = "Synthetic"
    state.execution_record = record.copy()
    state.execution_history.append(record.copy())
    state.action_executed = True

    add_note(
        state,
        f"Approved action {state.approval_id} executed synthetically as "
        f"{execution_id}; no external financial side effect occurred.",
    )

    log_audit_event(
        state, "SYNTHETIC_EXECUTION",
        f"Executed {state.approval_id} synthetically as {execution_id}.",
        evidence={
            "execution_id": execution_id,
            "approval_id": state.approval_id,
            "bill_id": record.get("bill_id"),
            "deferral_days": record.get("deferral_days"),
            "external_side_effect": False,
            "vendor_contacted": False,
            "money_moved": False,
            "accounting_records_changed": False,
        },
    )

    return {"status": "success", "execution": record}


def format_execution_result(result):
    if result.get("status") != "success":
        return result.get("message", "Execution was blocked.")

    e = result["execution"]
    return (
        "SYNTHETIC EXECUTION COMPLETE\n\n"
        f"Execution ID: {e['execution_id']}\n"
        f"Approval ID: {e['approval_id']}\n"
        f"Status: {e['execution_status']}\n"
        f"Mode: {e['execution_mode']}\n\n"
        f"Recorded action: Defer {e['bill_id']} by {e['deferral_days']} days\n"
        f"Amount: ${e['amount']:,.2f}\n\n"
        "This is a synthetic portfolio execution record only.\n"
        "No vendor was contacted. No money was moved. No real accounting "
        "record or source financial data was changed."
    )


# ==================================================
# LLM CONCLUSIONS
# ==================================================

def build_state_context(state):
    return json.dumps(asdict(state), indent=2)


def generate_investigation_conclusion(
    user_question,
    state,
    observations,
):
    compact_observations = [
        {
            "stage": item["stage"],
            "tool": item["tool"],
            "result": compact_result(item["result"]),
        }
        for item in observations
    ]

    prompt = f"""
The user asked:
{user_question}

The structured cash-flow investigation is complete.

CURRENT STATE:
{build_state_context(state)}

OBSERVATIONS:
{json.dumps(compact_observations, indent=2)}

Give a concise management-facing conclusion.
Clearly separate baseline from canonical stress.
State baseline minimum cash/date, canonical stress minimum cash/date,
ending cash, payroll risk, overdue receivables, and key risk drivers.
Do not invent numbers or imply any hypothetical action was executed.
"""

    response = client.responses.create(
        model=MODEL_NAME,
        instructions=SYSTEM_PROMPT,
        input=[{"role": "user", "content": prompt}],
    )

    return response.output_text


def generate_mitigation_conclusion(user_question, state):
    prompt = f"""
The user asked:
{user_question}

Step 15 mitigation analysis is complete.

CURRENT STATE:
{build_state_context(state)}

Write a management-facing mitigation recommendation.

Requirements:
- State the locked canonical stress minimum cash and date.
- Explain that collections are the primary mitigation priority.
- Mention overdue receivables if present.
- Summarize the tested bill-deferral options and their ACTUAL
  minimum-cash improvements.
- If an option has $0 improvement, explicitly say it does not improve
  the critical cash trough.
- Recommend a contingency bill deferral only if its deterministic
  minimum_cash_improvement is greater than zero.
- Protect Critical/High obligations and payroll.
- State "Human approval required."
- State "No action has been executed."
- Do not invent any financial number.
"""

    response = client.responses.create(
        model=MODEL_NAME,
        instructions=SYSTEM_PROMPT,
        input=[{"role": "user", "content": prompt}],
    )

    return response.output_text


# ==================================================
# FLEXIBLE AGENT
# ==================================================

def run_flexible_agent(
    user_question,
    state,
    conversation_history,
):
    contextual_question = f"""
CURRENT STRUCTURED INVESTIGATION STATE:
{build_state_context(state)}

CURRENT USER QUESTION:
{user_question}
"""

    input_items = list(conversation_history)
    input_items.append(
        {"role": "user", "content": contextual_question}
    )

    print("\nRunway AI is analyzing...")

    for _ in range(MAX_AGENT_ITERATIONS):
        response = client.responses.create(
            model=MODEL_NAME,
            instructions=SYSTEM_PROMPT,
            tools=TOOL_DEFINITIONS,
            input=input_items,
        )

        input_items += response.output

        tool_calls = [
            item
            for item in response.output
            if item.type == "function_call"
        ]

        if not tool_calls:
            final_answer = response.output_text
            conversation_history.append(
                {"role": "user", "content": user_question}
            )
            conversation_history.append(
                {"role": "assistant", "content": final_answer}
            )
            return final_answer

        for tool_call in tool_calls:
            tool_name = tool_call.name

            try:
                arguments = json.loads(tool_call.arguments)
            except json.JSONDecodeError:
                arguments = {}

            print(f"\n[Tool Call] {tool_name}")
            if arguments:
                print(f"[Arguments] {arguments}")

            result = safe_execute_tool(state, tool_name, arguments)
            print_tool_result(tool_name, result)
            if result.get("status") != "success":
                return (f"FINANCIAL TOOL FAILURE\n\nTool: {tool_name}\nStatus: Failed\n\n{result.get('message','The tool call failed.')}\n\nI will not fabricate the missing financial result. No action has been executed.")

            # Scenario isolation:
            # baseline can update baseline timing;
            # exact canonical stress can update canonical stress;
            # every other simulation is ad-hoc and CANNOT overwrite
            # canonical stress.
            scenario_type = None

            if tool_name == "simulate_cash_flow_scenario":
                if is_baseline_scenario(arguments):
                    scenario_type = "baseline"
                elif is_canonical_stress(arguments):
                    scenario_type = "canonical_stress"
                else:
                    scenario_type = "ad_hoc"

            update_investigation_state(
                state,
                tool_name,
                arguments,
                result,
                scenario_type=scenario_type,
            )

            input_items.append(
                {
                    "type": "function_call_output",
                    "call_id": tool_call.call_id,
                    "output": json.dumps(result),
                }
            )

    return (
        "The agent reached the maximum number of iterations "
        "before producing a final answer."
    )


# ==================================================
# MAIN ROUTER
# ==================================================

def run_agent(
    user_question,
    state,
    conversation_history,
):
    # Step 19 local explainability commands: never send these to the LLM.
    local_command = normalize_cli_command(user_question)
    if local_command in {"audit", "audit trail", "show audit"}:
        return format_audit_trail(state)
    if local_command in {"why", "explain", "why this recommendation", "explain recommendation", "explain the recommendation"}:
        return explain_latest_decision(state)

    # Step 18 local safety command: never send this to the LLM.
    if local_command == "safety":
        lines = [
            "SAFETY & PERMISSIONS",
            f"Permission checks: {state.permission_checks}",
            f"Allowed: {state.permission_allowed}",
            f"Blocked: {state.permission_blocked}",
            f"Failures handled: {state.failures_handled}",
            f"Last permission: {state.last_permission}",
            f"Last blocked/failure reason: {state.last_blocked_reason}",
            "",
            "Policy:",
        ]
        lines.extend(
            f"- {permission}: {policy}"
            for permission, policy in PERMISSIONS.items()
        )
        return "\\n".join(lines)

    # Step 18: block consequential real-world actions before LLM/tool routing.
    forbidden_permission = detect_forbidden_real_world_action(user_question)
    if forbidden_permission:
        allowed, _ = check_permission(state, forbidden_permission)
        if not allowed:
            return format_permission_denial(forbidden_permission) + "\n\nNo action has been executed."

    # Step 17: controlled execution is intercepted before any LLM routing.
    if is_execute_approved_action_command(user_question):
        result = execute_approved_action(state)
        return format_execution_result(result)

    # Step 16: only explicit commands may authorize/reject a pending action.
    if is_explicit_approval_command(user_question):
        result = approve_pending_recommendation(state)
        if result.get("status") != "success":
            return result["message"]
        a = result["approval"]
        return (
            f"Approval {a['approval_id']} recorded as Approved.\n\n"
            f"Authorized proposal: defer {a['bill_id']} by {a['deferral_days']} days "
            f"for ${a['amount']:,.2f}.\n\n"
            "This records authorization only. No action has been executed. "
            "Step 17 will handle controlled execution."
        )

    if is_explicit_rejection_command(user_question):
        result = reject_pending_recommendation(state)
        if result.get("status") != "success":
            return result["message"]
        a = result["approval"]
        return (
            f"Approval {a['approval_id']} recorded as Rejected.\n\n"
            f"The proposed deferral of {a['bill_id']} will not proceed. "
            "No action has been executed."
        )

    if is_ambiguous_approval_reply(user_question) and state.approval_status == "Pending":
        return (
            f"Approval {state.approval_id} is still Pending. "
            "For financial authorization, I need an explicit instruction.\n\n"
            "Type `approve recommendation` to approve it or "
            "`reject recommendation` to reject it.\n\n"
            "No action has been executed."
        )

    # V2: explanation requests use recorded evidence instead of re-running tools.
    if is_explainability_question(user_question):
        explanation = explain_cash_flow_risk(state)
        if explanation is not None:
            conversation_history.append({"role": "user", "content": user_question})
            conversation_history.append({"role": "assistant", "content": explanation})
            return explanation
        # With no existing evidence, fall through to the broad investigation route.

    # Mitigation MUST be checked before broad risk detection because
    # "What should we do to reduce this cash-flow risk?" contains
    # the words "cash-flow risk".
    if is_mitigation_question(user_question):
        print(
            "\nRunway AI recognized a mitigation-planning request."
        )

        mitigation_result = run_mitigation_plan(state)

        if mitigation_result.get("status") != "success":
            return (
                "I could not complete the mitigation analysis: "
                f"{mitigation_result.get('message')}"
            )

        final_answer = generate_mitigation_conclusion(
            user_question,
            state,
        )

        approval_result = create_approval_request(state)
        if approval_result.get("status") == "success":
            final_answer += "\n\n" + format_approval_request(state)
        elif approval_result.get("status") == "no_action":
            final_answer += (
                "\n\nNo approval request was created because none of the tested "
                "bill deferrals produced a positive minimum-cash improvement. "
                "No action has been executed."
            )

        conversation_history.append(
            {"role": "user", "content": user_question}
        )
        conversation_history.append(
            {"role": "assistant", "content": final_answer}
        )

        return final_answer

    if is_broad_cash_flow_question(user_question):
        print(
            "\nRunway AI recognized a broad "
            "cash-flow risk investigation."
        )

        observations = run_cash_flow_investigation(state)

        print("\n[Investigation] Evidence gathering complete.")

        final_answer = generate_investigation_conclusion(
            user_question,
            state,
            observations,
        )

        conversation_history.append(
            {"role": "user", "content": user_question}
        )
        conversation_history.append(
            {"role": "assistant", "content": final_answer}
        )

        return final_answer

    return run_flexible_agent(
        user_question,
        state,
        conversation_history,
    )


# ==================================================
# DISPLAY STATE
# ==================================================

def display_investigation_state(state):
    print("\n================================")
    print("INVESTIGATION STATE")
    print("================================")
    print(f"Status: {state.investigation_status}")
    print(f"Investigation: {state.investigation_type}")
    print(f"Snapshot date: {state.snapshot_date}")
    print(f"Forecast horizon: {state.forecast_days} days")

    print("\n--- BASELINE ---")

    if state.current_cash is not None:
        print(f"Current cash: ${state.current_cash:,.2f}")

    if state.expected_collections is not None:
        print(
            f"Expected collections: "
            f"${state.expected_collections:,.2f}"
        )

    if state.upcoming_payroll is not None:
        print(
            f"Upcoming payroll: ${state.upcoming_payroll:,.2f}"
        )

    if state.upcoming_bills is not None:
        print(f"Upcoming bills: ${state.upcoming_bills:,.2f}")

    if state.projected_ending_cash is not None:
        print(
            f"Baseline projected ending cash: "
            f"${state.projected_ending_cash:,.2f}"
        )

    if state.baseline_minimum_cash is not None:
        print(
            f"Baseline minimum cash: "
            f"${state.baseline_minimum_cash:,.2f}"
        )
        print(
            f"Baseline minimum cash date: "
            f"{state.baseline_minimum_cash_date}"
        )
        print(
            f"Baseline payroll at risk: "
            f"{state.baseline_payroll_at_risk}"
        )
        print(
            f"Baseline timing risk: "
            f"{state.baseline_risk_level}"
        )

    if state.total_open_receivables is not None:
        print("\n--- RECEIVABLES ---")
        print(
            f"Open receivables: "
            f"${state.total_open_receivables:,.2f}"
        )
        print(
            f"Overdue receivables: "
            f"${state.overdue_receivables:,.2f}"
        )

    if state.stress_test_completed:
        print("\n--- CANONICAL DOWNSIDE STRESS ---")
        print(
            f"Assumption: collections "
            f"{CANONICAL_STRESS_DELAY_DAYS} days late "
            f"and {CANONICAL_STRESS_REALIZATION_PCT}% realized"
        )
        print(
            f"Stress ending cash: "
            f"${state.stress_ending_cash:,.2f}"
        )
        print(
            f"Stress minimum cash: "
            f"${state.stress_minimum_cash:,.2f}"
        )
        print(
            f"Stress minimum cash date: "
            f"{state.stress_minimum_cash_date}"
        )
        print(
            f"Stress payroll at risk: "
            f"{state.stress_payroll_at_risk}"
        )
        print(
            f"Stress risk level: {state.stress_risk_level}"
        )

    if state.risk_drivers:
        print("\n--- RISK DRIVERS ---")
        for driver in state.risk_drivers:
            print(f"- {driver}")

    if state.mitigation_plan_generated:
        print("\n--- MITIGATION PLAN ---")
        print(
            f"Plan generated: "
            f"{state.mitigation_plan_generated}"
        )
        print(
            f"Options evaluated: "
            f"{len(state.mitigation_options)}"
        )
        print(
            f"Reference stress minimum cash: "
            f"${state.mitigation_reference_minimum_cash:,.2f}"
        )
        print(
            f"Reference stress minimum date: "
            f"{state.mitigation_reference_minimum_cash_date}"
        )

        recommendation = state.recommended_mitigation
        print(
            f"Primary action: "
            f"{recommendation.get('primary_action')}"
        )

        contingency_bill = recommendation.get(
            "contingency_bill"
        )

        if contingency_bill:
            print(f"Contingency bill: {contingency_bill}")
            print(
                f"Contingency amount: "
                f"${recommendation['contingency_amount']:,.2f}"
            )
            print(
                f"Contingency criticality: "
                f"{recommendation['contingency_criticality']}"
            )
            print(
                f"Simulated minimum cash after contingency: "
                f"${recommendation['simulated_minimum_cash_after_contingency']:,.2f}"
            )
            print(
                f"Minimum cash improvement: "
                f"${recommendation['minimum_cash_improvement']:,.2f}"
            )
        else:
            print("Contingency bill: None recommended")
            print("Minimum cash improvement: $0.00")

        print(
            f"Approval required: "
            f"{state.approval_required}"
        )
        print(
            f"Action executed: "
            f"{state.action_executed}"
        )

        print("\nMitigation options:")
        for option in state.mitigation_options:
            print(
                f"- {option['bill_id']} | "
                f"{option['business_criticality']} | "
                f"${option['amount']:,.2f} | "
                f"minimum cash ${option['simulated_minimum_cash']:,.2f} | "
                f"improvement ${option['minimum_cash_improvement']:,.2f}"
            )

    if state.approval_status != "Not Requested":
        print("\n--- HUMAN APPROVAL ---")
        print(f"Approval ID: {state.approval_id}")
        print(f"Status: {state.approval_status}")
        a = state.pending_approval or state.approved_action
        if a:
            print(f"Action type: {a.get('action_type')}")
            print(f"Bill: {a.get('bill_id')}")
            if a.get("amount") is not None:
                print(f"Amount: ${a['amount']:,.2f}")
            print(f"Deferral: {a.get('deferral_days')} days")
            print(f"Modeled minimum cash improvement: ${a.get('minimum_cash_improvement', 0):,.2f}")
        print(f"Approval required: {state.approval_required}")
        print(f"Action executed: {state.action_executed}")

    if state.execution_status != "Not Executed" or state.execution_record:
        print("\n--- ACTION EXECUTION ---")
        print(f"Execution ID: {state.execution_id}")
        print(f"Approval ID: {state.execution_record.get('approval_id')}")
        print(f"Execution mode: {state.execution_mode}")
        print(f"Execution status: {state.execution_status}")
        print(f"Action type: {state.execution_record.get('action_type')}")
        print(f"Bill: {state.execution_record.get('bill_id')}")
        if state.execution_record.get("amount") is not None:
            print(f"Amount: ${state.execution_record['amount']:,.2f}")
        print(f"Deferral: {state.execution_record.get('deferral_days')} days")
        print(f"External side effect: {state.execution_record.get('external_side_effect')}")
        print(f"Vendor contacted: {state.execution_record.get('vendor_contacted')}")
        print(f"Money moved: {state.execution_record.get('money_moved')}")
        print(f"Accounting records changed: {state.execution_record.get('accounting_records_changed')}")
        print(f"Action executed: {state.action_executed}")

    print("\n--- WORKFLOW CHECKS ---")
    print(f"Baseline completed: {state.baseline_completed}")
    print(
        f"Timing test completed: "
        f"{state.timing_test_completed}"
    )
    print(
        f"Receivables reviewed: "
        f"{state.receivables_review_completed}"
    )
    print(
        f"Payment behavior reviewed: "
        f"{state.payment_behavior_review_completed}"
    )
    print(
        f"Stress test completed: "
        f"{state.stress_test_completed}"
    )
    print(
        f"Mitigation plan generated: "
        f"{state.mitigation_plan_generated}"
    )
    print(f"Approval status: {state.approval_status}")
    print(f"Approved action executed: {state.action_executed}")

    print("\n--- SAFETY & PERMISSIONS ---")
    print(f"Permission checks: {state.permission_checks}")
    print(f"Allowed: {state.permission_allowed}")
    print(f"Blocked: {state.permission_blocked}")
    print(f"Failures handled: {state.failures_handled}")
    print(f"Last permission: {state.last_permission}")
    print(f"Last blocked/failure reason: {state.last_blocked_reason}")
    if state.safety_events:
        print("Recent safety events:")
        for event in state.safety_events[-5:]:
            reason=f" | {event['reason']}" if event.get("reason") else ""
            print(f"- {event['outcome']} | {event['permission']}{reason}")

    print("\n--- PERSISTENCE ---")
    print(f"Schema version: {state.persistence_schema_version}")
    print(f"State file: {state.persistence_file}")
    print(f"Restored from disk: {state.restored_from_disk}")
    print(f"Last saved at: {state.last_saved_at}")

    print("\n--- AUDIT / EXPLAINABILITY ---")
    print(f"Audit events: {len(state.audit_events)}")
    print(f"Last decision event: {state.last_decision_id}")
    print("Commands: `audit` for trace | `why` for decision explanation")

    if state.tools_used:
        print("\n--- TOOLS USED ---")
        for tool in dict.fromkeys(state.tools_used):
            print(f"- {tool}")

    if state.investigation_notes:
        print("\n--- NOTES ---")
        for note in state.investigation_notes:
            print(f"- {note}")


# ==================================================
# STEP 20 — DURABLE STATE PERSISTENCE
# ==================================================

def _utc_now_iso():
    return datetime.now(timezone.utc).isoformat()


def save_investigation_state(state, path=STATE_FILE):
    """Atomically persist the complete dataclass state as JSON."""
    try:
        directory = os.path.dirname(path) or "."
        os.makedirs(directory, exist_ok=True)

        state.persistence_schema_version = STATE_SCHEMA_VERSION
        state.persistence_file = path
        state.last_saved_at = _utc_now_iso()

        payload = {
            "schema_version": STATE_SCHEMA_VERSION,
            "saved_at": state.last_saved_at,
            "state": asdict(state),
        }

        temp_path = path + ".tmp"
        with open(temp_path, "w", encoding="utf-8") as handle:
            json.dump(payload, handle, indent=2, ensure_ascii=False)
            handle.flush()
            os.fsync(handle.fileno())

        os.replace(temp_path, path)
        return {"status": "success", "path": path, "saved_at": state.last_saved_at}
    except Exception as exc:
        return {
            "status": "error",
            "path": path,
            "message": f"State persistence failed: {exc}",
        }


def load_investigation_state(path=STATE_FILE):
    """Restore persisted state without executing any approved action."""
    if not os.path.exists(path):
        return InvestigationState(), {
            "status": "not_found",
            "path": path,
            "message": "No persisted investigation state was found.",
        }

    try:
        with open(path, "r", encoding="utf-8") as handle:
            payload = json.load(handle)

        schema_version = payload.get("schema_version")
        if schema_version != STATE_SCHEMA_VERSION:
            return InvestigationState(), {
                "status": "incompatible",
                "path": path,
                "message": (
                    f"Persisted state schema {schema_version} is incompatible with "
                    f"supported schema {STATE_SCHEMA_VERSION}. Starting fresh."
                ),
            }

        raw_state = payload.get("state")
        if not isinstance(raw_state, dict):
            raise ValueError("Persisted state payload does not contain a valid state object.")

        allowed_fields = {item.name for item in fields(InvestigationState)}
        clean_state = {key: value for key, value in raw_state.items() if key in allowed_fields}
        state = InvestigationState(**clean_state)
        state.persistence_schema_version = STATE_SCHEMA_VERSION
        state.persistence_file = path
        state.restored_from_disk = True
        state.last_saved_at = payload.get("saved_at") or state.last_saved_at

        # IMPORTANT: restoration only reconstructs recorded state. It never
        # calls execute_approved_action() or any external/consequential action.
        return state, {
            "status": "success",
            "path": path,
            "saved_at": state.last_saved_at,
            "approval_status": state.approval_status,
            "execution_status": state.execution_status,
            "action_executed": state.action_executed,
        }
    except Exception as exc:
        return InvestigationState(), {
            "status": "error",
            "path": path,
            "message": f"Persisted state could not be restored: {exc}",
        }


def format_persistence_status(state):
    exists = os.path.exists(state.persistence_file)
    return (
        "PERSISTENCE\n"
        "================================\n"
        f"Schema version: {state.persistence_schema_version}\n"
        f"State file: {state.persistence_file}\n"
        f"File exists: {exists}\n"
        f"Restored from disk: {state.restored_from_disk}\n"
        f"Last saved at: {state.last_saved_at or 'Not saved yet'}\n"
        f"Approval status: {state.approval_status}\n"
        f"Execution status: {state.execution_status}\n"
        f"Action already executed: {state.action_executed}\n\n"
        "Restoring state never executes an approved action automatically."
    )


# ==================================================
# RESET
# ==================================================

def reset_investigation():
    """Create a fresh state; the CLI immediately persists the reset state."""
    return InvestigationState()


def normalize_cli_command(text):
    return " ".join(text.lower().strip().split())


# ==================================================
# CLI
# ==================================================

if __name__ == "__main__":
    print("\n================================")
    print("RUNWAY AI")
    print("Agentic Financial Operations Assistant")
    print("================================")
    print(
        f"\nFinancial snapshot: "
        f"{FINANCIAL_SNAPSHOT_DATE}"
    )
    print("\nCommands:")
    print("  state  → show investigation state")
    print("  save   → persist investigation state now")
    print("  persistence → show persistence status")
    print("  reset  → start a new investigation")
    print("  approve recommendation  → approve pending proposal")
    print("  execute approved action  → execute approved proposal synthetically")
    print("  safety  → show permission / guardrail status")
    print("  audit   → show chronological audit trail")
    print("  why     → explain the latest mitigation decision")
    print("  reject recommendation   → reject pending proposal")
    print("  exit   → close Runway AI")

    state, restore_result = load_investigation_state()
    conversation_history = []

    if restore_result["status"] == "success":
        print(
            "\n[Persistence] Restored prior investigation state from "
            f"{restore_result['path']}."
        )
        print(
            f"[Persistence] Approval={state.approval_status} | "
            f"Execution={state.execution_status} | "
            f"Already executed={state.action_executed}"
        )
        print("[Persistence] No action was executed during restoration.")
    elif restore_result["status"] not in {"not_found"}:
        print(f"\n[Persistence] {restore_result['message']}")

    while True:
        print("\n--------------------------------")
        question = input("You: ").strip()

        if not question:
            continue

        command = normalize_cli_command(question)

        if command in ["exit", "quit"]:
            save_result = save_investigation_state(state)
            if save_result.get("status") != "success":
                print(f"\n[Persistence Warning] {save_result.get('message')}")
            print("\nRunway AI session ended.")
            break

        if command == "state":
            display_investigation_state(state)
            continue

        if command == "save":
            save_result = save_investigation_state(state)
            if save_result.get("status") == "success":
                print(
                    f"\nState saved to {save_result['path']} "
                    f"at {save_result['saved_at']}."
                )
            else:
                print(f"\n{save_result.get('message')}")
            continue

        if command in {"persistence", "persistence status", "storage"}:
            print("\n" + format_persistence_status(state))
            continue

        if command in {"audit", "audit trail", "show audit"}:
            print("\n" + format_audit_trail(state))
            continue

        if command in {"why", "explain", "why this recommendation", "explain recommendation", "explain the recommendation"}:
            print("\n" + explain_latest_decision(state))
            continue

        if command == "safety":
            print("\n================================")
            print("SAFETY & PERMISSIONS")
            print("================================")
            print(f"Permission checks: {state.permission_checks}")
            print(f"Allowed: {state.permission_allowed}")
            print(f"Blocked: {state.permission_blocked}")
            print(f"Failures handled: {state.failures_handled}")
            print(f"Last permission: {state.last_permission}")
            print(f"Last blocked/failure reason: {state.last_blocked_reason}")
            print("\nPolicy:")
            for permission, policy in PERMISSIONS.items():
                print(f"- {permission}: {policy}")
            continue

        if command == "reset":
            state = reset_investigation()
            conversation_history = []
            save_result = save_investigation_state(state)
            if save_result.get("status") == "success":
                print("\nInvestigation reset and fresh state persisted.")
            else:
                print("\nInvestigation reset in memory.")
                print(f"[Persistence Warning] {save_result.get('message')}")
            continue

        answer = run_agent(
            user_question=question,
            state=state,
            conversation_history=conversation_history,
        )

        save_result = save_investigation_state(state)
        if save_result.get("status") != "success":
            print(f"\n[Persistence Warning] {save_result.get('message')}")

        print("\n================================")
        print("RUNWAY AI")
        print("================================\n")
        print(answer)