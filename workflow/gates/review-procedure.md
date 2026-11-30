# Gate Review Procedure

> Use for every gate G0–G10. The gate file defines entry, evidence, criteria,
> rejection conditions, remediation, and approval authority; this procedure
> standardizes how the dossier is assembled and decided.

## Dossier contents

- Gate ID, phase/increment, process profile, and entry criteria status.
- Evidence index: EVD IDs, locations, tool/version, commit/artifact refs,
  timestamps, and limitations.
- Criteria checklist: each criterion marked pass/fail/N/A with evidence ref.
- Waivers: reason, compensating control, owner, expiry, approver.
- Open risks, defects, vulnerabilities, and assumptions affecting the decision.
- Human approvals and access grants relevant to the gate.
- Reviewer independence statement.

## Freshness and validity

- Evidence must be current for the commit/artifact under review.
- Stale evidence is regenerated or explicitly marked not usable.
- "Reported, not evidenced" items cannot satisfy a criterion.
- Restricted evidence is referenced by location, not copied into open storage.

## Designing gate criteria

Criteria are designed once per gate and applied uniformly — a gate whose
bar moves per submission is not a gate.

- **Gate on risk, not volume.** Criteria reference severity and
  exploitability/reachability (CVSS class, data classification, blast
  radius), not raw finding counts. "0 Critical/High" beats "≤ N findings."
- **Baseline-diff recurring scans.** For continuously-running checks
  (SAST, SCA, secret scan), the criterion is *no new findings versus the
  recorded baseline digest*, plus a burn-down plan for the baseline
  itself. Legacy debt is tracked, not silently ignored.
- **Every waiver is owned and expires.** Reason, compensating control,
  owner, expiry, approver — an unexpired waiver is a gate failure, and an
  expired one re-blocks automatically.
- **Failures must be actionable.** A rejected criterion names what,
  where, severity, and the expected remediation — "build failed" is not a
  gate outcome.
- **Negative tests where feasible.** Where a control can be tested by
  attempting the bad thing (unsigned artifact deploy, unscoped token,
  cross-tenant read), the gate evidence includes the negative result.

## Decision rules

- PASS requires all required criteria met with current evidence and the named
  approval authority's recorded approval.
- CONDITIONAL PASS is allowed only for non-critical criteria with a documented,
  time-boxed waiver and compensating control.
- Critical security criteria cannot be waived by agents; only the Security
  Authority may waive them, and only per policy.
- REJECT returns work with findings; record remediation owner and next gate.
- ESCALATE when authority is unclear, evidence conflicts, or scope is exceeded.

## After the decision

- Record the decision in `STATE.md`, the gate dossier, and `LOG/`.
- Update RTM/risks/defects as needed.
- Notify downstream owners; blocked tasks remain blocked until the gate clears.
