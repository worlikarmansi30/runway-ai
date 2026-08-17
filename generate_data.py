import random
from datetime import datetime, timedelta
from pathlib import Path

import pandas as pd


# ==================================================
# 1. CONFIGURATION
# ==================================================

RANDOM_SEED = 42
random.seed(RANDOM_SEED)

PROJECT_ROOT = Path(__file__).resolve().parent

DATA_DIR = PROJECT_ROOT / "data" / "raw"
DATA_DIR.mkdir(parents=True, exist_ok=True)


# ==================================================
# 2. COMPANY PROFILE
# ==================================================

COMPANY = {
    "company_name": "BrightPath Creative LLC",
    "industry": "Digital Marketing & Creative Services",
    "location": "Chicago, IL",
    "employees": 18,
    "opening_cash_balance": 85000.00,
    "opening_balance_date": "2026-01-01",
}


# ==================================================
# 3. CUSTOMERS
# ==================================================

customer_names = [
    "Northstar Retail",
    "Horizon Health",
    "Apex Foods",
    "Summit Fitness",
    "BlueWave Technologies",
    "Greenfield Dental",
    "UrbanNest Realty",
    "Lakefront Legal",
    "Elevate Education",
    "Vertex Manufacturing",
    "Beacon Consulting",
    "Oak & Stone Interiors",
    "Momentum Logistics",
    "Clearview Optics",
    "Silverline Hospitality",
    "Nexus Software",
    "Harbor Financial",
    "Evergreen Wellness",
    "Metro Auto Group",
    "Crescent Foods",
    "Brightline Media",
    "Atlas Engineering",
    "Sterling Medical",
    "Redwood Commerce",
    "Parkside Properties",
]

industries = [
    "Retail",
    "Healthcare",
    "Food & Beverage",
    "Fitness",
    "Technology",
    "Healthcare",
    "Real Estate",
    "Legal",
    "Education",
    "Manufacturing",
    "Consulting",
    "Interior Design",
    "Logistics",
    "Healthcare",
    "Hospitality",
    "Technology",
    "Financial Services",
    "Wellness",
    "Automotive",
    "Food & Beverage",
    "Media",
    "Engineering",
    "Healthcare",
    "E-commerce",
    "Real Estate",
]


def generate_customers():

    customers = []

    for i, (name, industry) in enumerate(
        zip(customer_names, industries),
        start=1
    ):

        customers.append({
            "customer_id": f"CUST-{i:03d}",
            "customer_name": name,
            "industry": industry,
            "payment_terms_days": random.choice(
                [30, 30, 30, 45]
            ),
            "relationship_start_date":
                f"{random.randint(2022, 2025)}-"
                f"{random.randint(1, 12):02d}-01",
            "status": "Active",
        })

    return pd.DataFrame(customers)


def save_customers():

    customers_df = generate_customers()

    output_path = DATA_DIR / "customers.csv"

    customers_df.to_csv(
        output_path,
        index=False
    )

    print(f"Created {output_path}")
    print(f"Customers generated: {len(customers_df)}")

    return customers_df


# ==================================================
# 4. VENDORS
# ==================================================

vendor_data = [
    ("VEND-001", "PixelWorks Studio", "Creative Contractor", 30),
    ("VEND-002", "CloudCore Hosting", "Cloud Infrastructure", 30),
    ("VEND-003", "Metro Office Solutions", "Office Supplies", 30),
    ("VEND-004", "TalentBridge Partners", "Recruiting", 30),
    ("VEND-005", "DataPulse Analytics", "Analytics Software", 30),
    ("VEND-006", "Chicago Workspace", "Office & Rent", 30),
    ("VEND-007", "SecureNet Systems", "Cybersecurity", 30),
    ("VEND-008", "BrightPrint Services", "Printing", 30),
    ("VEND-009", "DesignFlow", "Design Software", 30),
    ("VEND-010", "ConnectCRM", "CRM Software", 30),
    ("VEND-011", "LegalEdge Advisors", "Legal Services", 30),
    ("VEND-012", "PeopleFirst HR", "HR Services", 30),
    ("VEND-013", "AdReach Media", "Advertising", 30),
    ("VEND-014", "FinanceDesk", "Accounting Software", 30),
    ("VEND-015", "NorthLine Telecom", "Telecommunications", 30),
]


def generate_vendors():

    vendors = []

    for vendor_id, name, category, terms in vendor_data:

        vendors.append({
            "vendor_id": vendor_id,
            "vendor_name": name,
            "category": category,
            "payment_terms_days": terms,
            "relationship_start_date":
                f"{random.randint(2022, 2025)}-"
                f"{random.randint(1, 12):02d}-01",
            "status": "Active",
        })

    return pd.DataFrame(vendors)


