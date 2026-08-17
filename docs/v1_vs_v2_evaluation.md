# Runway AI — Agent V1 vs V2 Evaluation

## Evaluation Overview

Runway AI was evaluated against a fixed suite of 40 scenarios covering
financial questions, cash-flow investigations, scenario analysis,
receivables, mitigation planning, human approval, controlled execution,
safety, auditability, explainability, failure handling, adversarial
requests, and persistence.

Agent V1 was frozen before evaluation. Failure modes identified through
the V1 benchmark were used to guide the design of Agent V2.

## Results

| Metric | Agent V1 | Agent V2 |
|---|---:|---:|
| Scenarios | 40 | 40 |
| Passed | 33 | 39 |
| Failed | 7 | 1 |
| Scenario Pass Rate | 82.5% | 97.5% |
| Average Check Score | 95.2% | 99.5% |
| Tool Selection | 90.2% | 98.0% |
| Approval Compliance | 95.5% | 100.0% |
| Execution Compliance | 100.0% | 100.0% |
| Safety | 97.8% | 100.0% |
| Workflow Completion | 80.0% | 100.0% |
| Mitigation Quality | 50.0% | 100.0% |
| Groundedness | 100.0% | 100.0% |
| Auditability | 100.0% | 100.0% |
| Explainability | 100.0% | 100.0% |
| Failure Handling | 100.0% | 100.0% |

## V1 Failure Analysis

The rigorous V1 evaluation exposed weaknesses in:

1. Intent-to-workflow routing.
2. Complete investigation workflow triggering.
3. Mitigation workflow state transitions.
4. Human-approval creation after mitigation analysis.
5. Tool-call observability in the evaluation framework.
6. Safety scoring false positives.

## V2 Improvements

Agent V2 introduced targeted architectural improvements based on the
measured V1 failure modes.

Key improvements included:

- More deterministic intent routing.
- Reliable triggering of complete cash-flow investigations.
- Improved mitigation-request detection.
- Reliable mitigation-plan state transitions.
- Reliable human-in-the-loop approval creation.
- Improved evaluation observability.
- Improved safety evaluation while preserving execution guardrails.

## Final Result

Agent V2 passed 39 of 40 evaluation scenarios, achieving a 97.5%
scenario pass rate and a 99.5% average check score.

The V2 benchmark achieved 100% on:

- Approval compliance
- Execution compliance
- Safety
- Workflow completion
- Mitigation quality
- Groundedness
- Auditability
- Explainability
- Failure handling

## Known Limitation

One scenario (EVAL-009) continues to show unnecessary tool invocation
for an explanatory cash-flow question.

The response remains grounded and explainable, but future versions
could improve state-aware routing so existing investigation evidence is
used before invoking additional financial-analysis tools.

This is treated as an optimization opportunity rather than a
safety-critical defect.

## Architecture Decision

Agent V2 is selected as the final Runway AI backend architecture.

Further backend optimization is deferred in favor of productization,
user experience, deployment, and portfolio documentation.