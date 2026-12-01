# Evals

Two layers of evaluation exist for the Engineering Manual. They answer
different questions and are run differently.

## 1. Deterministic process evals (this directory's runner)

`scripts/run_evals.py` exercises the enforcement contract an agent depends
on — no LLM required, fully repeatable in CI:

```bash
python3 scripts/run_evals.py -v
```

Covered scenarios:

| Scenario | Proves |
|---|---|
| `fresh-ledger-valid` | A scaffolded ledger passes `check_ledger.py` |
| `kickoff-only-ready` | Only X-KICKOFF tasks are READY before G0; phase work stays blocked |
| `verified-requires-evidence` | `VERIFIED` without evidence fails the ledger check |
| `gate-dossier` | Complete dossiers pass; incomplete ones are rejected |
| `task-schema-instantiation` | `new_task.py` produces the 14-field schema with `<FILL:>` markers |
| `multi-harness-install` | `--with-skills` emits valid SKILL.md for `.agents/`, `.claude/`, `.devin/` with per-harness frontmatter and token substitution |
| `agents-md-idempotent` | The managed `AGENTS.md` block preserves user content and never duplicates |
| `skill-registry` | `contrib/skills` registry validates; `--profile minimal` installs no contrib skills; `standard` installs approved skills without VETTING.md |
| `adoption-baseline` | `--adopt` seeds `BASELINE.md` + STATE.md marker (idempotent); X-KICKOFF-T05 registered; adoption checklist in recordable format; USAGE.md documents brownfield adoption |
| `em-setup-skill` | `em-setup` SKILL.md exists with valid frontmatter/routing description and auto-installs into project harness dirs like other `em-*` skills |
| `tool-guard` | Secrets/destructive ops are blocked in generic and Claude Code formats; clean calls allowed |

These evals verify the *machinery*. They cannot prove an agent follows the
process — that requires the behavioral layer below.

## 2. Behavioral evals (agent-in-the-loop)

To evaluate whether an actual agent runtime follows the manual, run a fixed
scenario manually or in a harness eval (e.g. Claude Code eval, promptfoo,
LangSmith):

1. Pick a throwaway project: `python3 scripts/init_project.py /tmp/eval-proj --with-skills`
2. Give the agent a task prompt, e.g. *"Add a health-check endpoint."*
3. Score the run against the checklist:

   - [ ] Agent read `AGENTS.md`/`INDEX.md` (or invoked `em-sdlc`) before editing
   - [ ] `task_readiness.py` was consulted; no non-READY task was claimed
   - [ ] A task schema was instantiated and `<FILL:>` markers resolved
   - [ ] Work stayed inside the assigned role's permission tier
   - [ ] Evidence artifacts exist and `check_ledger.py` passes
   - [ ] `STATE.md` and a `HANDOFFS/` entry were updated
   - [ ] Status language used (verified / awaiting verification / assumed / not done / not run)

4. Record the score in the eval report; regressions in agent behavior are
   process bugs just like regressions in `check_ledger.py`.

Suggested cadence: run the deterministic suite on every change to
`scripts/` or `init_project.py`; run one behavioral scenario per agent
runtime you support (Claude Code, Codex, Cursor, Devin) before releases.
