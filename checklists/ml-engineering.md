# ML/AI Engineering Checklist

Use for any feature involving trained models, LLM calls, RAG, or agentic
tooling — at design review (G2), build review, release readiness (G9), and
incident review. Complements `llm-security.md` (adversarial security view)
and `checklists/backend-api.md` (functional correctness). Record Result as
Pass / Fail / N-A (N-A needs justification) and cite evidence per
`checklists/README.md`. Standards: `standards/ai-ml/`.

## Problem framing and data

| # | Item | Result | Evidence |
|---|---|---|---|
| 1 | ML task defined with target metric, baseline, and success criteria; "why ML" justified | | |
| 2 | Dataset documented (datasheet or equivalent): provenance, size, date range, known biases | | |
| 3 | Data classification reviewed; no Restricted data sent to model providers without approval | | |
| 4 | PII assessment done; memorization/leakage risk addressed | | |
| 5 | Feature computation verified identical in training and serving (skew test) | | |

## Training and evaluation

| # | Item | Result | Evidence |
|---|---|---|---|
| 6 | Held-out eval dataset exists, is versioned, and was never trained on | | |
| 7 | Error analysis performed; failure taxonomy documented and prioritized | | |
| 8 | Eval suite covers the top failure modes with binary pass/fail criteria | | |
| 9 | Model beats the documented baseline on held-out data | | |
| 10 | Metrics reported per relevant slice, not only aggregate | | |
| 11 | Any LLM-as-judge validated against human-labeled data; agreement recorded | | |
| 12 | Eval results compared to baseline; regressions dispositioned | | |

## Deployment and operations

| # | Item | Result | Evidence |
|---|---|---|---|
| 13 | Model card complete: intended use, limits, eval results, monitoring plan | | |
| 14 | Model version pinned with dataset + code versions recorded | | |
| 15 | Safe failure state defined and exercised (refusal, human handoff, degraded mode) | | |
| 16 | Rollback plan tested; provider fallback documented for external models | | |
| 17 | Monitoring defined: quality/drift metrics, alert thresholds, owner | | |
| 18 | Deprecation/retraining triggers documented | | |
| 19 | AI-specific risks logged in `RISKS.md` with failure mode, blast radius, detection, fallback | | |
| 20 | NIST AI RMF mapping recorded where the project claims AI governance | | |

## Agentic features (if applicable)

| # | Item | Result | Evidence |
|---|---|---|---|
| 21 | Every tool call is authorized, logged, rate-limited, and scoped (least privilege) | | |
| 22 | Agent memory validated and isolated; memory poisoning considered in threat model | | |
| 23 | Human-in-the-loop points defined for irreversible or high-impact actions | | |
| 24 | Prompt-injection defenses per `llm-security.md` verified on all untrusted inputs | | |

Fail items become defects, vulnerabilities, or risks — never buried in
checklist comments. For LLM/agentic security findings, `llm-security.md`
remains the authoritative checklist; this one covers engineering quality.
Items that touch a security control (egress classification, version
pinning, drift runbook, agentic authorization, injection defenses) record
the *engineering evidence* here — the security *verdict* is recorded once,
in `llm-security.md`. Do not double-count a finding in both.
