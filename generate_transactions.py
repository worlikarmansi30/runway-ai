from pathlib import Path

import pandas as pd


# ==================================================
# 1. CONFIGURATION
# ==================================================

PROJECT_ROOT = Path(__file__).resolve().parent
DATA_DIR = PROJECT_ROOT / "data" / "raw"

OPENING_CASH_BALANCE = 85000.00


# ==================================================
# 2. LOAD EXISTING DATA
# ==================================================

def load_data():

    payment_history = pd.read_csv(
        DATA_DIR / "payment_history.csv"
    )

    payroll = pd.read_csv(
        DATA_DIR / "payroll.csv"
    )

    return payment_history, payroll


# ==================================================
# 3. GENERATE TRANSACTION LEDGER
# ==================================================

def generate_transactions(
    payment_history,
    payroll
):

    transactions = []
    transaction_counter = 1

    # --------------------------------------------------
    # OPENING CASH BALANCE
    # --------------------------------------------------

    transactions.append({
        "transaction_id": f"TXN-{transaction_counter:04d}",
        "date": "2026-01-01",
        "type": "Opening Balance",
        "category": "Opening Cash",
        "reference_id": "OPENING",
        "description": "Opening cash balance",
        "amount": OPENING_CASH_BALANCE,
    })

    transaction_counter += 1


    # --------------------------------------------------
    # CUSTOMER PAYMENTS = CASH INFLOWS
    # --------------------------------------------------

    for _, payment in payment_history.iterrows():

        transactions.append({
            "transaction_id":
                f"TXN-{transaction_counter:04d}",

            "date":
                payment["payment_date"],

            "type":
                "Cash Inflow",

            "category":
                "Customer Payment",

            "reference_id":
                payment["payment_id"],

            "description":
                f"Payment received for "
                f"{payment['invoice_id']}",

            "amount":
                float(payment["amount_paid"]),
        })

        transaction_counter += 1


    # --------------------------------------------------
    # PAID PAYROLL = CASH OUTFLOWS
    # --------------------------------------------------

    paid_payroll = payroll[
        payroll["status"] == "Paid"
    ]

    for _, payroll_record in paid_payroll.iterrows():

        transactions.append({
            "transaction_id":
                f"TXN-{transaction_counter:04d}",

            "date":
                payroll_record["pay_date"],

            "type":
                "Cash Outflow",

            "category":
                "Payroll",

            "reference_id":
                payroll_record["payroll_id"],

            "description":
                "Employee payroll",

            "amount":
                -float(
                    payroll_record[
                        "total_cash_requirement"
                    ]
                ),
        })

        transaction_counter += 1


    # --------------------------------------------------
    # HISTORICAL OPERATING EXPENSES
    # --------------------------------------------------

    operating_expenses = [

        # January
        (
            "2026-01-08",
            "Rent",
            "January office rent",
            -12000.00
        ),
        (
            "2026-01-15",
            "Software",
            "Software and SaaS expenses",
            -6200.00
        ),
        (
            "2026-01-24",
            "Contractors",
            "Freelance creative services",
            -18500.00
        ),

        # February
        (
            "2026-02-05",
            "Insurance",
            "Business insurance",
            -4200.00
        ),
        (
            "2026-02-10",
            "Rent",
            "February office rent",
            -12000.00
        ),
        (
            "2026-02-18",
            "Software",
            "Software and SaaS expenses",
            -6500.00
        ),
        (
            "2026-02-25",
            "Contractors",
            "Freelance creative services",
            -22000.00
        ),

        # March
        (
            "2026-03-05",
            "Rent",
            "March office rent",
            -12000.00
        ),
        (
            "2026-03-12",
            "Professional Services",
            "Accounting and tax services",
            -6500.00
        ),
        (
            "2026-03-19",
            "Software",
            "Software and SaaS expenses",
            -6800.00
        ),
        (
            "2026-03-26",
            "Contractors",
            "Freelance creative services",
            -24500.00
        ),

        # April
        (
            "2026-04-05",
            "Rent",
            "April office rent",
            -12000.00
        ),
        (
            "2026-04-12",
            "Software",
            "Software and SaaS expenses",
            -6600.00
        ),
        (
            "2026-04-18",
            "Equipment",
            "Computer equipment purchase",
            -9800.00
        ),
        (
            "2026-04-26",
            "Contractors",
            "Freelance creative services",
            -23500.00
        ),

        # May
        (
            "2026-05-05",
            "Rent",
            "May office rent",
            -12000.00
        ),
        (
            "2026-05-12",
            "Software",
            "Software and SaaS expenses",
            -6900.00
        ),
        (
            "2026-05-20",
            "Travel",
            "Client travel and events",
            -7200.00
        ),
        (
            "2026-05-27",
            "Contractors",
            "Freelance creative services",
            -26000.00
        ),

        # June
        (
            "2026-06-05",
            "Rent",
            "June office rent",
            -12000.00
        ),
        (
            "2026-06-12",
            "Software",
            "Software and SaaS expenses",
            -7100.00
        ),
        (
            "2026-06-15",
            "Marketing",
            "Business development campaign",
            -12500.00
        ),
        (
            "2026-06-26",
            "Contractors",
            "Freelance creative services",
            -27000.00
        ),

        # July
        (
            "2026-07-05",
            "Rent",
            "July office rent",
            -12000.00
        ),
        (
            "2026-07-10",
            "Contractors",
            "Freelance creative services",
            -28500.00
        ),
        (
            "2026-07-16",
            "Software",
            "Software and SaaS expenses",
            -7300.00
        ),
        (
            "2026-07-24",
            "Marketing",
            "Client acquisition campaign",
            -15000.00
        ),

        # August through Aug 14 snapshot
        (
            "2026-08-05",
            "Rent",
            "August office rent",
            -12000.00
        ),
        (
            "2026-08-08",
            "Operations",
            "Office and operating expenses",
            -8600.00
        ),
        (
            "2026-08-11",
            "Contractors",
            "Freelance creative services",
            -18500.00
        ),
        
                # Strategic / non-operating cash outflows
        (
            "2026-04-30",
            "Taxes",
            "Quarterly estimated tax payment",
            -42000.00
        ),
        (
            "2026-06-30",
            "Capital Expenditure",
            "Studio equipment and workspace buildout",
            -38000.00
        ),
        (
            "2026-07-31",
            "Debt Repayment",
            "Business loan principal repayment",
            -45000.00
        ),
    ]


    # --------------------------------------------------
    # ADD OPERATING EXPENSES TO LEDGER
    # --------------------------------------------------

    for (
        date,
        category,
        description,
        amount
    ) in operating_expenses:

        transactions.append({
            "transaction_id":
                f"TXN-{transaction_counter:04d}",

            "date":
                date,

            "type":
                "Cash Outflow",

            "category":
                category,

            "reference_id":
                f"EXP-{transaction_counter:04d}",

            "description":
                description,

            "amount":
                amount,
        })

        transaction_counter += 1


    # --------------------------------------------------
    # CREATE DATAFRAME
    # --------------------------------------------------

    transactions_df = pd.DataFrame(
        transactions
    )


    # --------------------------------------------------
    # CONVERT DATE
    # --------------------------------------------------

    transactions_df["date"] = pd.to_datetime(
        transactions_df["date"]
    )


    # --------------------------------------------------
    # SORT CHRONOLOGICALLY
    # --------------------------------------------------

    transactions_df = transactions_df.sort_values(
        by="date"
    ).reset_index(
        drop=True
    )


    # --------------------------------------------------
    # CALCULATE RUNNING CASH BALANCE
    # --------------------------------------------------

    transactions_df["running_balance"] = (
        transactions_df["amount"].cumsum()
    )


    return transactions_df


