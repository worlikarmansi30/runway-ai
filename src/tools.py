from pathlib import Path

import pandas as pd


# ==================================================
# CONFIGURATION
# ==================================================

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_ROOT / "data" / "raw"


# ==================================================
# TOOL 1: GET CASH POSITION
# ==================================================

def get_cash_position():
    """
    Calculate the company's current cash position
    from the transaction ledger.
    """

    transactions_path = DATA_DIR / "transactions.csv"

    transactions_df = pd.read_csv(transactions_path)

    if transactions_df.empty:
        return {
            "status": "error",
            "message": "Transaction ledger is empty."
        }

    transactions_df["date"] = pd.to_datetime(
        transactions_df["date"]
    )

    latest_transaction_date = transactions_df["date"].max()

    # Sort to ensure the last running balance is truly
    # the latest chronological balance.
    transactions_df = transactions_df.sort_values(
        "date"
    ).reset_index(drop=True)

    current_cash_balance = float(
        transactions_df["running_balance"].iloc[-1]
    )

    total_inflows = float(
        transactions_df.loc[
            transactions_df["amount"] > 0,
            "amount"
        ].sum()
    )

    total_outflows = abs(
        float(
            transactions_df.loc[
                transactions_df["amount"] < 0,
                "amount"
            ].sum()
        )
    )

    return {
        "status": "success",
        "as_of_date":
            latest_transaction_date.strftime("%Y-%m-%d"),
        "current_cash_balance":
            round(current_cash_balance, 2),
        "total_inflows":
            round(total_inflows, 2),
        "total_outflows":
            round(total_outflows, 2),
        "transaction_count":
            len(transactions_df),
    }


# ==================================================
# TOOL 2: GET UPCOMING PAYROLL
# ==================================================

def get_upcoming_payroll(
    as_of_date="2026-08-11",
    days_ahead=30
):
    """
    Return scheduled payroll obligations within
    the requested forecast window.
    """

    payroll_path = DATA_DIR / "payroll.csv"

    payroll_df = pd.read_csv(payroll_path)

    if payroll_df.empty:
        return {
            "status": "error",
            "message": "Payroll dataset is empty."
        }

    payroll_df["pay_date"] = pd.to_datetime(
        payroll_df["pay_date"]
    )

    start_date = pd.to_datetime(as_of_date)

    end_date = (
        start_date
        + pd.Timedelta(days=days_ahead)
    )

    upcoming_payroll = payroll_df[
        (payroll_df["status"] == "Scheduled")
        & (payroll_df["pay_date"] >= start_date)
        & (payroll_df["pay_date"] <= end_date)
    ].copy()

    upcoming_payroll = upcoming_payroll.sort_values(
        "pay_date"
    )

    total_payroll = float(
        upcoming_payroll[
            "total_cash_requirement"
        ].sum()
    )

    payroll_records = []

    for _, row in upcoming_payroll.iterrows():

        payroll_records.append({
            "payroll_id":
                row["payroll_id"],

            "pay_date":
                row["pay_date"].strftime("%Y-%m-%d"),

            "gross_payroll":
                round(
                    float(row["gross_payroll"]),
                    2
                ),

            "payroll_taxes":
                round(
                    float(row["payroll_taxes"]),
                    2
                ),

            "benefits":
                round(
                    float(row["benefits"]),
                    2
                ),

            "total_cash_requirement":
                round(
                    float(
                        row[
                            "total_cash_requirement"
                        ]
                    ),
                    2
                ),
        })

    return {
        "status": "success",
        "as_of_date":
            as_of_date,
        "forecast_end_date":
            end_date.strftime("%Y-%m-%d"),
        "days_ahead":
            days_ahead,
        "payroll_count":
            len(upcoming_payroll),
        "total_upcoming_payroll":
            round(total_payroll, 2),
        "payroll_obligations":
            payroll_records,
    }


# ==================================================
# TOOL 3: GET UPCOMING BILLS
# ==================================================

