---
name: em-gate
description: Assemble and validate a gate dossier (G0–G10) per the manual's review procedure — evidence index, criteria, waivers, approvals
argument-hint: "<gate-id, e.g. G4>"
allowed-tools:
  - read
  - grep
  - glob
  - exec
  - edit
---

Run a gate review under the Engineering Manual.

Setup tokens: `{MANUAL}` = Engineering Manual root (`.` inside the manual
repo), `{LEDGER}` = project ledger directory. If `{MANUAL}`/`{LEDGER}` appear literally, this copy was installed without token substitution (e.g. via `npx skills add` or a plugin). Locate the Engineering Manual checkout (a directory containing `manifest.json` and `AGENTS.md`), or run `python3 <manual>/scripts/init_project.py <project> --with-skills` to install substituted copies, then restart the skill.

1. Read `{MANUAL}/workflow/gates/<ID>.md` (entry, required evidence,
   acceptance criteria, rejection conditions, approval authority),
   `{MANUAL}/workflow/gates/review-procedure.md`, and
   `{MANUAL}/checklists/gate-dossier.md`.
2. Verify entry criteria from `{LEDGER}/STATE.md` — do not submit a dossier
   for a gate whose entry conditions are unmet.
3. Assemble the dossier per `{MANUAL}/templates/gate-dossier.md` into
   `{LEDGER}/GATES/<ID>.md`: gate ID and increment, evidence index (EVD IDs,
   tool/version, commit refs, timestamps, limitations), criteria checklist
   with pass/fail/N/A + evidence refs, waivers (reason, compensating
   control, owner, expiry, approver), open risks/defects/vulns/assumptions,
   human approvals, and a reviewer-independence statement.
4. Check freshness: evidence must match the commit/artifact under review;
   stale evidence is regenerated or marked unusable; "reported, not
   evidenced" cannot satisfy a criterion.
5. Run `python3 {MANUAL}/scripts/check_gate.py <ID> --dossier
   {LEDGER}/GATES/<ID>.md` and `python3 {MANUAL}/scripts/check_ledger.py .`.
6. Submit to the named approval authority — agents cannot approve gates.
   Record the decision in STATE.md, the dossier, and LOG/; CONDITIONAL
   PASS requires a documented time-boxed waiver; ★ security criteria can
   only be waived by the Security Authority.
