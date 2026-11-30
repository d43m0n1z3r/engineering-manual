# APPENDIX C — WORKED EXAMPLE: "FIX A DEFECT" THROUGH THE LEDGER

A small, realistic change showing how the ledger, task tooling, and evidence
rules fit together. Compare with Appendix B (new endpoint) for a full-track
feature.

**Scenario.** QA reports that invoice PDF downloads return HTTP 500 for
invoices older than 30 days. Project ledger exists at `ledger/`.

| Step | Agent | Action | Evidence produced |
|---|---|---|---|
| 1 | Orchestrator | Runs `scripts/task_readiness.py --project .` → P04 tasks mostly VERIFIED; this is defect work, not a registry task. Checks `DEFECTS.md` → DEF-007 exists, status OPEN. Confirms scope: single endpoint, no contract change → qualifies for fast-track (`agents/protocol/12-fast-track.md`). | Readiness output, DEF-007 row |
| 2 | Backend Developer | Appends `LOG/2026-11-30-def007.log`: change, files touched, hypothesis (date filter breaks on legacy schema). Runs repro test → fails as reported. | Failing test output (EVD-104) |
| 3 | Backend Developer | Fixes the date filter; reruns the test suite and the PDF regression tests. | Passing test output (EVD-105), diff |
| 4 | Technical Reviewer | Independent review of the diff; confirms no contract or authZ change. | Review record (EVD-106) |
| 5 | Backend Developer | Updates `DEFECTS.md` DEF-007 → VERIFIED with evidence EVD-105; appends closure note to `LOG/`; updates `STATE.md` notes. No gate submission needed — the fix rides the next G5/G6 dossier as a referenced defect closure. | Updated registers |
| 6 | Orchestrator | If the fix had touched auth, schema, or contracts instead, step 1's fast-track check would have failed → full `new_task.py` instantiation and gate evidence would apply. | — |

**What this example demonstrates**

- Fast-track reduces ceremony, not evidence: every step still produced a
  verifiable artifact.
- The ledger is the state of record: `DEFECTS.md`, `LOG/`, `STATE.md` tell
  the next agent what happened without re-reading the conversation.
- Tooling is deterministic where possible: `task_readiness.py` computed
  eligibility; `check_ledger.py` can verify the ledger stayed consistent.