def get_upcoming_bills(
    as_of_date="2026-08-11",
    days_ahead=30
):
    """
    Return open vendor bills due within the
    requested forecast window.
    """

    bills_path = DATA_DIR / "bills.csv"

    bills_df = pd.read_csv(bills_path)

    if bills_df.empty:
        return {
            "status": "error",
            "message": "Bills dataset is empty."
        }

    bills_df["due_date"] = pd.to_datetime(
        bills_df["due_date"]
    )

    start_date = pd.to_datetime(as_of_date)

    end_date = (
        start_date
        + pd.Timedelta(days=days_ahead)
    )

    upcoming_bills = bills_df[
        (bills_df["status"] == "Open")
        & (bills_df["due_date"] >= start_date)
        & (bills_df["due_date"] <= end_date)
    ].copy()

    upcoming_bills = upcoming_bills.sort_values(
        "due_date"
    )

    total_bills = float(
        upcoming_bills["amount"].sum()
    )

    critical_bills = upcoming_bills[
        upcoming_bills[
            "business_criticality"
        ].isin(
            ["Critical", "High"]
        )
    ]

    critical_total = float(
        critical_bills["amount"].sum()
    )

    bill_records = []

    for _, row in upcoming_bills.iterrows():

        bill_records.append({
            "bill_id":
                row["bill_id"],

            "vendor_id":
                row["vendor_id"],

            "due_date":
                row["due_date"].strftime("%Y-%m-%d"),

            "amount":
                round(
                    float(row["amount"]),
                    2
                ),

            "description":
                row["description"],

            "business_criticality":
                row["business_criticality"],
        })

    return {
        "status": "success",
        "as_of_date":
            as_of_date,
        "forecast_end_date":
            end_date.strftime("%Y-%m-%d"),
        "days_ahead":
            days_ahead,
        "bill_count":
            len(upcoming_bills),
        "total_upcoming_bills":
            round(total_bills, 2),
        "critical_and_high_bills":
            round(critical_total, 2),
        "bills":
            bill_records,
    }


# ==================================================
# TOOL 4: GET OPEN RECEIVABLES
# ==================================================

def get_open_receivables(
    as_of_date="2026-08-11"
):
    """
    Return all currently open customer invoices.

    Separates overdue invoices from invoices that
    are not yet due as of the requested date.
    """

    invoices_path = DATA_DIR / "invoices.csv"
    customers_path = DATA_DIR / "customers.csv"

    invoices_df = pd.read_csv(invoices_path)
    customers_df = pd.read_csv(customers_path)

    if invoices_df.empty:
        return {
            "status": "error",
            "message": "Invoice dataset is empty."
        }

    invoices_df["due_date"] = pd.to_datetime(
        invoices_df["due_date"]
    )

    snapshot_date = pd.to_datetime(as_of_date)

    open_invoices = invoices_df[
        invoices_df["status"] == "Open"
    ].copy()

    open_invoices = open_invoices.merge(
        customers_df[
            [
                "customer_id",
                "customer_name"
            ]
        ],
        on="customer_id",
        how="left"
    )

    open_invoices["outstanding_amount"] = (
        open_invoices["amount"]
        - open_invoices["amount_paid"]
    )

    open_invoices["is_overdue"] = (
        open_invoices["due_date"]
        < snapshot_date
    )

    open_invoices["days_overdue"] = (
        snapshot_date
        - open_invoices["due_date"]
    ).dt.days.clip(lower=0)

    total_receivables = float(
        open_invoices[
            "outstanding_amount"
        ].sum()
    )

    overdue_receivables = float(
        open_invoices.loc[
            open_invoices["is_overdue"],
            "outstanding_amount"
        ].sum()
    )

    not_yet_due_receivables = float(
        open_invoices.loc[
            ~open_invoices["is_overdue"],
            "outstanding_amount"
        ].sum()
    )

    open_invoices = open_invoices.sort_values(
        [
            "is_overdue",
            "due_date"
        ],
        ascending=[
            False,
            True
        ]
    )

    receivable_records = []

    for _, row in open_invoices.iterrows():

        receivable_records.append({
            "invoice_id":
                row["invoice_id"],

            "customer_id":
                row["customer_id"],

            "customer_name":
                row["customer_name"],

            "due_date":
                row["due_date"].strftime("%Y-%m-%d"),

            "outstanding_amount":
                round(
                    float(
                        row[
                            "outstanding_amount"
                        ]
                    ),
                    2
                ),

            "is_overdue":
                bool(row["is_overdue"]),

            "days_overdue":
                int(row["days_overdue"]),
        })

    return {
        "status": "success",
        "as_of_date":
            as_of_date,
        "open_invoice_count":
            len(open_invoices),
        "total_open_receivables":
            round(total_receivables, 2),
        "overdue_receivables":
            round(overdue_receivables, 2),
        "not_yet_due_receivables":
            round(
                not_yet_due_receivables,
                2
            ),
        "receivables":
            receivable_records,
    }


# ==================================================
# TOOL 5: ANALYZE CUSTOMER PAYMENT BEHAVIOR
# ==================================================

def analyze_customer_payment_behavior(
    customer_id=None
):
    """
    Analyze historical customer payment behavior
    using actual payment history.

    If customer_id is provided, return behavior for
    that customer only. Otherwise return behavior
    for all customers.
    """

    payments_path = (
        DATA_DIR / "payment_history.csv"
    )

    customers_path = (
        DATA_DIR / "customers.csv"
    )

    payments_df = pd.read_csv(
        payments_path
    )

    customers_df = pd.read_csv(
        customers_path
    )

    if payments_df.empty:
        return {
            "status": "error",
            "message": "Payment history is empty."
        }

    payments_df["due_date"] = pd.to_datetime(
        payments_df["due_date"]
    )

    payments_df["payment_date"] = pd.to_datetime(
        payments_df["payment_date"]
    )

    payments_df["days_late"] = (
        payments_df["payment_date"]
        - payments_df["due_date"]
    ).dt.days

    payments_df["days_late"] = (
        payments_df["days_late"].clip(
            lower=0
        )
    )

    behavior_df = (
        payments_df
        .groupby("customer_id")
        .agg(
            historical_invoice_count=(
                "invoice_id",
                "count"
            ),
            average_days_late=(
                "days_late",
                "mean"
            ),
            median_days_late=(
                "days_late",
                "median"
            ),
            maximum_days_late=(
                "days_late",
                "max"
            ),
            minimum_days_late=(
                "days_late",
                "min"
            )
        )
        .reset_index()
    )

    behavior_df = behavior_df.merge(
        customers_df[
            [
                "customer_id",
                "customer_name"
            ]
        ],
        on="customer_id",
        how="left"
    )

    def classify_behavior(
        average_days_late
    ):

        if average_days_late <= 5:
            return "Reliable"

        elif average_days_late <= 12:
            return "Moderate Delay"

        else:
            return "Frequent Late Payer"

    behavior_df["payment_behavior"] = (
        behavior_df[
            "average_days_late"
        ].apply(classify_behavior)
    )

    if customer_id is not None:

        behavior_df = behavior_df[
            behavior_df["customer_id"]
            == customer_id
        ]

        if behavior_df.empty:
            return {
                "status": "error",
                "message":
                    f"No payment history found "
                    f"for {customer_id}."
            }

    behavior_records = []

    for _, row in behavior_df.iterrows():

        behavior_records.append({
            "customer_id":
                row["customer_id"],

            "customer_name":
                row["customer_name"],

            "historical_invoice_count":
                int(
                    row[
                        "historical_invoice_count"
                    ]
                ),

            "average_days_late":
                round(
                    float(
                        row[
                            "average_days_late"
                        ]
                    ),
                    1
                ),

            "median_days_late":
                round(
                    float(
                        row[
                            "median_days_late"
                        ]
                    ),
                    1
                ),

            "minimum_days_late":
                int(
                    row[
                        "minimum_days_late"
                    ]
                ),

            "maximum_days_late":
                int(
                    row[
                        "maximum_days_late"
                    ]
                ),

            "payment_behavior":
                row["payment_behavior"],
        })

    return {
        "status": "success",
        "customer_count":
            len(behavior_records),
        "payment_behavior":
            behavior_records,
    }


# ==================================================
# TOOL 6: FORECAST CASH COLLECTIONS
# ==================================================

