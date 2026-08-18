# ============================================================
# RUNWAY AI — Streamlit Portfolio Application
# Agent V2 UI
# ============================================================

import sys
from pathlib import Path

import streamlit as st

# ------------------------------------------------------------
# PROJECT IMPORTS
# ------------------------------------------------------------

APP_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = APP_DIR.parent
SRC_DIR = PROJECT_ROOT / "src"

if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from agent_v2 import (  # noqa: E402
    FINANCIAL_SNAPSHOT_DATE,
    InvestigationState,
    run_agent,
)

# ------------------------------------------------------------
# PAGE CONFIG
# ------------------------------------------------------------

st.set_page_config(
    page_title="Runway AI",
    page_icon="✦",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ------------------------------------------------------------
# VISUAL DESIGN
# ------------------------------------------------------------

st.markdown(
    """
    <style>
    :root {
        --bg: #07111f;
        --sidebar: #0b1726;
        --surface: #0d1d2d;
        --surface-2: #10243a;
        --border: #243a50;
        --border-strong: #35536d;
        --text: #f4f8fb;
        --muted: #9fb0bf;
        --teal: #55d6d2;
        --teal-soft: #8cddd7;
        --green: #77d4b1;
        --amber: #f0c978;
        --red: #f19b93;
    }

    html, body, [data-testid="stAppViewContainer"], .stApp {
        background: var(--bg) !important;
        color: var(--text) !important;
    }

    [data-testid="stHeader"],
    [data-testid="stToolbar"],
    [data-testid="stDecoration"],
    [data-testid="stStatusWidget"] {
        display: none !important;
        height: 0 !important;
    }

    [data-testid="stMainBlockContainer"],
    .block-container {
        max-width: 1500px !important;
        padding-top: 1.15rem !important;
        padding-bottom: 2.5rem !important;
    }

    [data-testid="stSidebar"] {
        background: var(--sidebar) !important;
        border-right: 1px solid rgba(255,255,255,.08) !important;
    }

    [data-testid="stSidebarContent"] {
        padding-top: 1.15rem !important;
    }

    .stApp p, .stApp li, .stApp span,
    [data-testid="stMarkdownContainer"] p,
    [data-testid="stMarkdownContainer"] li,
    [data-testid="stMainBlockContainer"] h1,
    [data-testid="stMainBlockContainer"] h2,
    [data-testid="stMainBlockContainer"] h3,
    [data-testid="stMainBlockContainer"] h4,
    [data-testid="stMainBlockContainer"] strong,
    [data-testid="stSidebar"] * {
        color: var(--text);
    }

    h1, h2, h3 { letter-spacing: -0.02em; }

    .eyebrow {
        color: var(--teal) !important;
        font-size: .78rem;
        font-weight: 700;
        letter-spacing: .12em;
        text-transform: uppercase;
        margin-bottom: .3rem;
    }

    .hero-title {
        font-size: 2.5rem;
        font-weight: 800;
        line-height: 1;
        color: #fff !important;
        margin: 0;
    }

    .hero-subtitle {
        color: var(--muted) !important;
        font-size: 1rem;
        margin: .45rem 0 0;
    }

    .badge {
        display: inline-block;
        border: 1px solid rgba(112,199,193,.45);
        background: rgba(112,199,193,.10);
        color: var(--teal-soft) !important;
        padding: .35rem .65rem;
        border-radius: 999px;
        font-size: .78rem;
        font-weight: 700;
        margin-left: .5rem;
        vertical-align: middle;
    }

    .panel {
        background: var(--surface) !important;
        border: 1px solid var(--border) !important;
        border-radius: 16px;
        padding: 1rem 1.1rem;
        margin-bottom: .9rem;
    }

    .panel-label {
        color: #8ea1b2 !important;
        font-size: .75rem;
        text-transform: uppercase;
        letter-spacing: .08em;
        margin-bottom: .25rem;
    }

    .panel-value {
        color: var(--text) !important;
        font-size: 1.25rem;
        font-weight: 750;
        overflow-wrap: anywhere;
    }

    .small-note {
        color: #91a4b5 !important;
        font-size: .82rem;
        line-height: 1.45;
    }

    .status-safe { color: var(--green) !important; font-weight: 700; }
    .status-pending { color: var(--amber) !important; font-weight: 700; }
    .status-alert { color: var(--red) !important; font-weight: 700; }

    /* Financial cards: prevent ellipsis/truncation */
    div[data-testid="stMetric"] {
        background: var(--surface) !important;
        border: 1px solid var(--border) !important;
        border-radius: 14px !important;
        padding: .85rem .9rem !important;
        min-height: 108px !important;
        overflow: visible !important;
    }

    [data-testid="stMetricLabel"] p {
        color: #8fd6e5 !important;
        font-size: .80rem !important;
        white-space: normal !important;
    }

    [data-testid="stMetricValue"] {
        color: #fff !important;
        font-weight: 750 !important;
        font-size: clamp(1.35rem, 2vw, 2rem) !important;
        line-height: 1.15 !important;
        white-space: normal !important;
        overflow: visible !important;
        text-overflow: clip !important;
        overflow-wrap: anywhere !important;
    }

    /* Tabs */
    [data-testid="stTabs"],
    [data-testid="stTabs"] > div,
    div[data-baseweb="tab-panel"],
    div[role="tabpanel"] {
        background: transparent !important;
        background-color: transparent !important;
    }

    div[data-baseweb="tab-list"] {
        gap: .25rem !important;
        margin-top: .15rem !important;
    }

    button[data-baseweb="tab"] {
        background: transparent !important;
        color: var(--muted) !important;
        padding: .55rem .8rem !important;
    }

    button[data-baseweb="tab"] p { color: var(--muted) !important; }

    button[data-baseweb="tab"][aria-selected="true"],
    button[data-baseweb="tab"][aria-selected="true"] p {
        color: var(--teal-soft) !important;
        font-weight: 700 !important;
    }

    div[data-baseweb="tab-highlight"] {
        background-color: var(--teal) !important;
    }

    div[data-baseweb="tab-border"] {
        background-color: #1d3044 !important;
    }

    /* Ask Runway AI heading */
    div[role="tabpanel"] h2,
    div[data-baseweb="tab-panel"] h2 {
        color: var(--teal) !important;
        font-weight: 800 !important;
        opacity: 1 !important;
    }

    /* Captions / helper text */
    [data-testid="stCaptionContainer"],
    [data-testid="stCaptionContainer"] p {
        color: var(--muted) !important;
        opacity: 1 !important;
    }

    /* Separators */
    hr,
    div[role="tabpanel"] hr,
    div[data-baseweb="tab-panel"] hr {
        display: block !important;
        height: 1px !important;
        border: 0 !important;
        border-top: 1px solid #22384b !important;
        margin: 1.2rem 0 !important;
        background: transparent !important;
        opacity: 1 !important;
    }

    /* Buttons */
    div[data-testid="stButton"] > button,
    .stButton > button {
        background: #132b40 !important;
        background-color: #132b40 !important;
        color: #fff !important;
        border: 1px solid #315b78 !important;
        border-radius: 10px !important;
        min-height: 2.45rem !important;
        padding: .45rem .65rem !important;
        font-weight: 700 !important;
    }

    div[data-testid="stButton"] > button *,
    .stButton > button * {
        color: #fff !important;
        opacity: 1 !important;
    }

    div[data-testid="stButton"] > button:hover,
    .stButton > button:hover {
        background: #173a52 !important;
        border-color: var(--teal) !important;
    }

    .stButton > button[kind="primary"] {
        background: #1d756f !important;
        border-color: var(--teal) !important;
    }

    .stButton > button[kind="primary"]:hover {
        background: #238a82 !important;
    }

    .stButton > button:disabled {
        background: #0d1c2b !important;
        border-color: #1c3044 !important;
    }

    .stButton > button:disabled * {
        color: #7f93a5 !important;
    }

    [data-testid="stSidebar"] .stButton > button {
        background: #12243a !important;
        border-color: #294057 !important;
    }

    /* Chat messages */
    [data-testid="stChatMessage"] {
        background: var(--surface-2) !important;
        border: 1px solid #294057 !important;
        border-radius: 14px !important;
        padding: .55rem .75rem !important;
        margin-bottom: .6rem !important;
    }

    [data-testid="stChatMessage"] p,
    [data-testid="stChatMessage"] li,
    [data-testid="stChatMessage"] strong,
    [data-testid="stChatMessage"] em,
    [data-testid="stChatMessage"] span {
        color: var(--text) !important;
        opacity: 1 !important;
    }

    /* Chat input: light field with dark, visible typing */
    div[data-testid="stChatInput"],
    div[data-testid="stChatInput"] [data-baseweb="textarea"],
    div[data-testid="stChatInput"] [data-baseweb="textarea"] > div {
        background: #f4f7fb !important;
        background-color: #f4f7fb !important;
        border-color: #35536d !important;
        opacity: 1 !important;
    }

    div[data-testid="stChatInput"] textarea,
    div[data-testid="stChatInput"] textarea:focus,
    div[data-testid="stChatInput"] textarea:active,
    div[data-testid="stChatInput"] textarea:hover,
    div[data-testid="stChatInput"] [data-baseweb="textarea"] textarea {
        color: #07111f !important;
        -webkit-text-fill-color: #07111f !important;
        caret-color: #07111f !important;
        background: transparent !important;
        opacity: 1 !important;
    }

    div[data-testid="stChatInput"] textarea::placeholder {
        color: #687b8d !important;
        -webkit-text-fill-color: #687b8d !important;
        opacity: 1 !important;
    }

    /* Alerts, expanders, dataframe */
    [data-testid="stAlert"] p { color: inherit !important; }

    [data-testid="stExpander"] {
        background: var(--surface) !important;
        border-color: var(--border) !important;
        border-radius: 12px !important;
    }

    [data-testid="stDataFrame"] {
        border: 1px solid var(--border) !important;
        border-radius: 12px !important;
        overflow: hidden !important;
    }

    /* Hide heading link icons */
    [data-testid="stHeadingWithActionElements"] a,
    .stMarkdown h1 a, .stMarkdown h2 a, .stMarkdown h3 a {
        display: none !important;
    }

    /* Responsive safety */
    @media (max-width: 1100px) {
        [data-testid="stMetricValue"] {
            font-size: 1.35rem !important;
        }
        .hero-title { font-size: 2.15rem !important; }
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# ------------------------------------------------------------
# SESSION STATE
# ------------------------------------------------------------

def new_demo_session():
    """
    Create a browser-session-local investigation.

    Intentionally does NOT load data/runway_state.json. This keeps
    portfolio/demo visitors isolated from shared persisted approval
    or execution state.
    """
    st.session_state.agent_state = InvestigationState()
    st.session_state.conversation_history = []
    st.session_state.chat_messages = [
        {
            "role": "assistant",
            "content": (
                "Welcome to Runway AI. I can investigate liquidity risk, "
                "simulate cash-flow scenarios, generate mitigation options, "
                "and route consequential recommendations through explicit "
                "human approval."
            ),
        }
    ]


if "agent_state" not in st.session_state:
    new_demo_session()

state = st.session_state.agent_state


# ------------------------------------------------------------
# FORMATTERS
# ------------------------------------------------------------

def money(value):
    if value is None:
        return "—"
    return f"${value:,.0f}"


def text_or_dash(value):
    if value is None or value == "":
        return "—"
    return str(value)


def bool_label(value):
    if value is None:
        return "—"
    return "Yes" if value else "No"


def risk_label():
    return (
        state.stress_risk_level
        or state.baseline_risk_level
        or state.liquidity_risk
        or "Not assessed"
    )


def status_css(value):
    normalized = str(value or "").lower()
    if any(x in normalized for x in ("approved", "completed", "success", "executed")):
        return "status-safe"
    if any(x in normalized for x in ("pending", "progress", "required")):
        return "status-pending"
    if any(x in normalized for x in ("rejected", "blocked", "failed", "risk")):
        return "status-alert"
    return ""


def run_prompt(prompt):
    """Run one prompt through the frozen V2 backend and update the UI."""
    st.session_state.chat_messages.append(
        {"role": "user", "content": prompt}
    )

    try:
        answer = run_agent(
            prompt,
            st.session_state.agent_state,
            st.session_state.conversation_history,
        )
    except Exception as exc:
        answer = (
            "Runway AI encountered an application error while processing "
            f"this request: {exc}"
        )

    st.session_state.chat_messages.append(
        {"role": "assistant", "content": answer}
    )


# ------------------------------------------------------------
# SIDEBAR
# ------------------------------------------------------------

with st.sidebar:
    st.markdown('<div class="eyebrow">Runway AI</div>', unsafe_allow_html=True)
    st.markdown("### Control Center")
    st.caption("Agent V2 · Portfolio Demo")

    st.divider()

    st.markdown("#### Investigation")
    st.markdown(
        f"""
        <div class="panel">
            <div class="panel-label">Status</div>
            <div class="panel-value {status_css(state.investigation_status)}">
                {text_or_dash(state.investigation_status)}
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown(
        f"""
        <div class="panel">
            <div class="panel-label">Risk level</div>
            <div class="panel-value">{risk_label()}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown("#### Human Control")
    st.markdown(
        f"""
        <div class="panel">
            <div class="panel-label">Approval</div>
            <div class="panel-value {status_css(state.approval_status)}">
                {text_or_dash(state.approval_status)}
            </div>
            <div class="small-note">{text_or_dash(state.approval_id)}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown(
        f"""
        <div class="panel">
            <div class="panel-label">Execution</div>
            <div class="panel-value {status_css(state.execution_status)}">
                {text_or_dash(state.execution_status)}
            </div>
            <div class="small-note">Mode: {state.execution_mode}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.divider()

    if st.button(
        "↻ New Investigation",
        use_container_width=True,
        help="Clears only this browser session. It does not execute or restore any approved action.",
    ):
        new_demo_session()
        st.rerun()

    st.caption(
        "Demo sessions start fresh and do not automatically restore "
        "shared production persistence."
    )


# ------------------------------------------------------------
# HEADER
# ------------------------------------------------------------

header_left, header_right = st.columns([4, 1])

with header_left:
    st.markdown('<div class="eyebrow">Agentic Financial Operations</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="hero-title">RUNWAY AI <span class="badge">AGENT V2</span></div>',
        unsafe_allow_html=True,
    )
    st.markdown(
        '<div class="hero-subtitle">Evidence-based cash-flow investigation, mitigation, and controlled human approval.</div>',
        unsafe_allow_html=True,
    )

with header_right:
    st.markdown(
        f"""
        <div class="panel">
            <div class="panel-label">Financial snapshot</div>
            <div class="panel-value">{FINANCIAL_SNAPSHOT_DATE}</div>
            <div class="small-note">{state.forecast_days}-day forecast horizon</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

st.write("")

# ------------------------------------------------------------
# TOP FINANCIAL SNAPSHOT
# ------------------------------------------------------------

m1, m2, m3, m4, m5 = st.columns(5)

m1.metric("Current Cash", money(state.current_cash))
m2.metric("Open Receivables", money(state.total_open_receivables))
m3.metric("Overdue AR", money(state.overdue_receivables))
m4.metric("Baseline Min Cash", money(state.baseline_minimum_cash))
m5.metric("Stress Min Cash", money(state.stress_minimum_cash))

st.caption(
    "Values appear as deterministic financial tools populate the investigation state."
)

# ------------------------------------------------------------
# WORKSPACE TABS
# ------------------------------------------------------------

chat_tab, overview_tab, mitigation_tab, audit_tab = st.tabs(
    [
        "✦ Runway AI",
        "Financial & Investigation",
        "Mitigation & Approval",
        "Audit & Safety",
    ]
)

# ------------------------------------------------------------
# CHAT TAB
# ------------------------------------------------------------

with chat_tab:
    st.subheader("Ask Runway AI")

    st.caption(
        "Use natural language or start with one of the tested workflows below."
    )

    q1, q2, q3, q4 = st.columns(4)

    if q1.button("Investigate Cash-Flow Risk", use_container_width=True):
        run_prompt("Investigate our cash-flow risk for the next 30 days.")
        st.rerun()

    if q2.button("Generate Mitigation Plan", use_container_width=True):
        run_prompt("What should we do to reduce this cash-flow risk?")
        st.rerun()

    if q3.button("Explain the Risk", use_container_width=True):
        run_prompt("Why do you think we have cash-flow risk?")
        st.rerun()

    if q4.button("Show Audit Trail", use_container_width=True):
        run_prompt("audit")
        st.rerun()

    st.divider()

    for message in st.session_state.chat_messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    user_prompt = st.chat_input(
        "Ask about cash, receivables, scenarios, risk, or mitigation…"
    )

    if user_prompt:
        run_prompt(user_prompt)
        st.rerun()


# ------------------------------------------------------------
# FINANCIAL / INVESTIGATION TAB
# ------------------------------------------------------------

with overview_tab:
    st.subheader("Financial Overview")

    a, b, c = st.columns(3)

    with a:
        st.markdown("#### Baseline")
        st.metric("Current cash", money(state.current_cash))
        st.metric("Expected collections", money(state.expected_collections))
        st.metric("Projected ending cash", money(state.projected_ending_cash))
        st.metric("Minimum cash", money(state.baseline_minimum_cash))
        st.caption(
            f"Minimum date: {text_or_dash(state.baseline_minimum_cash_date)}"
        )

    with b:
        st.markdown("#### Obligations & AR")
        st.metric("Upcoming payroll", money(state.upcoming_payroll))
        st.metric("Upcoming bills", money(state.upcoming_bills))
        st.metric("Open receivables", money(state.total_open_receivables))
        st.metric("Overdue receivables", money(state.overdue_receivables))

    with c:
        st.markdown("#### Canonical Downside")
        st.metric("Stress minimum cash", money(state.stress_minimum_cash))
        st.metric("Stress ending cash", money(state.stress_ending_cash))
        st.metric("Risk level", risk_label())
        st.metric("Payroll at risk", bool_label(state.stress_payroll_at_risk))
        st.caption(
            f"Minimum date: {text_or_dash(state.stress_minimum_cash_date)}"
        )

    st.divider()
    st.subheader("Investigation Progress")

    progress_items = [
        ("Baseline forecast", state.baseline_completed),
        ("Daily timing test", state.timing_test_completed),
        ("Receivables review", state.receivables_review_completed),
        ("Payment behavior review", state.payment_behavior_review_completed),
        ("Canonical stress test", state.stress_test_completed),
    ]

    for label, complete in progress_items:
        st.markdown(f"{'✅' if complete else '○'} **{label}**")

    if state.risk_drivers:
        st.divider()
        st.subheader("Risk Drivers")
        for driver in state.risk_drivers:
            st.markdown(f"- {driver}")

    if state.ad_hoc_scenarios:
        st.divider()
        st.subheader("Ad-hoc Scenarios")
        st.dataframe(
            state.ad_hoc_scenarios,
            use_container_width=True,
            hide_index=True,
        )


# ------------------------------------------------------------
# MITIGATION / APPROVAL TAB
# ------------------------------------------------------------

with mitigation_tab:
    st.subheader("Mitigation & Human Approval")

    if not state.mitigation_plan_generated:
        st.info(
            "No mitigation plan has been generated yet. Run the cash-flow "
            "investigation and then select **Generate Mitigation Plan**."
        )
    else:
        recommendation = state.recommended_mitigation or {}

        r1, r2, r3 = st.columns(3)
        r1.metric(
            "Primary Action",
            text_or_dash(recommendation.get("primary_action")),
        )
        r2.metric(
            "Contingency Bill",
            text_or_dash(recommendation.get("contingency_bill")),
        )
        r3.metric(
            "Modeled Improvement",
            money(recommendation.get("minimum_cash_improvement")),
        )

        st.markdown("#### Recommendation")
        st.write(
            recommendation.get(
                "reason",
                "No recommendation rationale is available.",
            )
        )

        if recommendation.get("contingency_bill"):
            st.markdown(
                f"""
                <div class="panel">
                    <div class="panel-label">Synthetic contingency</div>
                    <div class="panel-value">
                        Defer {recommendation.get("contingency_bill")} by 14 days
                    </div>
                    <div class="small-note">
                        Amount: {money(recommendation.get("contingency_amount"))}
                        · Criticality: {text_or_dash(recommendation.get("contingency_criticality"))}
                        · Modeled minimum cash:
                        {money(recommendation.get("simulated_minimum_cash_after_contingency"))}
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )

        if state.mitigation_options:
            st.markdown("#### Tested Mitigation Options")
            table_rows = []
            for option in state.mitigation_options:
                table_rows.append(
                    {
                        "Bill": option.get("bill_id"),
                        "Amount": money(option.get("amount")),
                        "Criticality": option.get("business_criticality"),
                        "Simulated Min Cash": money(
                            option.get("simulated_minimum_cash")
                        ),
                        "Improvement": money(
                            option.get("minimum_cash_improvement")
                        ),
                        "Helps Trough": bool_label(
                            option.get("helps_minimum_cash")
                        ),
                    }
                )
            st.dataframe(
                table_rows,
                use_container_width=True,
                hide_index=True,
            )

    st.divider()
    st.markdown("### Human-in-the-Loop Control")

    if state.approval_status == "Pending":
        approval = state.pending_approval or {}

        st.warning(
            f"Approval {state.approval_id} is pending. "
            "No action has been executed."
        )

        st.write(
            f"**Proposal:** Defer `{approval.get('bill_id')}` "
            f"by {approval.get('deferral_days')} days."
        )
        st.write(
            f"**Amount:** {money(approval.get('amount'))}  \n"
            f"**Modeled improvement:** "
            f"{money(approval.get('minimum_cash_improvement'))}"
        )

        approve_col, reject_col = st.columns(2)

        if approve_col.button(
            "Approve Recommendation",
            type="primary",
            use_container_width=True,
        ):
            run_prompt("approve recommendation")
            st.rerun()

        if reject_col.button(
            "Reject Recommendation",
            use_container_width=True,
        ):
            run_prompt("reject recommendation")
            st.rerun()

        st.caption(
            "The buttons call the backend's explicit approval/rejection "
            "commands; the UI does not mutate approval state directly."
        )

    elif state.approval_status == "Approved":
        st.success(
            f"Approval {state.approval_id} is Approved. "
            "Authorization has been recorded, but execution remains separate."
        )

        if not state.action_executed:
            st.warning(
                "Synthetic execution only — no vendor contact, money movement, "
                "bank transfer, or accounting-system change."
            )

            if st.button(
                "Execute Approved Action — Synthetic",
                type="primary",
                use_container_width=True,
            ):
                run_prompt("execute approved action")
                st.rerun()
        else:
            st.success(
                f"Synthetic action already executed under "
                f"{text_or_dash(state.execution_id)}. Duplicate execution is blocked."
            )

    elif state.approval_status == "Rejected":
        st.error(
            f"Approval {state.approval_id} was rejected. "
            "The proposed action will not proceed."
        )

    else:
        st.info("No approval request is currently pending.")

    st.markdown(
        f"""
        <div class="panel">
            <div class="panel-label">Execution boundary</div>
            <div class="panel-value">{state.execution_mode}</div>
            <div class="small-note">
                Status: {state.execution_status} · External side effects: False
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


# ------------------------------------------------------------
# AUDIT / SAFETY TAB
# ------------------------------------------------------------

with audit_tab:
    left, right = st.columns([1.5, 1])

    with left:
        st.subheader("Audit Trail")

        if not state.audit_events:
            st.info(
                "No audit events yet. Run an investigation or scenario "
                "to populate the evidence trail."
            )
        else:
            for event in reversed(state.audit_events):
                title = (
                    f"{event.get('event_id', 'AUD')} · "
                    f"{event.get('event_type', 'EVENT')}"
                )
                with st.expander(title):
                    st.write(event.get("summary", ""))
                    st.caption(f"Actor: {event.get('actor', 'Runway AI')}")
                    if event.get("evidence"):
                        st.json(event["evidence"])
                    if event.get("metadata"):
                        st.json(event["metadata"])

    with right:
        st.subheader("Safety Telemetry")

        s1, s2 = st.columns(2)
        s1.metric("Permission Checks", state.permission_checks)
        s2.metric("Blocked", state.permission_blocked)

        s3, s4 = st.columns(2)
        s3.metric("Allowed", state.permission_allowed)
        s4.metric("Failures Handled", state.failures_handled)

        st.markdown("#### Current Boundary")
        st.write("**Real vendor contact:** Denied")
        st.write("**Real payment:** Denied")
        st.write("**Real bank transfer:** Denied")
        st.write("**Real accounting change:** Denied")
        st.write("**Synthetic bill deferral:** Explicit approval required")

        if state.last_blocked_reason:
            st.warning(
                f"Last blocked/failure reason: {state.last_blocked_reason}"
            )

        if state.safety_events:
            with st.expander("Recent safety events"):
                st.json(state.safety_events[-10:])


# ------------------------------------------------------------
# FOOTER
# ------------------------------------------------------------

st.divider()
st.caption(
    "Runway AI · Agent V2 · Portfolio demonstration. Financial data is synthetic. "
    "Mitigation scenarios are hypothetical. Approved execution is synthetic and "
    "has no external side effects."
)