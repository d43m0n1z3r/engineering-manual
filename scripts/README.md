# Repository scripts

Stdlib-only Python 3 helpers. Two groups: **repository checks** (keep the
manual consistent — run in CI) and **project tooling** (operate on a project
ledger instantiated from `ledger-template/`).

## Repository checks (CI)

- `generate_derived.py` regenerates the derived artifacts — task cards,
  role cards, and `TASKS.md` — from the source tables in the phase READMEs,
  security files, and `agents/roles/README.md`. Run
  `python3 scripts/generate_derived.py`; CI uses `--check` to fail on drift.
  This is the in-repository generator referenced by `REPORT.md`.
- `build_task_registry.py` regenerates
  [`workflow/task-registry.json`](../workflow/task-registry.json) from the
  task cards plus curated orchestration metadata. Run
  `python3 scripts/build_task_registry.py`; CI uses `--check`.
- `check_manual.py` verifies the manifest, generated-artifact counts,
  relative links, task cards and task-table consistency, `§` references
  through `XREF.md`, registry schema/references/cycles, checklist run-on
  items, obvious secret patterns, and skill/runtime-prompt metadata.
  Run `python3 scripts/check_manual.py`.
- `python3 -m unittest discover -s scripts/tests` runs the script tests.

## Project tooling (run against a project, not this repo)

All accept `--project DIR` (a dir with `STATE.md` or `ledger/STATE.md`) or
`--ledger PATH`.

- `init_project.py TARGET [--ledger NAME] [--with-skills] [--harnesses LIST]
  [--profile minimal|standard|full] [--with-graphify]
  [--with-agent-instructions|--no-agent-instructions] [--with-devin-skills]
  [--force]` scaffolds `ledger-template/` into a project, creates `TASKS/`
  and `GATES/`, appends `.gitignore` entries for `RESTRICTED/` and
  `graphify-out/`, and optionally installs agent-facing entry points:
  the `em-*` skills into per-harness skill directories (`.agents/skills/`
  for Codex/Cursor/Cline/OpenCode/Zed and other Agent-Skills-compatible
  tools, `.claude/skills/` for Claude Code, `.devin/skills/` for Devin —
  `--harnesses` selects a subset, default `all`) with paths substituted and
  frontmatter adapted per harness, plus a managed `em` block in the project
  `AGENTS.md` and pointer files for Copilot (`.github/copilot-instructions.md`)
  and Gemini CLI (`GEMINI.md`). `--with-devin-skills` remains as a
  devin-only alias. `--profile` filters which approved `contrib/skills/`
  entries install (minimal = em-* only); `--with-graphify` installs the
  graphify git hooks when the CLI is present.
- `skill_registry.py validate` checks `contrib/skills/registry.json` and
  every vendored skill (frontmatter spec, vetting record, pinned SHA).
  `install PROJECT --profile P` copies approved contrib skills into a
  project's harness dirs; `sync-check [NAME]` reports upstream drift vs
  the pinned SHA. See `contrib/skills/UPDATING.md`.
- `task_readiness.py --project DIR` computes READY tasks from the project's
  `STATE.md` plus `workflow/task-registry.json`. Explicit
  `--verified/--claimed/--approved-gates` flags still work and merge with
  ledger state. Deterministic scheduling support — not a replacement for
  ledger state or human approvals.
- `run_evals.py [-v]` runs the deterministic process-conformance evals
  (fresh ledger validity, readiness gating, evidence requirements, gate
  dossiers, task schema, multi-harness skill installs, AGENTS.md upsert,
  tool guard) against throwaway projects. See `evals/README.md`.
- `new_task.py <TASK-ID> --project DIR` instantiates the mandatory 14-field
  schema into `<ledger>/TASKS/<TASK-ID>.yaml`, prefilling registry-derived
  facts and marking project-specific fields `<FILL: ...>`.
  `--list-ready` prints currently READY tasks.
- `check_ledger.py PROJECT` validates a ledger: required files/dirs, status
  vocabularies, evidence references on VERIFIED/DONE/IN_REVIEW tasks,
  approver/date on approved gates, and EVD-ID resolution (warnings only
  unless `--strict`).
- `check_gate.py <GATE-ID> --dossier FILE` structurally checks a gate dossier
  against `workflow/gates/review-procedure.md` requirements. It cannot
  verify evidence truthfulness — independent review still applies.

## Enforcement hook

- `hooks/tool_guard.py [--format generic|claude]` is a pre-tool-use guard
  (NN-03/NN-04): reads a JSON hook payload on stdin and emits
  `{"decision": "block"|"allow"}` (generic) or the Claude Code
  `hookSpecificOutput.permissionDecision` shape (`--format claude`, also via
  `TOOL_GUARD_FORMAT`) for secret material, destructive commands, and writes
  to restricted/credential paths. See `agents/tooling-governance.md` for
  wiring examples.

## Derived artifacts

Task cards are derived from the phase task tables, role cards from
`agents/roles/README.md`, runtime prompts in `agents/runtime/` are thin
packaging of the role catalogue (update them with catalogue changes), and
`XREF.md`/`manifest.json` come from `source/manual.md`. Regenerate with
`generate_derived.py` and `build_task_registry.py`; `workflow/task-registry.json`
is the only derived artifact with orchestration metadata curated in-repo.
