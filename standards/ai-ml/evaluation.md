## 21.5 AI/ML evaluation standard

Evaluating AI/ML systems is different from testing code: outputs are
probabilistic, so "the test passed" cannot mean "the model is correct."
This standard defines how evaluation evidence is produced.

### The eval ladder

1. **Error analysis first.** Before writing evaluators, a domain expert
   reviews 20–50 real (or realistically synthetic) traces and performs
   open coding → axial coding → a **failure taxonomy**: the enumerated,
   prioritized list of how this system actually fails. Evals exist to
   track the top failure modes — not generic quality vibes.
2. **Code evaluators for objective failures.** Format validity, required
   fields, policy checks, exact-match conditions — deterministic checks,
   fast and cheap.
3. **Human evaluation for novel failure modes.** Until a failure mode is
   understood well enough to automate, humans grade it.
4. **LLM-as-judge for scale.** Only for subjective failures that humans
   defined. A judge is trusted only after **validation against a
   human-labeled dataset** — unvalidated judges are not evidence.

### Eval rules

- **Binary over scores.** Prefer pass/fail criteria with a defined line
  between acceptable and unacceptable. Numeric quality scores without a
  decision threshold are not gate evidence.
- **Judge validation is mandatory.** Record judge-vs-human agreement
  (e.g., Cohen's kappa or simple agreement rate with the methodology)
  before an LLM judge's output counts as evidence. Re-validate when the
  prompt, model version, or failure taxonomy changes.
- **Held-out discipline.** Eval datasets are never trained on; synthetic
  eval data is labeled as such and checked for distribution drift against
  production traces.
- **Regression gating.** Every change to prompts, models, retrieval, or
  tools re-runs the eval suite; results are compared to the recorded
  baseline, and regressions beyond the agreed threshold block release.
- **Slice reporting.** Report metrics per relevant slice (user type,
  language, input length, edge cases) — aggregate scores hide the
  failures that matter.

## 21.6 Production readiness for ML systems

Adapted from Google's ML Test Score and Rules of ML. Before a model-backed
feature passes its release gate, the following must have evidence:

| Area | Required check |
|---|---|
| Pipeline | Feature computation identical in train and serve (skew test); pipeline tests pass |
| Data | Freshness and schema validation on live inputs; anomaly detection on input distributions |
| Model | Version pinned; eval suite green vs. baseline; model card complete |
| Serving | Rollback plan tested; fallback/safe-failure state defined and exercised |
| Monitoring | Quality/drift metrics defined with alert thresholds; owner assigned |
| Debt | ML-specific technical debt (hidden feedback loops, undeclared consumers, boundary erosion) logged in `RISKS.md` |

## 21.7 Quantitative defaults (guidance, adjustable by risk)

| Metric | Default threshold |
|---|---|
| Eval suite pass rate on critical failure modes | 100% of defined critical-mode checks |
| Judge-human agreement | ≥ 0.8 (or documented justification for lower, with human spot-checks) |
| Eval dataset size | ≥ 100 examples per critical failure mode; ≥ 20–50 traces minimum for error analysis |
| Train/serve skew | 0 unexplained feature discrepancies |
| Critical-path model latency/cost | Within the NFR recorded at G2; regression > 10% needs justification |

Thresholds are starting points — the project records its own in the test
plan and gate dossier, with rationale.