def forecast_cash_collections(
    as_of_date="2026-08-11",
    days_ahead=30
):
    """
    Forecast expected cash collections from open
    invoices using each customer's historical
    average payment delay.
    """

    invoices_path = DATA_DIR / "invoices.csv"
    payments_path = DATA_DIR / "payment_history.csv"
    customers_path = DATA_DIR / "customers.csv"

    invoices_df = pd.read_csv(invoices_path)
    payments_df = pd.read_csv(payments_path)
    customers_df = pd.read_csv(customers_path)

    if invoices_df.empty:
        return {
            "status": "error",
            "message": "Invoice dataset is empty."
        }

    if payments_df.empty:
        return {
            "status": "error",
            "message": "Payment history is empty."
        }

    invoices_df["due_date"] = pd.to_datetime(
        invoices_df["due_date"]
    )

    payments_df["due_date"] = pd.to_datetime(
        payments_df["due_date"]
    )

    payments_df["payment_date"] = pd.to_datetime(
        payments_df["payment_date"]
    )

    snapshot_date = pd.to_datetime(as_of_date)

    forecast_end_date = (
        snapshot_date
        + pd.Timedelta(days=days_ahead)
    )

    payments_df["days_late"] = (
        payments_df["payment_date"]
        - payments_df["due_date"]
    ).dt.days.clip(lower=0)

    payment_behavior = (
        payments_df
        .groupby("customer_id")["days_late"]
        .mean()
        .reset_index()
    )

    payment_behavior = payment_behavior.rename(
        columns={
            "days_late":
                "average_days_late"
        }
    )

    open_invoices = invoices_df[
        invoices_df["status"] == "Open"
    ].copy()

    open_invoices["outstanding_amount"] = (
        open_invoices["amount"]
        - open_invoices["amount_paid"]
    )

    open_invoices = open_invoices.merge(
        payment_behavior,
        on="customer_id",
        how="left"
    )

    open_invoices = open_invoices.merge(
        customers_df[
            [
                "customer_id",
                "customer_name"
            ]
        ],
        on="customer_id",
        how="left"
    )

    open_invoices["average_days_late"] = (
        open_invoices[
            "average_days_late"
        ].fillna(0)
    )

    open_invoices["expected_collection_date"] = (
        open_invoices["due_date"]
        + pd.to_timedelta(
            open_invoices[
                "average_days_late"
            ].round(),
            unit="D"
        )
    )

    # If the invoice is still open, an expected
    # collection date cannot be earlier than the
    # financial snapshot date.
    open_invoices[
        "expected_collection_date"
    ] = open_invoices[
        "expected_collection_date"
    ].clip(
        lower=snapshot_date
    )

    open_invoices["within_forecast_window"] = (
        (
            open_invoices[
                "expected_collection_date"
            ] >= snapshot_date
        )
        &
        (
            open_invoices[
                "expected_collection_date"
            ] <= forecast_end_date
        )
    )

    expected_in_window = open_invoices[
        open_invoices[
            "within_forecast_window"
        ]
    ].copy()

    total_expected_collections = float(
        expected_in_window[
            "outstanding_amount"
        ].sum()
    )

    expected_in_window = (
        expected_in_window.sort_values(
            "expected_collection_date"
        )
    )

    forecast_records = []

    for _, row in expected_in_window.iterrows():

        forecast_records.append({
            "invoice_id":
                row["invoice_id"],

            "customer_id":
                row["customer_id"],

            "customer_name":
                row["customer_name"],

            "outstanding_amount":
                round(
                    float(
                        row[
                            "outstanding_amount"
                        ]
                    ),
                    2
                ),

            "due_date":
                row["due_date"].strftime("%Y-%m-%d"),

            "average_days_late":
                round(
                    float(
                        row[
                            "average_days_late"
                        ]
                    ),
                    1
                ),

            "expected_collection_date":
                row[
                    "expected_collection_date"
                ].strftime("%Y-%m-%d"),
        })

    return {
        "status": "success",
        "as_of_date":
            as_of_date,
        "forecast_end_date":
            forecast_end_date.strftime("%Y-%m-%d"),
        "days_ahead":
            days_ahead,
        "expected_collection_count":
            len(expected_in_window),
        "total_expected_collections":
            round(
                total_expected_collections,
                2
            ),
        "expected_collections":
            forecast_records,
    }


# ==================================================
# TOOL 7: FORECAST LIQUIDITY
# ==================================================