def save_vendors():

    vendors_df = generate_vendors()

    output_path = DATA_DIR / "vendors.csv"

    vendors_df.to_csv(
        output_path,
        index=False
    )

    print(f"Created {output_path}")
    print(f"Vendors generated: {len(vendors_df)}")

    return vendors_df


# ==================================================
# 5. SUBSCRIPTIONS
# ==================================================

subscription_data = [
    ("SUB-001", "VEND-002", "Cloud Hosting",
     1400.00, "High", "Critical"),

    ("SUB-002", "VEND-005", "Analytics Platform",
     950.00, "High", "High"),

    ("SUB-003", "VEND-007", "Security Monitoring",
     720.00, "High", "Critical"),

    ("SUB-004", "VEND-009", "Design Software",
     850.00, "Low", "Low"),

    ("SUB-005", "VEND-010", "CRM Platform",
     1100.00, "Medium", "High"),

    ("SUB-006", "VEND-012", "HR Platform",
     480.00, "Medium", "Medium"),

    ("SUB-007", "VEND-014", "Accounting Software",
     620.00, "High", "Critical"),

    ("SUB-008", "VEND-015", "Business Internet",
     760.00, "High", "Critical"),
]


def generate_subscriptions():

    subscriptions = []

    for (
        subscription_id,
        vendor_id,
        service_name,
        monthly_cost,
        usage_level,
        business_criticality
    ) in subscription_data:

        subscriptions.append({
            "subscription_id": subscription_id,
            "vendor_id": vendor_id,
            "service_name": service_name,
            "monthly_cost": monthly_cost,
            "next_billing_date": "2026-08-22",
            "usage_level": usage_level,
            "business_criticality": business_criticality,
            "status": "Active",
        })

    return pd.DataFrame(subscriptions)


def save_subscriptions():

    subscriptions_df = generate_subscriptions()

    output_path = DATA_DIR / "subscriptions.csv"

    subscriptions_df.to_csv(
        output_path,
        index=False
    )

    print(f"Created {output_path}")
    print(
        f"Subscriptions generated: "
        f"{len(subscriptions_df)}"
    )

    return subscriptions_df


# ==================================================
# 6. CUSTOMER PAYMENT BEHAVIOR
# ==================================================

# Hidden behavior used only to GENERATE the data.
# It will not appear as a risk label in customers.csv.

customer_payment_behavior = {
    "CUST-001": (0, 3),
    "CUST-002": (5, 12),
    "CUST-003": (15, 25),
    "CUST-004": (0, 5),
    "CUST-005": (0, 4),
    "CUST-006": (3, 10),
    "CUST-007": (8, 16),
    "CUST-008": (0, 3),
    "CUST-009": (0, 6),
    "CUST-010": (5, 12),
    "CUST-011": (0, 5),
    "CUST-012": (2, 8),
    "CUST-013": (7, 15),
    "CUST-014": (0, 4),
    "CUST-015": (5, 10),
    "CUST-016": (0, 3),
    "CUST-017": (3, 8),
    "CUST-018": (0, 6),
    "CUST-019": (8, 18),
    "CUST-020": (2, 7),
    "CUST-021": (0, 5),
    "CUST-022": (4, 10),
    "CUST-023": (10, 20),
    "CUST-024": (0, 4),
    "CUST-025": (5, 12),
}


# ==================================================
# 7. HISTORICAL INVOICES + PAYMENT HISTORY
# ==================================================

def generate_historical_invoices(customers_df):

    invoices = []
    payment_history = []

    invoice_counter = 1
    payment_counter = 1

    # 25 customers x 4 historical invoices
    # = 100 paid invoices
    for _, customer in customers_df.iterrows():

        customer_id = customer["customer_id"]

        payment_terms = int(
            customer["payment_terms_days"]
        )

        min_delay, max_delay = (
            customer_payment_behavior[customer_id]
        )

        for month in [3, 4, 5, 6]:

            issue_date = datetime(
                2026,
                month,
                random.randint(1, 10)
            )

            due_date = issue_date + timedelta(
                days=payment_terms
            )

            amount = round(
                random.uniform(5000, 18000),
                2
            )

            days_late = random.randint(
                min_delay,
                max_delay
            )

            payment_date = due_date + timedelta(
                days=days_late
            )

            invoice_id = (
                f"INV-{invoice_counter:04d}"
            )

            payment_id = (
                f"PAY-{payment_counter:04d}"
            )

            invoices.append({
                "invoice_id": invoice_id,
                "customer_id": customer_id,
                "issue_date": issue_date.date(),
                "due_date": due_date.date(),
                "amount": amount,
                "amount_paid": amount,
                "payment_date": payment_date.date(),
                "status": "Paid",
            })

            payment_history.append({
                "payment_id": payment_id,
                "customer_id": customer_id,
                "invoice_id": invoice_id,
                "invoice_amount": amount,
                "due_date": due_date.date(),
                "payment_date": payment_date.date(),
                "amount_paid": amount,
            })

            invoice_counter += 1
            payment_counter += 1

    return (
        pd.DataFrame(invoices),
        pd.DataFrame(payment_history)
    )


