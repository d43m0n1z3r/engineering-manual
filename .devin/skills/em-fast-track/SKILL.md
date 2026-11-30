---
name: em-fast-track
description: Trivial/small-change fast path under the Engineering Manual — minimal ceremony while preserving evidence, security, and traceability
argument-hint: "<change description>"
allowed-tools:
  - read
  - grep
  - glob
  - exec
  - edit
---

Handle a small or trivial change under the Engineering Manual without
skipping its invariants.

Setup tokens: `{MANUAL}` = Engineering Manual root (`.` inside the manual
repo), `{LEDGER}` = project ledger directory. If `{MANUAL}`/`{LEDGER}` appear literally, this copy was installed without token substitution (e.g. via `npx skills add` or a plugin). Locate the Engineering Manual checkout (a directory containing `manifest.json` and `AGENTS.md`), or run `python3 <manual>/scripts/init_project.py <project> --with-skills` to install substituted copies, then restart the skill.

1. First read `{MANUAL}/agents/protocol/12-fast-track.md` and confirm the
   change qualifies (docs/typo fixes, comment-only edits, small config
   changes within existing patterns, dependency patch bumps). If it touches
   auth, crypto, data models, contracts, CI permissions, or production
   behavior — it is NOT fast-track; use `em-task` instead.
2. Record a one-line entry in `{LEDGER}/LOG/` and, for anything user-visible,
   a row in `{LEDGER}/RTM.md` or a note in STATE.md. Fast-track does not
   mean untracked.
3. Still run the relevant checks: build/test/lint for code, the matching
   checklist for docs. Evidence is still required — a fast-track change is
   verified by its check output, not by assertion (NN-01, NN-06).
4. Gates are not waived by fast-track: if the change feeds a gate (e.g.,
   release notes, changelog), attach the evidence to that gate's dossier.
   Only the gate's approval authority can waive anything (NN-05).
5. If review finds the change was misclassified, reopen it as a full task
   (`em-task`) and record the misclassification in
   `{LEDGER}/PROCESS-FEEDBACK.md`.