def forecast_liquidity(
    as_of_date="2026-08-11",
    days_ahead=30
):
    """
    Forecast the company's liquidity position using:

    - current cash
    - expected customer collections
    - upcoming payroll
    - upcoming vendor bills
    """

    cash_result = get_cash_position()

    payroll_result = get_upcoming_payroll(
        as_of_date=as_of_date,
        days_ahead=days_ahead
    )

    bills_result = get_upcoming_bills(
        as_of_date=as_of_date,
        days_ahead=days_ahead
    )

    collections_result = forecast_cash_collections(
        as_of_date=as_of_date,
        days_ahead=days_ahead
    )

    results = [
        cash_result,
        payroll_result,
        bills_result,
        collections_result
    ]

    for result in results:

        if result["status"] != "success":

            return {
                "status": "error",
                "message":
                    "One or more financial tools failed."
            }

    current_cash = float(
        cash_result[
            "current_cash_balance"
        ]
    )

    expected_collections = float(
        collections_result[
            "total_expected_collections"
        ]
    )

    upcoming_payroll = float(
        payroll_result[
            "total_upcoming_payroll"
        ]
    )

    upcoming_bills = float(
        bills_result[
            "total_upcoming_bills"
        ]
    )

    critical_bills = float(
        bills_result[
            "critical_and_high_bills"
        ]
    )

    projected_cash = (
        current_cash
        + expected_collections
        - upcoming_payroll
        - upcoming_bills
    )

    total_obligations = (
        upcoming_payroll
        + upcoming_bills
    )

    cash_gap_before_collections = (
        current_cash
        - total_obligations
    )

    if projected_cash < 0:
        liquidity_risk = "Critical"

    elif projected_cash < 25000:
        liquidity_risk = "High"

    elif projected_cash < 50000:
        liquidity_risk = "Moderate"

    else:
        liquidity_risk = "Low"

    collections_required = (
        current_cash
        < total_obligations
    )

    snapshot_date = pd.to_datetime(
        as_of_date
    )

    forecast_end_date = (
        snapshot_date
        + pd.Timedelta(days=days_ahead)
    )

    return {
        "status": "success",
        "as_of_date":
            as_of_date,
        "forecast_end_date":
            forecast_end_date.strftime("%Y-%m-%d"),
        "days_ahead":
            days_ahead,
        "current_cash":
            round(current_cash, 2),
        "expected_collections":
            round(expected_collections, 2),
        "upcoming_payroll":
            round(upcoming_payroll, 2),
        "upcoming_bills":
            round(upcoming_bills, 2),
        "critical_and_high_bills":
            round(critical_bills, 2),
        "total_obligations":
            round(total_obligations, 2),
        "cash_gap_before_collections":
            round(
                cash_gap_before_collections,
                2
            ),
        "projected_ending_cash":
            round(projected_cash, 2),
        "collections_required":
            bool(collections_required),
        "liquidity_risk":
            liquidity_risk,
    }


# ==================================================
# TOOL 8: SIMULATE CASH FLOW SCENARIO
# ==================================================

