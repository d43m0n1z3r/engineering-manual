# Prompt Cookbook

Copy-paste prompts for setting up and running the Engineering Manual with
your AI agent. Each scenario assumes the agent can read files and run shell
commands. Replace `<project>` with your project path and `<manual>` with
the engineering-manual checkout path if it isn't the working directory.

The three scenarios differ only in **where the project is in its life** —
the manual, skills, ledger, and gates are the same.

> **Shortcut:** on skill-capable agents, invoke the `em-setup` skill
> (*"set up the Engineering Manual for this project"*) — it detects the
> lifecycle stage and runs the right installer flags for you, then hands
> off to `em-kickoff`. The explicit prompts below remain useful for
> non-skill harnesses and when you want to control each step.

---

## Scenario A — New / greenfield project

```text
Set up this project under the Engineering Manual.

1. Run: python3 <manual>/scripts/init_project.py <project> \
     --with-skills --profile standard --with-graphify
   (drop --with-graphify if this is a small repo)
2. Verify: python3 <manual>/scripts/check_ledger.py <project>
3. Run the kickoff: invoke the em-kickoff skill (or follow
   <manual>/workflow/kickoff/README.md) — charter, authorities, access
   register, ledger, security-testing baseline.
4. X-KICKOFF-T05 applies too: record a greenfield N/A justification in
   ledger/BASELINE.md.
5. Assemble the G0 dossier and stop for my approval — do not proceed
   past G0 without it.
```

**What to expect:** `ledger/` scaffolded, skills in `.devin/`, `.claude/`,
`.agents/` skill dirs, managed `AGENTS.md` block, `BASELINE.md` marked
greenfield, G0 dossier awaiting your signature.

---

## Scenario B — Mid-project adoption (code exists, work continues)

```text
Adopt the Engineering Manual into this existing project.

1. Run: python3 <manual>/scripts/init_project.py <project> \
     --with-skills --profile standard --adopt
2. This is brownfield: run X-KICKOFF-T05 — complete ledger/BASELINE.md,
   inventory the existing system, run checklists/adoption-baseline.md
   against it, and record inherited decisions/assumptions/risks.
3. Mark pre-adoption work INHERITED — do not fabricate evidence for it.
   Seed RTM.md rows as 'inherited — see baseline dossier'.
4. Charter scope covers the remaining work; get my approval at G0.
5. From G0 forward, run normal EM task flow (em-task, em-sdlc).
```

**What to expect:** `BASELINE.md` filled with real inventory, adoption
checklist results as evidence, inherited items marked — not verified.
No offensive security testing until a signed RoE exists.

---

## Scenario C — Almost done (need governance retroactively)

```text
We're near release. Apply Engineering Manual governance to what's left.

1. Run: python3 <manual>/scripts/init_project.py <project> \
     --with-skills --profile standard --adopt
2. Run X-KICKOFF-T05 as a lightweight baseline — inventory and inherited
   risks only; skip deep checklist sections that can't produce evidence.
3. Produce real evidence for the remaining gates:
   - em-code-review over the release diff → feeds release review
   - checklists/release-readiness.md → release gate evidence
   - checklists/supply-chain.md + em-supply-chain → artifact/signing checks
   - checklists/api-security.md + llm-security.md if applicable
   - workflow/phases/06-security/C-defensive-security.md IR plan task
     (P06-T12) if no incident plan exists yet
4. Earlier gates stay NOT_STARTED unless I approve a time-boxed waiver —
   do not self-approve or backfill evidence.
5. Assemble the release gate dossier (em-gate) for my approval.
```

**What to expect:** a release dossier backed by *actual* review/test
evidence produced now, honest NOT_STARTED/waived status on earlier gates,
and an IR plan if one was missing.

---

## Scenario D — Day-to-day usage (after setup)

```text
Continue work under the Engineering Manual.

- Check readiness: python3 <manual>/scripts/task_readiness.py --project <project>
- Start a task: invoke em-task with the task ID, or run
  python3 <manual>/scripts/new_task.py <TASK-ID> --project <project>
- Security work: em-security (RoE-gated for offensive testing)
- Code review: em-code-review (contrib differential-review assists)
- Release/incident: em-gate for dossiers, em-incident-response for live incidents
- Validate before claiming done: python3 <manual>/scripts/check_ledger.py <project>
```

---

## Scenario E — Updating skills mid-project

```text
Refresh this project's EM skills.

1. Check upstream drift (manual side):
   python3 <manual>/scripts/skill_registry.py sync-check
2. Re-install into the project (idempotent — updates skill dirs and the
   AGENTS.md routing bullet in place):
   python3 <manual>/scripts/init_project.py <project> --with-skills \
       --harnesses <same set> --profile <same profile>
3. Review the diff of changed skill files before accepting — skill updates
   are supply-chain events.
```

---

## Tips

- **Be specific about lifecycle stage.** "Set up EM" alone defaults to
  greenfield assumptions; say "existing project" or "near release" to get
  the right path.
- **Never ask the agent to mark work VERIFIED/DONE without evidence** —
  the manual forbids it and `check_ledger.py` will catch it.
- **Gates need you.** Agents assemble dossiers; humans approve. Expect the
  agent to stop at G0/G-gate boundaries.
- **Profile choice:** `minimal` for solo/small projects, `standard` for
  most, `full` when you want every approved contrib skill.
