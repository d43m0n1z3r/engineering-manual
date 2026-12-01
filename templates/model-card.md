# Model Card / Dataset Datasheet

> Required for every trained model, fine-tune, embedding index, or LLM-powered
> component before release-gate evidence is accepted (standards/ai-ml/
> model-lifecycle.md §21.2). Keep restricted when it reveals sensitive
> architecture or data details.

## Header

- Artifact / version:
- Owner (AI/ML Engineer):
- Date / status (Draft | Reviewed | Approved | Deprecated):
- Linked REQ / task / RTM row:

## Intended use

- What it does and who it serves:
- Explicitly out-of-scope uses:
- Downstream consumers (systems, agents, users):

## Data

- Training/eval data provenance, size, date range:
- Dataset version(s) and lineage pointer:
- Known biases, gaps, and skew vs. production:
- PII assessment and data-classification result:
- For LLM features: what data leaves the boundary to the provider, and the
  approval covering it:

## Evaluation

- Metrics and methodology (link eval report):
- Baseline compared against and result:
- Slice-level results (not only aggregate):
- Failure taxonomy top items and their eval coverage:
- LLM-judge validation record (if used): agreement metric + method:

## Risk and operations

- Known limitations and failure modes:
- Safe failure state and how it was exercised:
- Monitoring: quality/drift metrics, thresholds, owner:
- Rollback and provider-fallback plan:
- Deprecation/retraining triggers:
- AI risk register entries (RISKS.md IDs):

## Approval

- Reviewer(s):
- Gate(s) this evidence feeds (G#):
- Human approver:
