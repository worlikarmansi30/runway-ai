# ==================================================
# RUNWAY AI — FINANCIAL TOOL TEST SUITE
# ==================================================

import sys
from pathlib import Path


# Allow tests to import modules from /src
PROJECT_ROOT = Path(__file__).resolve().parent.parent
SRC_DIR = PROJECT_ROOT / "src"

sys.path.insert(
    0,
    str(SRC_DIR)
)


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


SNAPSHOT_DATE = "2026-08-11"


# ==================================================
# TEST HELPER
# ==================================================

def run_test(test_name, test_function):

    try:

        test_function()

        print(
            f"PASS | {test_name}"
        )

        return True

    except AssertionError as error:

        print(
            f"FAIL | {test_name}"
        )

        print(
            f"       {error}"
        )

        return False

    except Exception as error:

        print(
            f"ERROR | {test_name}"
        )

        print(
            f"        {type(error).__name__}: {error}"
        )

        return False


# ==================================================
# TOOL 1 TEST
# CASH POSITION
# ==================================================

def test_cash_position():

    result = get_cash_position()

    assert result["status"] == "success"

    assert result["as_of_date"] == SNAPSHOT_DATE

    assert result["current_cash_balance"] == 69418.80

    assert result["transaction_count"] == 150


# ==================================================
# TOOL 2 TEST
# UPCOMING PAYROLL
# ==================================================

def test_upcoming_payroll():

    result = get_upcoming_payroll(
        as_of_date=SNAPSHOT_DATE,
        days_ahead=30
    )

    assert result["status"] == "success"

    assert result["payroll_count"] == 2

    assert result["total_upcoming_payroll"] == 72000.00

    assert (
        result["payroll_obligations"][0]["pay_date"]
        == "2026-08-14"
    )

    assert (
        result["payroll_obligations"][1]["pay_date"]
        == "2026-08-28"
    )


# ==================================================
# TOOL 3 TEST
# UPCOMING BILLS
# ==================================================

def test_upcoming_bills():

    result = get_upcoming_bills(
        as_of_date=SNAPSHOT_DATE,
        days_ahead=30
    )

    assert result["status"] == "success"

    assert result["bill_count"] == 15

    assert result["total_upcoming_bills"] == 67690.00

    assert result["critical_and_high_bills"] == 30090.00


# ==================================================
# TOOL 4 TEST
# OPEN RECEIVABLES
# ==================================================

def test_open_receivables():

    result = get_open_receivables(
        as_of_date=SNAPSHOT_DATE
    )

    assert result["status"] == "success"

    assert result["open_invoice_count"] == 18

    assert result["total_open_receivables"] > 0

    assert (
        result["overdue_receivables"]
        + result["not_yet_due_receivables"]
        == result["total_open_receivables"]
    )


# ==================================================
# TOOL 5 TEST
# CUSTOMER PAYMENT BEHAVIOR
# ==================================================

def test_payment_behavior():

    result = analyze_customer_payment_behavior(
        customer_id="CUST-003"
    )

    assert result["status"] == "success"

    assert result["customer_count"] == 1

    customer = result["payment_behavior"][0]

    assert customer["customer_id"] == "CUST-003"

    assert customer["average_days_late"] >= 0

    assert customer["payment_behavior"] in [
        "Reliable",
        "Moderate Delay",
        "Frequent Late Payer",
    ]


# ==================================================
# TOOL 6 TEST
# COLLECTION FORECAST
# ==================================================

def test_collection_forecast():

    result = forecast_cash_collections(
        as_of_date=SNAPSHOT_DATE,
        days_ahead=30
    )

    assert result["status"] == "success"

    assert result["expected_collection_count"] > 0

    assert result["total_expected_collections"] == 222500.00

    for collection in result["expected_collections"]:

        assert (
            collection["expected_collection_date"]
            >= SNAPSHOT_DATE
        )


# ==================================================
# TOOL 7 TEST
# LIQUIDITY FORECAST
# ==================================================

def test_liquidity_forecast():

    result = forecast_liquidity(
        as_of_date=SNAPSHOT_DATE,
        days_ahead=30
    )

    assert result["status"] == "success"

    assert result["current_cash"] == 69418.80

    assert result["expected_collections"] == 222500.00

    assert result["upcoming_payroll"] == 72000.00

    assert result["upcoming_bills"] == 67690.00

    assert result["total_obligations"] == 139690.00

    assert result["projected_ending_cash"] == 152228.80

    assert result["collections_required"] is True

    assert result["liquidity_risk"] == "Low"


# ==================================================
# TOOL 8A TEST
# BASELINE SCENARIO
# ==================================================

def test_baseline_scenario():

    result = simulate_cash_flow_scenario(
        as_of_date=SNAPSHOT_DATE,
        days_ahead=30
    )

    assert result["status"] == "success"

    assert result["scenario"][
        "collection_delay_days"
    ] == 0

    assert result["scenario"][
        "collection_realization_pct"
    ] == 100

    assert result["starting_cash"] == 69418.80

    assert result["payroll_at_risk"] is False


