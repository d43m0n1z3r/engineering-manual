---
name: em-setup
description: Bootstrap the Engineering Manual into a project — detect greenfield vs brownfield, run init_project.py with the right flags, then hand off to em-kickoff. Use when asked to "set up", "install", or "adopt" the Engineering Manual.
argument-hint: "[project path] [--profile minimal|standard|full] [--with-graphify]"
allowed-tools:
  - read
  - grep
  - glob
  - exec
---

Bootstrap the Engineering Manual into a project. This skill wraps
`scripts/init_project.py` — it decides *when* to call it and with which
flags; the installer does the actual scaffolding.

Setup tokens: `{MANUAL}` = Engineering Manual root (`.` inside the manual
repo), `{LEDGER}` = ledger directory to create (default `ledger`). If
`{MANUAL}`/`{LEDGER}` appear literally, this copy was installed without
token substitution (e.g. via `npx skills add` or a plugin). Locate the
Engineering Manual checkout (a directory containing `manifest.json` and
`AGENTS.md`), then restart this skill.

## Procedure

1. **Resolve the project path** — the argument, the current directory, or
   ask the user. Do not guess.
2. **Detect lifecycle state:**
   - Ledger exists (`<project>/ledger/STATE.md` or the configured ledger
     dir): **refresh mode** — skip to step 5.
   - No ledger, but implementation signals exist (source dirs, package
     manifests, CI configs, non-trivial git history, deployed
     environments): **brownfield** — use `--adopt`.
   - Otherwise: **greenfield**.
   When signals are ambiguous, ask the user — do not assume.
3. **Choose the profile** — `minimal` (em-* skills only), `standard`
   (em-* + approved contrib skills), or `full`. Default `standard`; ask
   if the user has not said. Pass `--with-graphify` only if the user asks
   for it or the repo is large/legacy — never default it on.
4. **Run the installer:**

   ```bash
   python3 {MANUAL}/scripts/init_project.py <project> --with-skills \
       --profile <profile> [--adopt] [--with-graphify]
   ```

   For brownfield projects `--adopt` marks `STATE.md` for X-KICKOFF-T05
   and seeds `ledger/BASELINE.md`. Do not pass `--force` unless the user
   explicitly asks to overwrite an existing ledger.
5. **Refresh mode** (ledger already present): verify with
   `python3 {MANUAL}/scripts/check_ledger.py <project>` and
   `python3 {MANUAL}/scripts/task_readiness.py --project <project>`. If
   skills need updating, re-run the installer with the same `--profile`
   and `--harnesses` — it is idempotent and updates the `AGENTS.md`
   routing bullet in place. Review changed skill files before accepting;
   skill updates are supply-chain events.
6. **Hand off** — tell the user to invoke `em-kickoff` (or run
   `{MANUAL}/workflow/kickoff/README.md` tasks). For brownfield, the
   adoption baseline (X-KICKOFF-T05 + `checklists/adoption-baseline.md`)
   comes first.

## Hard rules

- **Stop at G0.** This skill ends at kickoff readiness — gate approval is
  a human decision. Never self-approve a gate or mark work VERIFIED.
- **No fabricated evidence.** Pre-adoption work stays INHERITED; gaps are
  logged as risks, never backfilled.
- **RoE unchanged.** No offensive security testing until X-KICKOFF-T04
  and a signed RoE exist — `--adopt` does not lower this.
- **Least privilege.** This skill only reads, searches, and executes the
  installer; it does not edit project files directly.