def simulate_cash_flow_scenario(
    as_of_date="2026-08-11",
    days_ahead=30,
    collection_delay_days=0,
    collection_realization_pct=100,
    defer_bill_ids=None,
    bill_deferral_days=0
):
    """
    Simulate daily cash flow under hypothetical
    assumptions.

    Supported scenario levers:

    1. Delay forecast customer collections.
    2. Reduce collection realization percentage.
    3. Defer selected vendor bills.

    The underlying source data is not modified.
    """

    # ----------------------------------------------
    # Validate scenario assumptions
    # ----------------------------------------------

    if defer_bill_ids is None:
        defer_bill_ids = []

    if collection_delay_days < 0:
        return {
            "status": "error",
            "message":
                "collection_delay_days cannot be negative."
        }

    if not 0 <= collection_realization_pct <= 100:
        return {
            "status": "error",
            "message":
                "collection_realization_pct must be "
                "between 0 and 100."
        }

    if bill_deferral_days < 0:
        return {
            "status": "error",
            "message":
                "bill_deferral_days cannot be negative."
        }

    # ----------------------------------------------
    # Get baseline information
    # ----------------------------------------------

    cash_result = get_cash_position()

    payroll_result = get_upcoming_payroll(
        as_of_date=as_of_date,
        days_ahead=days_ahead
    )

    bills_result = get_upcoming_bills(
        as_of_date=as_of_date,
        days_ahead=days_ahead
    )

    collections_result = forecast_cash_collections(
        as_of_date=as_of_date,
        days_ahead=days_ahead
    )

    results = [
        cash_result,
        payroll_result,
        bills_result,
        collections_result
    ]

    for result in results:

        if result["status"] != "success":

            return {
                "status": "error",
                "message":
                    "One or more financial tools failed."
            }

    # ----------------------------------------------
    # Establish scenario dates
    # ----------------------------------------------

    snapshot_date = pd.to_datetime(
        as_of_date
    )

    forecast_end_date = (
        snapshot_date
        + pd.Timedelta(days=days_ahead)
    )

    current_cash = float(
        cash_result["current_cash_balance"]
    )

    cash_events = []

    # ==============================================
    # CUSTOMER COLLECTIONS
    # ==============================================

    for collection in collections_result[
        "expected_collections"
    ]:

        baseline_date = pd.to_datetime(
            collection[
                "expected_collection_date"
            ]
        )

        scenario_date = (
            baseline_date
            + pd.Timedelta(
                days=collection_delay_days
            )
        )

        scenario_amount = (
            float(
                collection[
                    "outstanding_amount"
                ]
            )
            * (
                collection_realization_pct
                / 100
            )
        )

        # Only include collections that arrive
        # within the scenario horizon.
        if (
            scenario_date >= snapshot_date
            and scenario_date <= forecast_end_date
        ):

            cash_events.append({
                "date":
                    scenario_date,

                "type":
                    "Collection",

                "reference_id":
                    collection["invoice_id"],

                "description":
                    f"Collection from "
                    f"{collection['customer_name']}",

                "amount":
                    scenario_amount,

                "business_criticality":
                    None,

                "deferred":
                    False,
            })

    # ==============================================
    # PAYROLL
    # ==============================================

    for payroll in payroll_result[
        "payroll_obligations"
    ]:

        payroll_date = pd.to_datetime(
            payroll["pay_date"]
        )

        cash_events.append({
            "date":
                payroll_date,

            "type":
                "Payroll",

            "reference_id":
                payroll["payroll_id"],

            "description":
                "Employee payroll",

            "amount":
                -float(
                    payroll[
                        "total_cash_requirement"
                    ]
                ),

            "business_criticality":
                "Critical",

            "deferred":
                False,
        })

    # ==============================================
    # VENDOR BILLS
    # ==============================================

    valid_bill_ids = {
        bill["bill_id"]
        for bill in bills_result["bills"]
    }

    invalid_defer_ids = [
        bill_id
        for bill_id in defer_bill_ids
        if bill_id not in valid_bill_ids
    ]

    if invalid_defer_ids:
        return {
            "status": "error",
            "message":
                "One or more deferred bill IDs are "
                "not valid within the forecast window.",
            "invalid_bill_ids":
                invalid_defer_ids,
        }

    for bill in bills_result["bills"]:

        bill_date = pd.to_datetime(
            bill["due_date"]
        )

        is_deferred = (
            bill["bill_id"]
            in defer_bill_ids
        )

        if is_deferred:

            bill_date = (
                bill_date
                + pd.Timedelta(
                    days=bill_deferral_days
                )
            )

        # A deferred bill may move outside the
        # scenario horizon. In that case it does
        # not affect ending cash inside this window.
        if bill_date <= forecast_end_date:

            cash_events.append({
                "date":
                    bill_date,

                "type":
                    "Bill",

                "reference_id":
                    bill["bill_id"],

                "description":
                    bill["description"],

                "amount":
                    -float(
                        bill["amount"]
                    ),

                "business_criticality":
                    bill[
                        "business_criticality"
                    ],

                "deferred":
                    is_deferred,
            })

    # ----------------------------------------------
    # Sort events chronologically
    # ----------------------------------------------

    cash_events = sorted(
        cash_events,
        key=lambda event: event["date"]
    )

    # ----------------------------------------------
    # Calculate running cash
    # ----------------------------------------------

    running_cash = current_cash

    minimum_cash = current_cash
    minimum_cash_date = snapshot_date

    scenario_events = []

    payroll_at_risk = False

    for event in cash_events:

        cash_before_event = running_cash

        running_cash += event["amount"]

        if running_cash < minimum_cash:

            minimum_cash = running_cash
            minimum_cash_date = event["date"]

        if (
            event["type"] == "Payroll"
            and running_cash < 0
        ):

            payroll_at_risk = True

        scenario_events.append({
            "date":
                event["date"].strftime("%Y-%m-%d"),

            "type":
                event["type"],

            "reference_id":
                event["reference_id"],

            "description":
                event["description"],

            "amount":
                round(
                    float(event["amount"]),
                    2
                ),

            "cash_before_event":
                round(
                    float(cash_before_event),
                    2
                ),

            "cash_after_event":
                round(
                    float(running_cash),
                    2
                ),

            "business_criticality":
                event[
                    "business_criticality"
                ],

            "deferred":
                event["deferred"],
        })

    # ----------------------------------------------
    # Risk classification based on minimum cash
    # ----------------------------------------------

    if minimum_cash < 0:
        risk_level = "Critical"

    elif minimum_cash < 25000:
        risk_level = "High"

    elif minimum_cash < 50000:
        risk_level = "Moderate"

    else:
        risk_level = "Low"

    # ----------------------------------------------
    # Scenario summary
    # ----------------------------------------------

    deferred_bills_in_window = [
        event
        for event in scenario_events
        if (
            event["type"] == "Bill"
            and event["deferred"]
        )
    ]

    return {
        "status":
            "success",

        "scenario": {
            "collection_delay_days":
                collection_delay_days,

            "collection_realization_pct":
                collection_realization_pct,

            "defer_bill_ids":
                defer_bill_ids,

            "bill_deferral_days":
                bill_deferral_days,
        },

        "as_of_date":
            as_of_date,

        "forecast_end_date":
            forecast_end_date.strftime("%Y-%m-%d"),

        "starting_cash":
            round(current_cash, 2),

        "ending_cash":
            round(running_cash, 2),

        "minimum_cash":
            round(minimum_cash, 2),

        "minimum_cash_date":
            minimum_cash_date.strftime("%Y-%m-%d"),

        "payroll_at_risk":
            payroll_at_risk,

        "risk_level":
            risk_level,

        "event_count":
            len(scenario_events),

        "deferred_bill_count":
            len(deferred_bills_in_window),

        "events":
            scenario_events,
    }


