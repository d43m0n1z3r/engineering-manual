# AI/ML Evaluation Report

> Required eval evidence for model- or LLM-backed features (standards/ai-ml/
> evaluation.md §21.5–§21.7). Attach to the gate dossier for G6/G7/G9 as
> applicable. An eval report without a failure taxonomy and judge-validation
> record is incomplete.

## Header

- Artifact / version under evaluation:
- Eval suite version and dataset version(s):
- Date / evaluator (AI/ML Engineer):
- Linked REQ / task / RTM row / model card:

## Failure taxonomy

The prioritized list of how this system fails, from error analysis:

| # | Failure mode | Frequency (of reviewed traces) | Severity | Evaluator type | Status |
|---|---|---|---|---|---|
| 1 | | | | code / human / LLM-judge | covered / gap |

## Evaluator inventory

| Evaluator | Failure mode(s) covered | Type | Deterministic? | Last run result |
|---|---|---|---|---|
| | | | | |

## Results vs. baseline

- Baseline (rule-based / previous model / majority):
- Headline metric(s) this version vs. baseline:
- Slice-level results (per user type, language, input class, edge case):
- Regressions vs. prior eval run and their disposition:

## Judge validation (if LLM-as-judge used)

- Judge model + prompt version:
- Human-labeled validation set: size, labeling method, labeler:
- Agreement metric and result (e.g., Cohen's kappa ≥ 0.8 or justification):
- Re-validation trigger and last re-validation date:

## Critical-mode checklist

| Critical failure mode | Eval check | Result | Evidence |
|---|---|---|---|
| | | Pass / Fail | |

## Gaps and dispositions

Failure modes without evaluator coverage, known eval blind spots, and their
forward disposition (new evaluator, human review cadence, accepted risk
with authority + expiry):

-

## Approval

- Reviewer (independent of author):
- Gate(s) this evidence feeds (G#):
- Human approver:
