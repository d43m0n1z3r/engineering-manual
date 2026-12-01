---
name: em-security
description: Phase 06 security engineering and validation — threat model, authZ matrix, abuse cases, ASVS mapping, RoE-governed offensive testing (G7). Covers adversarial/LLM security per checklists/llm-security.md; for model quality, evals, and lifecycle use em-aiml.
argument-hint: "<security task or assessment scope>"
allowed-tools:
  - read
  - grep
  - glob
  - exec
  - edit
---

Run security work under the Engineering Manual (phase 06 and embedded
security tasks in other phases).

Setup tokens: `{MANUAL}` = Engineering Manual root (`.` inside the manual
repo), `{LEDGER}` = project ledger directory. If `{MANUAL}`/`{LEDGER}` appear literally, this copy was installed without token substitution (e.g. via `npx skills add` or a plugin). Locate the Engineering Manual checkout (a directory containing `manifest.json` and `AGENTS.md`), or run `python3 <manual>/scripts/init_project.py <project> --with-skills` to install substituted copies, then restart the skill.

1. Read `{MANUAL}/AGENTS.md`, `{MANUAL}/workflow/phases/06-security/README.md`
   and the A–E companion files, the relevant task cards `P06-T01..T13`, and
   `{LEDGER}/STATE.md`. Security tasks also appear inside phases 01–05, 07,
   08 — check the task's `gate_required`/`human_approval` in
   `{MANUAL}/workflow/task-registry.json`.
2. Authorization gate: active offensive testing (scanning, exploitation,
   credential attacks) requires a signed Rules of Engagement
   (`{MANUAL}/templates/roe.md`) naming scope, targets, window, permitted
   techniques, and stop conditions, plus recorded human approval. Without
   both, only passive/read-only review of the project's own code is
   permitted (NN-02). When in doubt, treat the target as out of scope.
3. Use the role cards `{MANUAL}/agents/roles/security-engineer.md` and
   `{MANUAL}/agents/roles/penetration-tester.md`; exploitation steps
   additionally need per-finding human approval.
4. Follow `{MANUAL}/standards/testing/security-validation-methods.md`,
   `{MANUAL}/checklists/security-validation.md`, and the data-protection /
   supply-chain checklists where applicable.
5. Record findings via `{MANUAL}/templates/vulnerability.md` into
   `{LEDGER}/RESTRICTED/VULNS.md` (restricted storage) or the approved
   vulnerability register; never paste sensitive PoC data into open files.
6. Evidence per `{MANUAL}/core/04-evidence-standard.md`; stop conditions in
   the RoE are absolute — on any out-of-scope response or unexpected data,
   STOP and notify the Security Authority.