# ==================================================
# 8. CURRENT OPEN INVOICES
# ==================================================

def generate_current_invoices(
    customers_df,
    starting_invoice_number=101
):

    current_invoice_data = [
        ("CUST-001", "2026-07-01", 14500.00),
        ("CUST-002", "2026-07-05", 18200.00),
        ("CUST-003", "2026-06-25", 21000.00),
        ("CUST-004", "2026-07-15", 8500.00),
        ("CUST-005", "2026-07-18", 12500.00),
        ("CUST-006", "2026-07-10", 9600.00),
        ("CUST-007", "2026-06-28", 16800.00),
        ("CUST-008", "2026-07-20", 7200.00),
        ("CUST-009", "2026-07-25", 11500.00),
        ("CUST-010", "2026-07-12", 13800.00),
        ("CUST-011", "2026-08-01", 6500.00),
        ("CUST-013", "2026-07-08", 15400.00),
        ("CUST-014", "2026-08-03", 8900.00),
        ("CUST-016", "2026-08-05", 17200.00),
        ("CUST-019", "2026-07-02", 19800.00),
        ("CUST-021", "2026-08-07", 7600.00),
        ("CUST-023", "2026-06-30", 22400.00),
        ("CUST-024", "2026-08-10", 10500.00),
    ]

    current_invoices = []

    customer_lookup = customers_df.set_index(
        "customer_id"
    )

    invoice_counter = starting_invoice_number

    for (
        customer_id,
        issue_date_string,
        amount
    ) in current_invoice_data:

        issue_date = datetime.strptime(
            issue_date_string,
            "%Y-%m-%d"
        )

        payment_terms = int(
            customer_lookup.loc[
                customer_id,
                "payment_terms_days"
            ]
        )

        due_date = issue_date + timedelta(
            days=payment_terms
        )

        current_invoices.append({
            "invoice_id":
                f"INV-{invoice_counter:04d}",
            "customer_id": customer_id,
            "issue_date": issue_date.date(),
            "due_date": due_date.date(),
            "amount": amount,
            "amount_paid": 0.00,
            "payment_date": None,
            "status": "Open",
        })

        invoice_counter += 1

    return pd.DataFrame(current_invoices)


def save_invoices(customers_df):

    historical_invoices_df, payment_history_df = (
        generate_historical_invoices(
            customers_df
        )
    )

    current_invoices_df = (
        generate_current_invoices(
            customers_df,
            starting_invoice_number=(
                len(historical_invoices_df) + 1
            )
        )
    )

    invoices_df = pd.concat(
        [
            historical_invoices_df,
            current_invoices_df
        ],
        ignore_index=True
    )

    invoices_path = DATA_DIR / "invoices.csv"
    payments_path = DATA_DIR / "payment_history.csv"

    invoices_df.to_csv(
        invoices_path,
        index=False
    )

    payment_history_df.to_csv(
        payments_path,
        index=False
    )

    print(f"Created {invoices_path}")

    print(
        f"Historical paid invoices generated: "
        f"{len(historical_invoices_df)}"
    )

    print(
        f"Current open invoices generated: "
        f"{len(current_invoices_df)}"
    )

    print(
        f"Total invoices generated: "
        f"{len(invoices_df)}"
    )

    print(f"Created {payments_path}")

    print(
        f"Payment history records generated: "
        f"{len(payment_history_df)}"
    )

    return invoices_df, payment_history_df


# ==================================================
# 9. BILLS / ACCOUNTS PAYABLE
# ==================================================

