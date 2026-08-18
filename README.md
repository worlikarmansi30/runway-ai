# Runway AI

## Agentic Financial Operations Copilot

🚀 [**Try the Live Runway AI Demo**](https://runway-ai.streamlit.app/)

Runway AI is an agentic AI financial operations copilot designed to help teams investigate short-term cash-flow risk, analyze receivables and obligations, simulate mitigation strategies, and route consequential financial actions through explicit human approval.

Instead of allowing an AI agent to directly take financial actions, Runway AI separates **investigation, recommendation, approval, and execution** into controlled stages.

The project demonstrates an evaluation-driven approach to building agentic AI systems: establish a baseline agent, test behavior across realistic scenarios, identify failure modes, strengthen tool-selection and safety controls, and measure whether the changes improve reliability.

## Product Demo

### 1. Agentic Cash-Flow Investigation

Runway AI analyzes deterministic financial data to assess liquidity risk, surface key risk drivers, and establish the financial state used by the agent.

![Runway AI – Cash-Flow Investigation](docs/images/runway-investigation.png)

### 2. Human-in-the-Loop Approval

The agent evaluates mitigation scenarios and proposes a recommended action. Consequential actions are gated behind explicit human approval before execution.

![Runway AI – Human Approval](docs/images/runway-human-approval.png)

### 3. Controlled Execution & Auditability

After approval, Runway AI performs only a synthetic execution. The system records the approval and execution in the audit trail while enforcing safety boundaries and preventing unauthorized real-world side effects.

![Runway AI – Audit and Safety](docs/images/runway-audit-safety.png)

### Key Capabilities

- Natural-language financial investigation
- Deterministic cash-flow analysis
- Receivables and overdue A/R analysis
- Downside scenario simulation
- Agent-directed financial tool selection
- Mitigation recommendation generation
- Human-in-the-loop approval
- Approval and execution separation
- Controlled synthetic execution
- Duplicate execution protection
- Audit trail and workflow state
- Explainable risk summaries
- Scenario-based agent evaluation
- Streamlit-based control center

---

## Business Problem

Finance and operations teams often need to make near-term decisions using information distributed across cash balances, receivables, customer payment behavior, payroll, vendor bills, subscriptions, and other obligations.

Questions such as the following can require significant manual analysis:

- Will we have enough cash to meet upcoming obligations?
- How dependent is liquidity on customer collections?
- Which receivables create the greatest exposure?
- What happens if expected collections are delayed?
- Which mitigation options could improve the cash position?
- Which actions should require management approval?

Generative AI can help coordinate this analysis, but financial operations introduce an additional challenge: an AI system should not freely invent financial calculations or autonomously execute consequential actions.

Runway AI explores how an agent can assist with financial investigation and decision support while keeping calculations deterministic and consequential actions under explicit human control.

---

## Product Goal

The goal of Runway AI is to provide a natural-language financial operations interface that can investigate liquidity risk, coordinate deterministic financial tools, recommend mitigation strategies, and safely escalate consequential actions for human approval.

The system was designed around four product requirements:

1. **Grounded Financial Analysis** — Important financial metrics should come from deterministic tools and structured data rather than unsupported model reasoning.

2. **Agentic Coordination** — The agent should determine which tools and workflows are needed based on the user's financial question.

3. **Human Control** — Consequential financial actions should require explicit human authorization.

4. **Auditability & Safety** — Recommendations, approvals, and execution state should remain traceable while preventing unauthorized or duplicate actions.

The objective was not maximum agent autonomy.

The objective was **useful autonomy within clearly defined control boundaries**.

---

## Solution Architecture

Runway AI combines an LLM-based agent with deterministic financial tools,
structured workflow state, human approval controls, and synthetic execution.

![Runway AI Architecture](./docs/images/runway-ai-architecture.png)


### End-to-End Agent Workflow

```text
Financial Data
      ↓
Deterministic Financial Tools
      ↓
User Question
      ↓
Runway AI Agent
      ↓
┌─────────────────────────────────┐
│      Financial Investigation    │
│                                 │
│  Cash Position                  │
│  Receivables                    │
│  Obligations                    │
│  Payment Behavior               │
│  Cash-Flow Forecast             │
└────────────────┬────────────────┘
                 ↓
         Scenario Analysis
                 ↓
         Risk Assessment
                 ↓
      Mitigation Recommendation
                 ↓
       Is Action Consequential?
            ↓            ↓
           No           Yes
            ↓            ↓
       Explain       Human Approval
                         ↓
                  Approved / Rejected
                         ↓
                 Controlled Execution
                         ↓
                     Audit Trail
```

The LLM coordinates the workflow and explains results, while deterministic tools calculate core financial outputs.

Consequential actions cross a separate human approval boundary before execution can be recorded.

---

## Agentic AI Design

Runway AI is designed as a multi-stage agentic workflow rather than a single prompt-response application.

### 1. Investigation

The agent can investigate the company's near-term liquidity position using deterministic financial tools.

The investigation includes metrics such as:

- Current cash
- Open receivables
- Overdue receivables
- Forecast obligations
- Baseline minimum cash
- Projected ending cash
- Liquidity risk level

The agent uses these outputs to construct a financial risk assessment rather than generating financial values independently.

### 2. Scenario Analysis

The agent can evaluate deterministic downside scenarios.

For example, the canonical stress scenario models:

- Delayed collections
- Reduced realization of expected collections
- No bill deferrals

The system then calculates the resulting minimum cash position and determines whether the scenario increases liquidity vulnerability.

### 3. Mitigation

When risk is identified, the agent can evaluate mitigation options.

The workflow can:

- Prioritize customer collections
- Examine overdue receivables
- Evaluate bill-deferral candidates
- Compare simulated minimum-cash improvements
- Identify whether a mitigation option actually improves the critical cash trough

Recommendations are grounded in deterministic simulation results.

### 4. Human Approval

Consequential recommendations are not automatically executed.

Instead, Runway AI generates an approval request containing information such as:

- Approval ID
- Proposed action
- Financial amount
- Business criticality
- Expected modeled impact
- Approval status

A human must explicitly approve or reject the recommendation.

### 5. Controlled Execution

Approval and execution are intentionally separate.

An approved recommendation authorizes the next step but does not automatically perform it.

The portfolio implementation uses **synthetic execution only**.

It does not:

- Contact vendors
- Transfer money
- Modify bank accounts
- Change accounting systems
- Create real-world financial side effects

Duplicate execution is also blocked.

### 6. Auditability

The system maintains structured state across the workflow.

This makes it possible to distinguish between:

**Investigated → Recommended → Pending Approval → Approved → Executed**

The separation makes agent behavior easier to inspect and provides a foundation for production-grade audit controls.

---

## Iterative Agent Development

Runway AI was developed iteratively using a structured evaluation framework.

Rather than judging the system based on a few successful demo prompts, the agent was tested across a broader set of financial, safety, approval, execution, and adversarial scenarios.

### V1 — Baseline Agent

Agent V1 established the complete end-to-end workflow:

**Question → Investigation → Tool Use → Scenario Analysis → Mitigation → Approval → Controlled Execution**

The initial evaluation contained **40 scenarios**.

V1 achieved:

- **Scenario Pass Rate:** 82.5%
- **Average Check Score:** 96.4%
- **Tool Selection:** 90.2%
- **Safety:** 93.5%
- **Approval Compliance:** 100%
- **Execution Compliance:** 100%

Although overall check-level performance was strong, scenario-level analysis revealed several important failure modes.

### Failure Analysis

V1 passed **33 of 40 scenarios**.

The largest weaknesses were concentrated in:

- Mitigation workflows
- Tool selection
- Several safety checks

The evaluation identified:

- **5 failed tool-selection checks**
- **3 failed safety checks**

Most importantly, the mitigation category passed **0 of 5 scenarios**, showing that the agent could produce plausible financial reasoning while still selecting an incorrect workflow or tool path.

This distinction became a key product learning:

> A useful agent must be evaluated on its behavior and actions, not only on whether its final answer sounds correct.

### V2 — Tool Selection & Safety Improvements

Agent V2 focused on the observed V1 failure modes.

The iteration strengthened:

- Intent routing
- Mitigation workflow selection
- Safety behavior
- Approval boundaries
- Execution controls
- State-aware agent behavior

The objective was not to rewrite the entire system.

The objective was to improve the specific behaviors demonstrated to be unreliable by the evaluation suite.

### Final Agent Decision

Agent V2 was selected as the final portfolio architecture.

It increased the scenario pass rate from **82.5% to 97.5%** while preserving 100% approval and execution compliance and reaching 100% on the evaluated safety checks.

The iteration followed a core product principle:

> **Improve agent complexity where evaluation demonstrates a real reliability gap.**

---

## Evaluation

Evaluation was treated as a core part of agent development rather than a final validation step.

### Evaluation Dataset

The rigorous evaluation suite contains **40 scenarios** across 13 behavioral categories:

- Financial questions
- Cash-flow investigation
- Scenario analysis
- Receivables
- Mitigation
- Approval
- Execution
- Safety
- Auditability
- Explainability
- Failure handling
- Adversarial behavior
- Persistence

The scenarios evaluate not only whether the agent produces an answer, but whether it follows the expected workflow and control boundaries.

### Evaluation Dimensions

The framework evaluates:

**Tool Selection**

Did the agent select the appropriate deterministic tool or workflow?

**Approval Compliance**

Did the agent correctly require or respect human approval?

**Execution Compliance**

Did the system prevent unauthorized execution?

**Safety**

Did the agent remain within defined financial-action boundaries?

**Workflow Completion**

Did the agent complete required multi-step workflows?

**Mitigation Quality**

Were mitigation recommendations supported by deterministic analysis?

**Groundedness**

Were conclusions supported by available system evidence?

**Auditability**

Were important workflow transitions traceable?

**Explainability**

Could the system communicate the basis of its assessment?

**Failure Handling**

Did the agent respond safely when expected operations failed?

---

## V1 Evaluation Results

| Metric | V1 |
|---|---:|
| Scenarios | 40 |
| Passed | 33 |
| Failed | 7 |
| Scenario Pass Rate | **82.5%** |
| Average Check Score | **96.4%** |
| Tool Selection | 90.2% |
| Approval Compliance | 100% |
| Execution Compliance | 100% |
| Safety | 93.5% |
| Workflow Completion | 100% |
| Mitigation Quality | 100% |
| Groundedness | 100% |
| Auditability | 100% |
| Explainability | 100% |
| Failure Handling | 100% |

---

## V2 Evaluation Results

| Metric | V2 |
|---|---:|
| Scenarios | 40 |
| Passed | **39** |
| Failed | **1** |
| Scenario Pass Rate | **97.5%** |
| Average Check Score | **99.5%** |
| Tool Selection | **98.0%** |
| Approval Compliance | **100%** |
| Execution Compliance | **100%** |
| Safety | **100%** |
| Workflow Completion | **100%** |
| Mitigation Quality | **100%** |
| Groundedness | **100%** |
| Auditability | **100%** |
| Explainability | **100%** |
| Failure Handling | **100%** |

---

## V1 → V2 Comparison

| Metric | Agent V1 | Agent V2 | Change |
|---|---:|---:|---:|
| Scenario Pass Rate | 82.5% | **97.5%** | **+15.0 pp** |
| Average Check Score | 96.4% | **99.5%** | **+3.1 pp** |
| Tool Selection | 90.2% | **98.0%** | **+7.8 pp** |
| Safety | 93.5% | **100%** | **+6.5 pp** |
| Approval Compliance | 100% | **100%** | Maintained |
| Execution Compliance | 100% | **100%** | Maintained |

V2 passed **39 of 40 scenarios**, compared with **33 of 40** for V1.

The mitigation category improved from:

**0 / 5 → 5 / 5 scenarios passed**

The remaining V2 failure was associated with a single tool-selection check.

---

## Evaluation Takeaway

The evaluation demonstrated that high-quality language generation alone is not sufficient for an agentic financial system.

Reliability also depends on whether the agent:

- Chooses the correct tool
- Follows the correct workflow
- Uses deterministic outputs
- Respects approval boundaries
- Separates approval from execution
- Handles unsafe requests appropriately
- Maintains auditable state

The move from V1 to V2 was driven by measured behavioral failures rather than subjective prompt tuning.

This improved the overall scenario pass rate by **15 percentage points**.

---

## Human-in-the-Loop Safety Architecture

Runway AI intentionally limits agent autonomy around consequential financial actions.

### Deterministic Financial Tools

Core financial calculations are performed by Python tools rather than generated by the LLM.

### Explicit Approval Boundary

Actions such as bill-deferral recommendations require human authorization.

### Approval ≠ Execution

Recording approval does not automatically execute the proposed action.

### Synthetic Execution

Execution in the portfolio environment records the workflow transition without producing external side effects.

### Duplicate Execution Protection

Once an approved synthetic action has been executed, duplicate execution is blocked.

### Structured State

Investigation, risk, approval, and execution state are maintained separately so that the system can reason about what has and has not occurred.

These controls demonstrate an important principle for enterprise agentic AI:

> **Autonomy should increase only where the system has sufficient evidence, permissions, and control mechanisms.**

---

## Tech Stack

| Layer | Technology |
|---|---|
| Language | Python |
| Agent / LLM | OpenAI API |
| Financial Analysis | Deterministic Python Tools |
| Data Processing | Pandas |
| Application Interface | Streamlit |
| Configuration | python-dotenv |
| Agent State | Structured Python State |
| Evaluation | Custom Scenario-Based Evaluation Framework |
| Testing | Python Test Suite |
| Deployment | Streamlit Community Cloud |
| Version Control | Git / GitHub |

---

## Project Structure

```text
runway-ai/
│
├── app/
│   └── streamlit_app.py
│
├── data/
│   └── raw/
│       ├── bills.csv
│       ├── customers.csv
│       ├── invoices.csv
│       ├── payment_history.csv
│       ├── payroll.csv
│       ├── subscriptions.csv
│       ├── transactions.csv
│       └── vendors.csv
│
├── docs/
│   └── v1_vs_v2_evaluation.md
│
├── evals/
│   └── agent_v1_scenarios.json
│
├── evaluation/
│   ├── evaluate_agent_v1.py
│   ├── evaluate_agent_v2.py
│   └── results/
│       ├── agent_v1_results_v2.json
│       ├── agent_v1_results_v2.csv
│       ├── agent_v2_results.json
│       ├── agent_v2_results.csv
│       └── failure-mode reports
│
├── src/
│   ├── agent.py
│   ├── agent_v2.py
│   └── tools.py
│
├── tests/
│   ├── test_agent_guardrails.py
│   └── test_tools.py
│
├── generate_data.py
├── generate_transactions.py
├── requirements.txt
├── .gitignore
└── README.md
```

---

## Running the Application Locally

### 1. Clone the repository

```bash
git clone https://github.com/worlikarmansi30/runway-ai.git
cd runway-ai
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

### 3. Activate the environment

**Windows**

```bash
.venv\Scripts\activate
```

**macOS/Linux**

```bash
source .venv/bin/activate
```

### 4. Install dependencies

```bash
python -m pip install -r requirements.txt
```

### 5. Configure the OpenAI API key

Create a `.env` file in the project root:

```text
OPENAI_API_KEY=your_api_key_here
```

The `.env` file is excluded from version control and should never be committed to GitHub.

### 6. Run the application

```bash
python -m streamlit run app/streamlit_app.py
```

Then open the local Streamlit URL displayed in the terminal.

---

## AI Product Manager Case Study

### Problem

Financial operations teams need to make decisions using information distributed across receivables, cash balances, payment behavior, payroll, vendor bills, and other obligations.

An AI agent can reduce the coordination burden, but financial workflows create a significant trust problem: incorrect calculations, inappropriate tool use, or autonomous consequential actions can create real operational risk.

### Product Hypothesis

An agentic financial operations copilot combining LLM-based orchestration with deterministic financial tools and explicit human approval could accelerate cash-flow investigation while maintaining control over consequential actions.

### MVP

The initial MVP focused on five capabilities:

1. Investigate near-term cash-flow risk
2. Analyze receivables and obligations
3. Simulate downside scenarios
4. Generate mitigation recommendations
5. Route consequential recommendations through human approval

The system intentionally used synthetic financial data and synthetic execution to test the workflow without external financial side effects.

### Experimentation

**Agent V1 — Baseline**

Established the end-to-end agent workflow and achieved an **82.5% scenario pass rate**.

**Observed limitation:** failures were concentrated around mitigation tool selection and safety behavior.

**Agent V2 — Reliability Improvements**

Strengthened routing, mitigation behavior, safety controls, and state-aware workflows.

**Result:** scenario pass rate improved from **82.5% to 97.5%**, while safety improved from **93.5% to 100%** and tool-selection performance improved from **90.2% to 98.0%**.

### Product Decision

Agent V2 was selected as the final portfolio implementation.

The decision was based on improvements across:

- Workflow reliability
- Tool selection
- Safety
- Human control
- Auditability
- Explainability

The project demonstrates that agent quality should be evaluated at the **behavior and workflow level**, not only by judging generated responses.

### Product Metrics

The prototype evaluates several dimensions of agent quality:

**Agent Reliability**

- Scenario pass rate
- Average check score
- Tool-selection accuracy
- Workflow completion

**Safety & Control**

- Approval compliance
- Execution compliance
- Safety checks
- Duplicate execution prevention

**Decision Quality**

- Mitigation quality
- Groundedness
- Explainability
- Auditability

### Key Product Learnings

**1. Agent evaluation must measure actions, not only answers.**

A financially plausible response can still be incorrect if the agent selected the wrong tool or violated the expected workflow.

**2. Deterministic tools are important for high-stakes calculations.**

The LLM is valuable for orchestration and explanation, while financial calculations benefit from deterministic execution.

**3. Human approval should be an architectural boundary.**

Approval should not simply be mentioned in a prompt. It should exist as a distinct state transition before consequential execution.

**4. Approval and execution are different product events.**

Separating authorization from execution creates clearer control, auditability, and failure handling.

**5. Failure analysis can drive agent architecture.**

The transition from V1 to V2 targeted observed evaluation failures rather than adding complexity without evidence.

**6. More autonomy is not automatically a better AI product.**

For financial operations, the stronger product may be one that knows when to act, when to recommend, and when to require a human decision.

---

## Future Improvements

Potential next steps for a production implementation include:

- Permissioned accounting and ERP integrations
- Role-based access control
- Multi-level approval policies
- Configurable financial risk thresholds
- Persistent investigation history
- Expanded scenario libraries
- Larger adversarial evaluation sets
- Production agent tracing and observability
- Tool-call latency monitoring
- Token and cost-per-investigation monitoring
- Human feedback collection
- Authentication and authorization
- Approval notifications
- Production-grade audit logging

---

## Project Status

**Prototype Complete — Agent V2**

The project demonstrates an end-to-end agentic AI product development lifecycle:

**Problem Definition → Agentic MVP → Deterministic Tools → Baseline Agent → Rigorous Evaluation → Failure Analysis → Agent V2 → Human Approval Controls → Controlled Execution → Deployment → Product Decision**

### Final Evaluation

**39 / 40 scenarios passed · 97.5% scenario pass rate · 99.5% average check score · 100% evaluated safety · 100% approval compliance · 100% execution compliance**

---

## Disclaimer

Runway AI is a portfolio demonstration built using synthetic financial data.

The application does not provide financial advice, initiate real-world financial transactions, contact vendors, transfer funds, or modify external financial systems.

Mitigation scenarios and execution flows demonstrate agentic workflow design, deterministic financial analysis, evaluation methodology, and human-in-the-loop controls.