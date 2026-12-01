# Quickstart

Get a project running under the Engineering Manual in under five minutes,
with whichever agentic coding tool you already use.

## 1. Install the agent-facing pieces

From a clone of this repository:

```bash
python3 scripts/init_project.py /path/to/your-project --with-skills --profile standard
```

This scaffolds the project ledger (`ledger/STATE.md`, `TASKS/`, `GATES/`,
`EVIDENCE/`, `HANDOFFS/`, …) and installs:

| Target | Who uses it |
|---|---|
| `.agents/skills/em-*/` + contrib | Codex, Cursor, Cline, OpenCode, Zed, and other Agent-Skills-compatible tools |
| `.claude/skills/em-*/` + contrib | Claude Code (tool permissions mapped automatically) |
| `.devin/skills/em-*/` + contrib | Devin |
| `AGENTS.md` managed block | Any agent that reads `AGENTS.md` (Codex, Cursor, opencode, …) — includes the `em-*` vs contrib routing rule |
| `.github/copilot-instructions.md`, `GEMINI.md` | GitHub Copilot, Gemini CLI (created only if absent) |

`--profile minimal` installs only the `em-*` skills; `standard`/`full` also
install the vetted contrib skills from `contrib/skills/`. Add
`--with-graphify` to install knowledge-graph git hooks (opt-in — see
[USAGE.md](USAGE.md#graphify-optional)). For the full lifecycle and how the
two skill tiers interact, read [USAGE.md](USAGE.md).

Pick a subset with `--harnesses agents,claude`, skip the instruction files
with `--no-agent-instructions`, or install instructions only with
`--with-agent-instructions`.

### Alternative: em-setup skill / skills CLI / plugin

On skill-capable agents, the `em-setup` skill bootstraps a project in one
invocation — it detects greenfield vs. brownfield, picks flags
(`--adopt`, `--profile`, `--with-graphify`), runs `init_project.py`, and
hands off to `em-kickoff`. Invoke it with *"set up the Engineering Manual
for this project."*

If you don't want to run the installer manually, the `em-*` skills are
standard `SKILL.md` files:

```bash
npx skills add <owner>/engineering-manual          # browse and pick
npx skills add <owner>/engineering-manual -a claude-code -g   # global, one agent
```

Or add this repo as a Claude Code marketplace:
`/plugin marketplace add <owner>/engineering-manual` then install the
`engineering-manual` plugin. Skills installed this way keep literal
`{MANUAL}`/`{LEDGER}` tokens — the skill text explains how to resolve them,
but `init_project.py` remains the recommended path because it substitutes
real paths.

## 2. Verify the install

```bash
python3 scripts/check_ledger.py /path/to/your-project
python3 scripts/task_readiness.py --project /path/to/your-project
```

You should see five READY kickoff tasks (X-KICKOFF-T01..T05) and everything
else BLOCKED. Adopting into an existing project? Add `--adopt` and see
[USAGE.md — brownfield](USAGE.md#adopting-mid-project-brownfield).

## 3. Start work

Tell your agent: *"Run the Engineering Manual kickoff"* — or invoke the
`em-kickoff` skill directly. After G0 is approved, `em-sdlc` routes each
task through `em-task`, `em-security`, `em-gate`, `em-code-review`,
`em-supply-chain`, or `em-fast-track`; contrib skills (when installed) add
domain depth under the `em-*` precedence rule. See [USAGE.md](USAGE.md) for
the full loop.

For trivial changes use `em-fast-track`; for gate reviews use `em-gate`.

## 4. Enforce the guardrails (optional but recommended)

`scripts/hooks/tool_guard.py` blocks secrets and destructive operations.
It understands Devin's hook payload and Claude Code's PreToolUse format:

```json
// .claude/settings.json (project)
{
  "hooks": {
    "PreToolUse": [{
      "matcher": "Write|Edit|Bash",
      "hooks": [{
        "type": "command",
        "command": "python3 /path/to/engineering-manual/scripts/hooks/tool_guard.py --format claude"
      }]
    }]
  }
}
```

## Scale down

The full ceremony (108 task cards, 11 gates) is for real programs. For a
solo project or prototype, `em-fast-track` plus the `AGENTS.md` block gives
you the invariants — evidence, no secrets, status honesty — without the
gate dossiers.
