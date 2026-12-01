# PART 21 — AI/ML ENGINEERING AND GOVERNANCE STANDARDS

These standards apply to any project that develops, fine-tunes, deploys, or
integrates machine-learning models or LLM-powered features. They complement —
never replace — the security standards (Part 14), testing standards (Part 11),
and `checklists/llm-security.md`. AI/ML work follows the same gates, evidence,
and approval rules as all other work; these standards define what "done"
means for model artifacts.

## 21.1 Model lifecycle standard

Every model or LLM-powered component moves through the same lifecycle, and
each transition produces evidence:

| Stage | Required evidence | Gate |
|---|---|---|
| Problem framing | ML task definition, target metric, baseline, success criteria, "why ML" justification | G1/G2 |
| Data | Dataset documentation (datasheet), lineage record, classification review per `core/03-classifications.md`, PII assessment | G2 |
| Training/eval | Experiment record: data version, code version, hyperparameters, metrics vs. baseline, eval report | G6/G7 |
| Deployment | Model card, serving parity check (train/serve skew test), rollback plan, monitoring plan | G8/G9 |
| Operations | Drift/quality monitoring, retrain triggers, deprecation plan | P10 ongoing |

Rules:

- **Pipeline before model.** The data pipeline must be correct and tested
  before modeling effort is spent (Google Rule #4). Feature computation must
  be identical in training and serving — verified by a skew test, not assumed.
- **Models are versioned artifacts.** A model version pins the dataset
  version, code version, and parameters that produced it. An unversioned
  model cannot be released.
- **Baseline first.** No model ships without beating a documented baseline
  (rule-based, previous model, or majority-class) on held-out data.
- **Deprecation is planned.** Every deployed model has a documented
  deprecation path before deployment approval.

## 21.2 Model and dataset documentation

Every model artifact ships with a **Model Card** and every training dataset
with a **Datasheet** (or equivalent structured record). Minimum contents:

- Intended use and explicitly out-of-scope uses
- Training data provenance, size, date range, and known biases/gaps
- Evaluation methodology and results (metrics, slices, failure modes)
- Limitations, known risks, and monitoring plan
- For LLM features: model/provider name, version pinning, fallback plan,
  and data-egress classification (what leaves the boundary to the provider)

These documents are gate evidence, filed under `EVIDENCE/` and linked from
the RTM row for the requirement they satisfy.

## 21.3 NIST AI RMF mapping

The NIST AI Risk Management Framework (AI RMF 1.0 + Generative AI Profile,
NIST-AI-600-1) is adopted as a *mapping lens*, not a compliance claim. Its
four functions align with EM structures:

| AI RMF function | EM mapping |
|---|---|
| GOVERN | Charter, authority register, AI risk register owner, policy in `core/` and standards |
| MAP | Context established in P01/P02; AI risks logged in `RISKS.md`; threat model includes agentic/ML threats (Cat 26) |
| MEASURE | Eval suites (Part 16 evaluation standard), checklists, gate criteria, seeded-defect exercises |
| MANAGE | Incident response (`em-incident-response`), model deprecation, retraining triggers, waiver rules |

Projects in regulated contexts (EU AI Act, ISO 42001) record the mapping in
their architecture decision records; EM does not assert compliance — it
produces the evidence a compliance assessment would need.

## 21.4 AI risk register

AI/ML-specific risks are recorded in `RISKS.md` with the standard fields plus:

- **Failure mode** — what the model/system does when it is wrong (confident
  wrong answer, hallucination, biased output, unsafe tool call)
- **Blast radius** — which users, data, or systems are affected
- **Detection** — what monitoring or eval would surface it
- **Fallback** — the safe failure state (refusal, human handoff, degraded
  mode). Every LLM/agent feature MUST define its safe failure state at
  design time.

Use `templates/ai-risk-register.md` for the AI-specific field layout; risks
that map to known vulnerabilities stay in the Vulnerability Register
instead.
