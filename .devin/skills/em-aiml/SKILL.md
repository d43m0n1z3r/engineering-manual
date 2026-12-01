---
name: em-aiml
description: AI/ML engineering under the Engineering Manual — model lifecycle, LLM application design, evaluation suites, model documentation, and AI risk management. Use for any feature involving trained models, LLM calls, RAG, or agentic tooling. For adversarial/LLM security testing use em-security; for model/dependency provenance and supply chain use em-supply-chain.
argument-hint: "<task-id or feature description>"
allowed-tools:
  - read
  - grep
  - glob
  - exec
  - edit
---

Execute AI/ML work under the Engineering Manual. This skill covers the
*engineering discipline*; security review stays with `em-security` and
`checklists/llm-security.md` per the em-* precedence rule.

Setup tokens: `{MANUAL}` = Engineering Manual root (`.` inside the manual
repo), `{LEDGER}` = project ledger directory. If `{MANUAL}`/`{LEDGER}` appear literally, this copy was installed without token substitution (e.g. via `npx skills add` or a plugin). Locate the Engineering Manual checkout (a directory containing `manifest.json` and `AGENTS.md`), or run `python3 <manual>/scripts/init_project.py <project> --with-skills` to install substituted copies, then restart the skill.

## Before starting

1. Read `{MANUAL}/AGENTS.md`, `{LEDGER}/STATE.md`, the task card, and its
   phase README. Confirm the task is READY via
   `python3 {MANUAL}/scripts/task_readiness.py --project .` — AI/ML tasks
   follow the same dependency and gate rules as all work.
2. Read `{MANUAL}/standards/ai-ml/model-lifecycle.md` and
   `{MANUAL}/standards/ai-ml/evaluation.md` — they define what evidence
   "done" requires for model artifacts.
3. Check the role: AI/ML work requires the AI/ML Engineer role (or a role
   whose `skills/role-minimums.md` entry covers Cat 24–26). If the
   assigned agent lacks the minimums, escalate — do not silently proceed.

## Execution rules

- **Pipeline before model.** Verify the data pipeline and train/serve
  feature parity before modeling effort.
- **Baseline first.** No model ships without beating a documented
  baseline on held-out data.
- **Evals are evidence.** Build the eval suite per the evaluation
  standard: error analysis → failure taxonomy → binary evaluators.
  LLM-as-judge output counts only after validation against human labels.
- **Version everything.** Model + dataset + code versions are pinned
  together; an unversioned model cannot be released.
- **Safe failure state.** Every LLM/agent feature defines refusal,
  human-handoff, or degraded-mode behavior and exercises it.
- **Data classification applies.** No Restricted data to model
  providers without the applicable approval (`core/03-classifications.md`).
- **Model artifacts are supply-chain items.** Pin sources, verify
  integrity, no untrusted `pickle` loads — see `em-supply-chain`.

## Validation

Run `checklists/ml-engineering.md` against the deliverable and record
results as evidence. Security findings go through `em-security` and
`checklists/llm-security.md`; this skill does not replace them. Update
`STATE.md`, write the handoff, and run `check_ledger.py` before claiming
completion.
