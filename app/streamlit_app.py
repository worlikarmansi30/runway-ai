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
    .stApp {
        background:
            radial-gradient(circle at 85% 0%, rgba(44, 98, 130, 0.12), transparent 30%),
            #07111f;
        color: #eef4f8;
    }

    [data-testid="stSidebar"] {
        background: #0b1726;
        border-right: 1px solid rgba(255,255,255,0.08);
    }

    [data-testid="stSidebar"] * {
        color: #eef4f8;
    }

    .block-container {
        max-width: 1500px;
        padding-top: 2rem;
        padding-bottom: 4rem;
    }

    h1, h2, h3 {
        letter-spacing: -0.02em;
    }

    .eyebrow {
        color: #70c7c1;
        font-size: 0.78rem;
        font-weight: 700;
        letter-spacing: 0.12em;
        text-transform: uppercase;
        margin-bottom: 0.3rem;
    }

    .hero-title {
        font-size: 2.7rem;
        font-weight: 800;
        line-height: 1;
        margin: 0;
        color: #f6fbff;
    }

    .hero-subtitle {
        color: #9fb0bf;
        font-size: 1rem;
        margin-top: 0.6rem;
        margin-bottom: 0;
    }

    .badge {
        display: inline-block;
        border: 1px solid rgba(112,199,193,0.45);
        background: rgba(112,199,193,0.10);
        color: #8cddd7;
        padding: 0.35rem 0.65rem;
        border-radius: 999px;
        font-size: 0.78rem;
        font-weight: 700;
        margin-left: 0.5rem;
    }

    .panel {
        background: rgba(13, 27, 43, 0.86);
        border: 1px solid rgba(255,255,255,0.08);
        border-radius: 16px;
        padding: 1rem 1.1rem;
        margin-bottom: 0.9rem;
    }

    .panel-label {
        color: #8ea1b2;
        font-size: 0.75rem;
        text-transform: uppercase;
        letter-spacing: 0.08em;
        margin-bottom: 0.25rem;
    }

    .panel-value {
        color: #f4f8fb;
        font-size: 1.25rem;
        font-weight: 750;
    }

    .small-note {
        color: #8295a7;
        font-size: 0.82rem;
        line-height: 1.45;
    }

    .status-safe {
        color: #77d4b1;
        font-weight: 700;
    }

    .status-pending {
        color: #f0c978;
        font-weight: 700;
    }

    .status-alert {
        color: #f19b93;
        font-weight: 700;
    }

    div[data-testid="stMetric"] {
        background: rgba(13, 27, 43, 0.86);
        border: 1px solid rgba(255,255,255,0.08);
        padding: 1rem;
        border-radius: 14px;
    }

    div[data-testid="stMetric"] label {
        color: #8ea1b2 !important;
    }

    .stButton > button {
        border-radius: 10px;
        font-weight: 650;
    }

    [data-testid="stChatMessage"] {
        background: rgba(13, 27, 43, 0.72);
        border: 1px solid rgba(255,255,255,0.06);
        border-radius: 14px;
        padding: 0.35rem 0.6rem;
        margin-bottom: 0.6rem;
    }

    div[data-baseweb="tab-list"] {
        gap: 0.5rem;
    }

    div[data-baseweb="tab"] {
        background: rgba(13, 27, 43, 0.75);
        border-radius: 10px 10px 0 0;
        padding-left: 1rem;
        padding-right: 1rem;
    }

    /* ---------- Portfolio polish: contrast & interaction ---------- */

    .stApp, .stApp p, .stApp li, .stApp span {
        color: #dbe7f0;
    }

    [data-testid="stMarkdownContainer"] p,
    [data-testid="stMarkdownContainer"] li {
        color: #dbe7f0 !important;
        line-height: 1.65;
    }

    [data-testid="stChatMessage"] [data-testid="stMarkdownContainer"] p,
    [data-testid="stChatMessage"] [data-testid="stMarkdownContainer"] li {
        color: #e7eff5 !important;
    }

    [data-testid="stChatMessage"] {
        background: #0d1b2b;
        border: 1px solid #20344a;
        box-shadow: 0 8px 24px rgba(0,0,0,0.12);
    }

    /* Tabs */
    button[data-baseweb="tab"] {
        color: #9eb0bf !important;
    }

    button[data-baseweb="tab"][aria-selected="true"] {
        color: #ffffff !important;
        background: #12243a !important;
    }

    button[data-baseweb="tab"][aria-selected="true"] p {
        color: #ffffff !important;
        font-weight: 700 !important;
    }

    /* Buttons */
    .stButton > button {
        background: #14263b;
        color: #f5f9fc !important;
        border: 1px solid #2b4259;
        min-height: 2.65rem;
        transition: all 0.15s ease;
    }

    .stButton > button p {
        color: #f5f9fc !important;
        font-weight: 700 !important;
    }

    .stButton > button:hover {
        border-color: #70c7c1;
        background: #193149;
        color: #ffffff !important;
    }

    .stButton > button[kind="primary"] {
        background: #1d756f !important;
        border-color: #70c7c1 !important;
        color: #ffffff !important;
    }

    .stButton > button[kind="primary"]:hover {
        background: #238a82 !important;
    }

    /* Chat input */
    [data-testid="stChatInput"] {
        border: 1px solid #2b4259;
        background: #0d1b2b;
    }

    [data-testid="stChatInput"] textarea {
        color: #f5f9fc !important;
    }

    [data-testid="stChatInput"] textarea::placeholder {
        color: #8498aa !important;
        opacity: 1;
    }

    /* Alerts */
    [data-testid="stAlert"] p {
        color: inherit !important;
        font-weight: 550;
    }

    /* Dataframes */
    [data-testid="stDataFrame"] {
        border: 1px solid #20344a;
        border-radius: 12px;
        overflow: hidden;
    }

    /* Metric readability */
    [data-testid="stMetricValue"] {
        color: #f6fbff !important;
        font-weight: 750;
    }

    [data-testid="stMetricLabel"] p {
        color: #9eb0bf !important;
    }

    /* Sidebar reset button should not turn white */
    [data-testid="stSidebar"] .stButton > button {
        background: #12243a !important;
        color: #eef5f9 !important;
        border-color: #294057 !important;
    }

    [data-testid="stSidebar"] .stButton > button p {
        color: #eef5f9 !important;
    }

    /* Expanders / captions */
    [data-testid="stExpander"] {
        background: #0d1b2b;
        border-color: #20344a;
        border-radius: 12px;
    }

    .stCaptionContainer, [data-testid="stCaptionContainer"] {
        color: #91a4b5 !important;
    }

    
    /* ===== Final UI cleanup ===== */

    /* Remove Streamlit's top chrome / blank header area */
    [data-testid="stHeader"] {
        display: none !important;
        height: 0 !important;
    }

    [data-testid="stToolbar"],
    [data-testid="stDecoration"],
    [data-testid="stStatusWidget"] {
        display: none !important;
    }

    /* Pull app content upward after hiding header */
    .block-container {
        padding-top: 1.15rem !important;
        padding-bottom: 2.5rem !important;
    }

    [data-testid="stSidebarContent"] {
        padding-top: 1.15rem !important;
    }

    /* Tighter dashboard rhythm */
    div[data-testid="stMetric"] {
        min-height: 105px !important;
        padding: 0.85rem 0.95rem !important;
    }

    div[data-testid="stMetric"] [data-testid="stMetricValue"] {
        margin-top: 0.25rem !important;
    }

    /* Reduce unnecessary vertical gaps */
    .stMainBlockContainer > div {
        gap: 0.55rem;
    }

    hr {
        margin-top: 1rem !important;
        margin-bottom: 1rem !important;
        border-color: #1d3044 !important;
    }

    /* Brand-consistent active tab: remove Streamlit red */
    div[data-baseweb="tab-highlight"] {
        background-color: #70c7c1 !important;
    }

    div[data-baseweb="tab-border"] {
        background-color: #1d3044 !important;
    }

    button[data-baseweb="tab"][aria-selected="true"] {
        color: #8cddd7 !important;
    }

    button[data-baseweb="tab"][aria-selected="true"] p {
        color: #8cddd7 !important;
    }

    /* Cleaner tab spacing */
    div[data-baseweb="tab-list"] {
        gap: 0.25rem !important;
        margin-top: 0.15rem !important;
    }

    button[data-baseweb="tab"] {
        padding: 0.55rem 0.8rem !important;
    }

    /* Hide Streamlit heading anchor/link icons */
    [data-testid="stHeadingWithActionElements"] a,
    .stMarkdown h1 a,
    .stMarkdown h2 a,
    .stMarkdown h3 a {
        display: none !important;
    }

    /* Keep quick-action buttons compact */
    .stButton > button {
        min-height: 2.45rem !important;
        padding-top: 0.45rem !important;
        padding-bottom: 0.45rem !important;
    }

    /* Give chat area comfortable breathing room */
    [data-testid="stChatMessage"] {
        padding: 0.55rem 0.75rem !important;
    }

    [data-testid="stChatInput"] {
        margin-bottom: 0.6rem !important;
    }

    /* Slightly tighter hero */
    .hero-title {
        font-size: 2.5rem !important;
    }

    .hero-subtitle {
        margin-top: 0.45rem !important;
    }

    
    /* ===== FINAL CONTRAST PATCH ===== */

    /* Active tab brand accent */
    div[data-baseweb="tab-highlight"] {
        background-color: #70c7c1 !important;
    }

    /* Chat message content: force readable text after reruns */
    [data-testid="stChatMessage"] {
        background: #0f2032 !important;
        border: 1px solid #294057 !important;
    }

    [data-testid="stChatMessage"] p,
    [data-testid="stChatMessage"] li,
    [data-testid="stChatMessage"] strong,
    [data-testid="stChatMessage"] em,
    [data-testid="stChatMessage"] div {
        color: #eef5f9 !important;
    }

    /* Normal enabled quick-action buttons */
    .stButton > button:not(:disabled) {
        background: #142a40 !important;
        border: 1px solid #35536d !important;
        color: #f7fbfd !important;
    }

    .stButton > button:not(:disabled) p {
        color: #f7fbfd !important;
        opacity: 1 !important;
    }

    .stButton > button:not(:disabled):hover {
        background: #19364f !important;
        border-color: #70c7c1 !important;
    }

    /* Disabled controls: visibly disabled, but still readable */
    .stButton > button:disabled {
        background: #0d1c2b !important;
        border: 1px solid #1c3044 !important;
        color: #7f93a5 !important;
        opacity: 1 !important;
    }

    .stButton > button:disabled p,
    .stButton > button:disabled span {
        color: #7f93a5 !important;
        opacity: 1 !important;
    }

    /* Chat input in both enabled and temporarily-disabled states */
    [data-testid="stChatInput"] {
        background: #102238 !important;
        border: 1px solid #35536d !important;
        opacity: 1 !important;
    }

    [data-testid="stChatInput"] textarea {
        background: transparent !important;
        color: #f4f8fb !important;
        -webkit-text-fill-color: #f4f8fb !important;
        opacity: 1 !important;
    }

    [data-testid="stChatInput"] textarea::placeholder {
        color: #a3b4c2 !important;
        -webkit-text-fill-color: #a3b4c2 !important;
        opacity: 1 !important;
    }

    [data-testid="stChatInput"] textarea:disabled {
        color: #b5c3ce !important;
        -webkit-text-fill-color: #b5c3ce !important;
        opacity: 1 !important;
    }

    [data-testid="stChatInput"] textarea:disabled::placeholder {
        color: #8297a8 !important;
        -webkit-text-fill-color: #8297a8 !important;
        opacity: 1 !important;
    }

    /* Keep metric cards exactly in the strong populated style */
    [data-testid="stMetric"] {
        background: #0d1d2d !important;
        border: 1px solid #243a50 !important;
    }

    [data-testid="stMetricValue"] {
        color: #ffffff !important;
    }

    [data-testid="stMetricLabel"] p {
        color: #8fd6e5 !important;
    }

    
    /* Defensive reset: tab panels/content must stay on the app navy background */
    [data-baseweb="tab-panel"],
    div[role="tabpanel"] {
        background: transparent !important;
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