# ==================================================
# LOCAL TESTS
# ==================================================

if __name__ == "__main__":

    print("\n==============================")
    print("TEST 1: CASH POSITION")
    print("==============================\n")

    cash_result = get_cash_position()
    print(cash_result)


    print("\n==============================")
    print("TEST 2: UPCOMING PAYROLL")
    print("==============================\n")

    payroll_result = get_upcoming_payroll(
        as_of_date="2026-08-11",
        days_ahead=30
    )

    print(payroll_result)


    print("\n==============================")
    print("TEST 3: UPCOMING BILLS")
    print("==============================\n")

    bills_result = get_upcoming_bills(
        as_of_date="2026-08-11",
        days_ahead=30
    )

    print(bills_result)


    print("\n==============================")
    print("TEST 4: OPEN RECEIVABLES")
    print("==============================\n")

    receivables_result = get_open_receivables(
        as_of_date="2026-08-11"
    )

    print(receivables_result)


    print("\n==============================")
    print("TEST 5: CUSTOMER PAYMENT BEHAVIOR")
    print("==============================\n")

    behavior_result = (
        analyze_customer_payment_behavior(
            customer_id="CUST-003"
        )
    )

    print(behavior_result)


    print("\n==============================")
    print("TEST 6: CASH COLLECTION FORECAST")
    print("==============================\n")

    collection_result = (
        forecast_cash_collections(
            as_of_date="2026-08-11",
            days_ahead=30
        )
    )

    print(collection_result)


    print("\n==============================")
    print("TEST 7: LIQUIDITY FORECAST")
    print("==============================\n")

    liquidity_result = forecast_liquidity(
        as_of_date="2026-08-11",
        days_ahead=30
    )

    print(liquidity_result)


    print("\n==============================")
    print("TEST 8: SCENARIO SIMULATION")
    print("==============================\n")

    scenario_result = (
        simulate_cash_flow_scenario(
            as_of_date="2026-08-11",
            days_ahead=30,
            collection_delay_days=7,
            collection_realization_pct=70,
            defer_bill_ids=[
                "BILL-013",
                "BILL-009"
            ],
            bill_deferral_days=14
        )
    )

    print(scenario_result)