# ==================================================
# TOOL 8B TEST
# STRESS SCENARIO
# ==================================================

def test_stress_scenario():

    result = simulate_cash_flow_scenario(
        as_of_date=SNAPSHOT_DATE,
        days_ahead=30,
        collection_delay_days=7,
        collection_realization_pct=70,
        defer_bill_ids=[
            "BILL-013",
            "BILL-009"
        ],
        bill_deferral_days=14
    )

    assert result["status"] == "success"

    assert result["ending_cash"] == 63078.80

    assert result["minimum_cash"] == 28018.80

    assert (
        result["minimum_cash_date"]
        == "2026-08-17"
    )

    assert result["risk_level"] == "Moderate"

    assert result["payroll_at_risk"] is False

    assert result["deferred_bill_count"] == 2


# ==================================================
# TOOL 8C TEST
# ZERO COLLECTIONS
# ==================================================

def test_zero_collection_scenario():

    result = simulate_cash_flow_scenario(
        as_of_date=SNAPSHOT_DATE,
        days_ahead=30,
        collection_realization_pct=0
    )

    assert result["status"] == "success"

    # With no collections, the company should
    # experience significant liquidity pressure.
    assert result["ending_cash"] < 0

    assert result["minimum_cash"] < 0

    assert result["risk_level"] == "Critical"


# ==================================================
# TOOL 8D TEST
# INVALID REALIZATION %
# ==================================================

def test_invalid_realization():

    result = simulate_cash_flow_scenario(
        as_of_date=SNAPSHOT_DATE,
        collection_realization_pct=150
    )

    assert result["status"] == "error"


# ==================================================
# TOOL 8E TEST
# INVALID COLLECTION DELAY
# ==================================================

def test_invalid_collection_delay():

    result = simulate_cash_flow_scenario(
        as_of_date=SNAPSHOT_DATE,
        collection_delay_days=-7
    )

    assert result["status"] == "error"


# ==================================================
# TOOL 8F TEST
# INVALID BILL DEFERRAL
# ==================================================

def test_invalid_bill_deferral():

    result = simulate_cash_flow_scenario(
        as_of_date=SNAPSHOT_DATE,
        bill_deferral_days=-10
    )

    assert result["status"] == "error"


# ==================================================
# TOOL 8G TEST
# UNKNOWN BILL
# ==================================================

def test_unknown_bill():

    result = simulate_cash_flow_scenario(
        as_of_date=SNAPSHOT_DATE,
        defer_bill_ids=[
            "BILL-999"
        ],
        bill_deferral_days=14
    )

    assert result["status"] == "error"

    assert "BILL-999" in result[
        "invalid_bill_ids"
    ]


# ==================================================
# RUN TEST SUITE
# ==================================================

if __name__ == "__main__":

    tests = [

        (
            "Tool 1 - Cash Position",
            test_cash_position
        ),

        (
            "Tool 2 - Upcoming Payroll",
            test_upcoming_payroll
        ),

        (
            "Tool 3 - Upcoming Bills",
            test_upcoming_bills
        ),

        (
            "Tool 4 - Open Receivables",
            test_open_receivables
        ),

        (
            "Tool 5 - Payment Behavior",
            test_payment_behavior
        ),

        (
            "Tool 6 - Collection Forecast",
            test_collection_forecast
        ),

        (
            "Tool 7 - Liquidity Forecast",
            test_liquidity_forecast
        ),

        (
            "Tool 8A - Baseline Scenario",
            test_baseline_scenario
        ),

        (
            "Tool 8B - Stress Scenario",
            test_stress_scenario
        ),

        (
            "Tool 8C - Zero Collections",
            test_zero_collection_scenario
        ),

        (
            "Tool 8D - Invalid Realization",
            test_invalid_realization
        ),

        (
            "Tool 8E - Invalid Delay",
            test_invalid_collection_delay
        ),

        (
            "Tool 8F - Invalid Bill Deferral",
            test_invalid_bill_deferral
        ),

        (
            "Tool 8G - Unknown Bill",
            test_unknown_bill
        ),
    ]

    print(
        "\n======================================"
    )

    print(
        "RUNWAY AI — FINANCIAL TOOL TEST SUITE"
    )

    print(
        "======================================\n"
    )

    passed = 0

    for test_name, test_function in tests:

        if run_test(
            test_name,
            test_function
        ):
            passed += 1

    total = len(tests)

    failed = total - passed

    print(
        "\n======================================"
    )

    print(
        "TEST SUMMARY"
    )

    print(
        "======================================"
    )

    print(
        f"Passed: {passed}/{total}"
    )

    print(
        f"Failed: {failed}/{total}"
    )

    if failed == 0:

        print(
            "\nALL FINANCIAL TOOLS PASSED."
        )

    else:

        print(
            "\nONE OR MORE TESTS FAILED."
        )