# ==================================================
# 4. SAVE TRANSACTION LEDGER
# ==================================================

def save_transactions():

    payment_history, payroll = load_data()

    transactions_df = generate_transactions(
        payment_history,
        payroll
    )

    output_path = (
        DATA_DIR / "transactions.csv"
    )

    transactions_df.to_csv(
        output_path,
        index=False
    )

    current_cash_balance = (
        transactions_df[
            "running_balance"
        ].iloc[-1]
    )

    total_inflows = (
        transactions_df.loc[
            transactions_df["amount"] > 0,
            "amount"
        ].sum()
    )

    total_outflows = abs(
        transactions_df.loc[
            transactions_df["amount"] < 0,
            "amount"
        ].sum()
    )

    print(
        f"Created {output_path}"
    )

    print(
        f"Transactions generated: "
        f"{len(transactions_df)}"
    )

    print(
        f"Total cash inflows: "
        f"${total_inflows:,.2f}"
    )

    print(
        f"Total cash outflows: "
        f"${total_outflows:,.2f}"
    )

    print(
        f"Current cash balance: "
        f"${current_cash_balance:,.2f}"
    )

    return transactions_df


# ==================================================
# 5. RUN
# ==================================================

if __name__ == "__main__":

    print(
        "\nGenerating BrightPath Creative "
        "transaction ledger...\n"
    )

    transactions_df = (
        save_transactions()
    )

    print(
        "\nTransaction ledger complete."
    )

