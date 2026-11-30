# Quickstart

Get a project running under the Engineering Manual in under five minutes,
with whichever agentic coding tool you already use.

## 1. Install the agent-facing pieces

From a clone of this repository:

```bash
python3 scripts/init_project.py /path/to/your-project --with-skills
```

This scaffolds the project ledger (`ledger/STATE.md`, `TASKS/`, `GATES/`,
`EVIDENCE/`, `HANDOFFS/`, …) and installs:

| Target | Who uses it |
|---|---|
| `.agents/skills/em-*/` | Codex, Cursor, Cline, OpenCode, Zed, and other Agent-Skills-compatible tools |
| `.claude/skills/em-*/` | Claude Code (tool permissions mapped automatically) |
| `.devin/skills/em-*/` | Devin |
| `AGENTS.md` managed block | Any agent that reads `AGENTS.md` (Codex, Cursor, opencode, …) |
| `.github/copilot-instructions.md`, `GEMINI.md` | GitHub Copilot, Gemini CLI (created only if absent) |

Pick a subset with `--harnesses agents,claude`, skip the instruction files
with `--no-agent-instructions`, or install instructions only with
`--with-agent-instructions`.

### Alternative: skills CLI / plugin

If you don't want to run the installer, the six `em-*` skills are standard
`SKILL.md` files:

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

You should see four READY kickoff tasks (X-KICKOFF-T01..T04) and everything
else BLOCKED.

## 3. Start work

Tell your agent: *"Run the Engineering Manual kickoff"* — or invoke the
`em-kickoff` skill directly. After G0 is approved, `em-sdlc` routes each
task through `em-task`, `em-security`, `em-gate`, or `em-fast-track`.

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
