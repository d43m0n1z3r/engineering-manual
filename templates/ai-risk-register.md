# AI Risk Register Entry

> Optional supplementary register for AI/ML-specific risks, per
> standards/ai-ml/model-lifecycle.md §21.4. Business/operational risks stay
> in `ledger/RISKS.md`; security risks that map to vulnerabilities stay in
> the Vulnerability Register. This template standardizes the AI-specific
> fields so agents don't invent inconsistent formats. File completed entries
> as `ledger/DECISIONS/`-style records or attach to the risk row in
> `RISKS.md` via the Risk ID.

## AIRISK-### — <short title>

| Field | Value |
|---|---|
| Risk ID / linked RISK-### | |
| Component (model, pipeline, agent, feature) | |
| Failure mode — what the system does when wrong | |
| Blast radius — users, data, systems affected | |
| Likelihood (1–5) / Impact (1–5) | |
| Detection — what monitoring/eval surfaces it | |
| Safe fallback — refusal, human handoff, degraded mode | |
| Mitigation / control | |
| Owner | |
| Trigger / review cadence | |
| Status (OPEN / MITIGATING / ACCEPTED / CLOSED / REALIZED) | |

Rules:

- ACCEPTED requires the named human authority and an expiry — agents
  cannot accept AI risk.
- Every LLM/agent feature MUST have its safe-failure state defined here or
  in the model card before release-gate evidence is accepted.
- Review at every gate the component touches and after any model version
  change.
