# Agent Runtime Prompts

One file per agent role, generated content-wise from `agents/roles/README.md`
(the catalogue). These are **system-prompt-ready personas** for orchestrators
that run multiple agents — Claude Code subagents, Devin skills, custom
runtimes, or separate sessions.

Usage:

- Point the spawned agent's system prompt at the matching `<role>.md` file,
  and instruct it to read the referenced manual files at startup (the boot
  sequence in `agents/boot-sequence.md` applies).
- The prompts are deliberately thin: the role card, permission tiers, and
  protocol remain authoritative. If a prompt and a manual file disagree,
  the manual wins — fix the prompt.
- `scripts/check_manual.py` does not validate these files; keep them
  consistent when the role catalogue changes (they are not auto-generated —
  update them in the same change as `agents/roles/README.md`).
