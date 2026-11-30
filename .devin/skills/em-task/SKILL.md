---
name: em-task
description: Execute a single Engineering Manual task card end-to-end — schema instantiation, execution, validation, evidence, handoff
argument-hint: "<task-id, e.g. P04-T04>"
allowed-tools:
  - read
  - grep
  - glob
  - exec
  - edit
---

Execute one task card under the Engineering Manual.

Setup tokens: `{MANUAL}` = Engineering Manual root (`.` inside the manual
repo), `{LEDGER}` = project ledger directory. If `{MANUAL}`/`{LEDGER}` appear literally, this copy was installed without token substitution (e.g. via `npx skills add` or a plugin). Locate the Engineering Manual checkout (a directory containing `manifest.json` and `AGENTS.md`), or run `python3 <manual>/scripts/init_project.py <project> --with-skills` to install substituted copies, then restart the skill.

1. Read `{MANUAL}/AGENTS.md`, `{LEDGER}/STATE.md`, and the task card at
   `{MANUAL}/workflow/**/tasks/<ID>.md` plus its linked phase README and
   source section. If the task is not READY per
   `python3 {MANUAL}/scripts/task_readiness.py --project .`, stop and report
   the missing dependencies/gates instead of proceeding.
2. Instantiate the task:
   `python3 {MANUAL}/scripts/new_task.py <ID> --project .` then fill every
   `<FILL: ...>` marker in `{LEDGER}/TASKS/<ID>.yaml` with project-specific
   facts. Do not invent missing facts — escalate blocking questions to the
   human authority and record them in `{LEDGER}/ASSUMPTIONS.md` if accepted.
3. Claim the task in `{LEDGER}/STATE.md` (status IN_PROGRESS, owner = your
   role) and append to `{LEDGER}/LOG/`.
4. Execute per the card's execution instructions and the phase README,
   respecting `{MANUAL}/agents/permission-tiers.md` and the role card
   `{MANUAL}/agents/roles/<role>.md`. Load the skill categories listed in
   `{MANUAL}/workflow/task-registry.json` for the task.
5. Validate against the card's validation criteria and the phase
   acceptance criteria. Record evidence per
   `{MANUAL}/core/04-evidence-standard.md` (EVD-### IDs under
   `{LEDGER}/EVIDENCE/` or restricted storage); run
   `python3 {MANUAL}/scripts/check_ledger.py .` before claiming completion.
6. Request independent review — a different agent instance/role than the
   author. Only after review, set status VERIFIED/DONE with the evidence
   reference, update RTM/risks/defects as needed, and write
   `{LEDGER}/HANDOFFS/<ID>.md`.
7. If execution reveals a manual defect (ambiguity, contradiction, stale
   reference), record it in `{LEDGER}/PROCESS-FEEDBACK.md` — do not silently
   work around it.