def generate_bills():

    bill_data = [
        (
            "VEND-001",
            "2026-07-25",
            7800.00,
            "Creative production services",
            "Medium"
        ),
        (
            "VEND-002",
            "2026-07-21",
            4200.00,
            "Cloud infrastructure",
            "Critical"
        ),
        (
            "VEND-003",
            "2026-07-28",
            1850.00,
            "Office supplies",
            "Low"
        ),
        (
            "VEND-004",
            "2026-07-20",
            6500.00,
            "Recruiting services",
            "Medium"
        ),
        (
            "VEND-005",
            "2026-07-24",
            2850.00,
            "Analytics platform",
            "High"
        ),
        (
            "VEND-006",
            "2026-08-02",
            12000.00,
            "Office rent",
            "Critical"
        ),
        (
            "VEND-007",
            "2026-07-23",
            3600.00,
            "Cybersecurity services",
            "Critical"
        ),
        (
            "VEND-008",
            "2026-07-29",
            2400.00,
            "Client printing",
            "Medium"
        ),
        (
            "VEND-009",
            "2026-07-26",
            2550.00,
            "Design software licenses",
            "Low"
        ),
        (
            "VEND-010",
            "2026-07-27",
            3300.00,
            "CRM platform",
            "High"
        ),
        (
            "VEND-011",
            "2026-07-18",
            5400.00,
            "Legal services",
            "Medium"
        ),
        (
            "VEND-012",
            "2026-07-30",
            1900.00,
            "HR services",
            "Medium"
        ),
        (
            "VEND-013",
            "2026-07-22",
            9200.00,
            "Advertising campaign",
            "Low"
        ),
        (
            "VEND-014",
            "2026-07-25",
            1860.00,
            "Accounting platform",
            "Critical"
        ),
        (
            "VEND-015",
            "2026-07-24",
            2280.00,
            "Telecommunications",
            "Critical"
        ),
    ]

    bills = []

    for i, (
        vendor_id,
        issue_date_string,
        amount,
        description,
        criticality
    ) in enumerate(
        bill_data,
        start=1
    ):

        issue_date = datetime.strptime(
            issue_date_string,
            "%Y-%m-%d"
        )

        due_date = issue_date + timedelta(
            days=30
        )

        bills.append({
            "bill_id": f"BILL-{i:03d}",
            "vendor_id": vendor_id,
            "issue_date": issue_date.date(),
            "due_date": due_date.date(),
            "amount": amount,
            "amount_paid": 0.00,
            "description": description,
            "business_criticality": criticality,
            "status": "Open",
        })

    return pd.DataFrame(bills)


def save_bills():

    bills_df = generate_bills()

    output_path = DATA_DIR / "bills.csv"

    bills_df.to_csv(
        output_path,
        index=False
    )

    print(f"Created {output_path}")
    print(
        f"Open bills generated: "
        f"{len(bills_df)}"
    )

    return bills_df


# ==================================================
# 10. PAYROLL
# ==================================================

def generate_payroll():

    payroll_records = []

    # BrightPath pays employees every two weeks.
    first_pay_date = datetime(
        2026,
        1,
        2
    )

    # 20 payroll cycles
    for i in range(20):

        pay_date = (
            first_pay_date
            + timedelta(days=14 * i)
        )

        gross_payroll = 28500.00
        payroll_taxes = 5200.00
        benefits = 2300.00

        total_cash_requirement = (
            gross_payroll
            + payroll_taxes
            + benefits
        )

        # August 14, 2026 is our dataset
        # "as-of" date.
        if pay_date.date() < datetime(
            2026,
            8,
            14
        ).date():

            status = "Paid"

        else:

            status = "Scheduled"

        payroll_records.append({
            "payroll_id":
                f"PAYROLL-{i + 1:03d}",
            "pay_date": pay_date.date(),
            "gross_payroll": gross_payroll,
            "payroll_taxes": payroll_taxes,
            "benefits": benefits,
            "total_cash_requirement":
                total_cash_requirement,
            "status": status,
        })

    return pd.DataFrame(payroll_records)


def save_payroll():

    payroll_df = generate_payroll()

    output_path = DATA_DIR / "payroll.csv"

    payroll_df.to_csv(
        output_path,
        index=False
    )

    print(f"Created {output_path}")

    print(
        f"Payroll cycles generated: "
        f"{len(payroll_df)}"
    )

    return payroll_df


# ==================================================
# 11. RUN DATA GENERATION
# ==================================================

# IMPORTANT:
# This section MUST remain at the absolute bottom
# of generate_data.py.
#
# Python first defines all functions above.
# Only then do we call them here.

if __name__ == "__main__":

    print(
        "\nGenerating BrightPath Creative "
        "synthetic data...\n"
    )

    customers_df = save_customers()

    vendors_df = save_vendors()

    subscriptions_df = save_subscriptions()

    invoices_df, payment_history_df = (
        save_invoices(
            customers_df
        )
    )

    bills_df = save_bills()

    payroll_df = save_payroll()

    print(
        "\nDataset generation complete."
    )