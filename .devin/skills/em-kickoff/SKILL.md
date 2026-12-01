---
name: em-kickoff
description: Run the X-KICKOFF pre-phase (G0) — charter, authorities, access register, ledger init, security-testing baseline
argument-hint: "[project name or increment]"
allowed-tools:
  - read
  - grep
  - glob
  - exec
  - edit
---

Execute the X-KICKOFF pre-phase per the Engineering Manual.

Setup tokens: `{MANUAL}` = Engineering Manual root (`.` inside the manual
repo), `{LEDGER}` = ledger directory to create (default `ledger`). If `{MANUAL}`/`{LEDGER}` appear literally, this copy was installed without token substitution (e.g. via `npx skills add` or a plugin). Locate the Engineering Manual checkout (a directory containing `manifest.json` and `AGENTS.md`), or run `python3 <manual>/scripts/init_project.py <project> --with-skills` to install substituted copies, then restart the skill.

1. Read `{MANUAL}/AGENTS.md`, `{MANUAL}/workflow/kickoff/README.md`,
   `{MANUAL}/workflow/gates/G0.md`, and the kickoff task cards
   `X-KICKOFF-T01..T05` under `{MANUAL}/workflow/kickoff/tasks/`.
2. Initialize the project ledger:
   `python3 {MANUAL}/scripts/init_project.py . --ledger {LEDGER}`
   (add `--with-skills` to install the `em-*` skills for detected agent
   harnesses, plus the `AGENTS.md` governance block; add `--adopt` when the
   project already contains implementation). Verify with
   `python3 {MANUAL}/scripts/check_ledger.py .`.
3. Instantiate each kickoff task with `new_task.py` and the 14-field schema
   (`{MANUAL}/agents/protocol/01-task-schema.md`).
4. **Adoption check (X-KICKOFF-T05):** if the project already contains
   implementation — code, deployed environments, live users — run the
   adoption baseline before other kickoff work: complete
   `{LEDGER}/BASELINE.md`, run `{MANUAL}/checklists/adoption-baseline.md`
   against the existing system, mark inherited items INHERITED, and never
   fabricate pre-adoption evidence. Greenfield projects record the N/A
   justification in `BASELINE.md` and move on.
4. Populate the charter, authority register (sponsor, product owner,
   Engineering Authority, Security Authority, data owner), access register,
   and the security-testing authorization baseline. Default: no active
   offensive testing until a signed RoE exists
   (`{MANUAL}/templates/roe.md`, `{MANUAL}/workflow/phases/06-security/B-offensive-security.md`).
5. If the project uses Graphify, build `graphify-out/` and record it in
   `{LEDGER}/MEMORY.md`.
6. Assemble the G0 dossier per `{MANUAL}/templates/gate-dossier.md`, run
   `python3 {MANUAL}/scripts/check_gate.py G0 --dossier <file>`, and update
   STATE.md. G0 requires human signatures — agents cannot self-approve.
