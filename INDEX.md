# Engineering Manual Index

This repository was generated from `source/manual.md`. The source is retained
for audit and recovery. Review `REPORT.md` before operational use.

## Context loading

Load the documents needed for the current task. Keep context focused, but do
not omit a required security control, approval, gate, or dependency simply to
meet a file-count limit.

### For a typical task

1. [Agent entry point](AGENTS.md)
2. The relevant file under [agents/roles/](agents/roles/)
3. The relevant phase README under [workflow/phases/](workflow/phases/)
4. The task card under that phase's `tasks/` directory
5. The relevant skill categories under [skills/](skills/)
6. Applicable gates, standards, checklists, and templates

The [task index](TASKS.md) lists generated task cards.

### Situation-specific references

| Situation | Open |
|---|---|
| Starting or instantiating a task | [Task schema](agents/protocol/01-task-schema.md) |
| Recording evidence | [Evidence standard](core/04-evidence-standard.md) |
| Requesting a handoff | [Handoff protocol](agents/protocol/06-handoff.md) |
| Human approval | [Human approval matrix](agents/protocol/08-human-approval.md) |
| Offensive security work | [Offensive security](workflow/phases/06-security/B-offensive-security.md) and [RoE template](templates/roe.md) |
| Agent tooling, MCP servers, plugins, or external model/tool endpoints | [Agent ecosystem threat model](agents/agent-threat-model.md), [tooling governance](agents/tooling-governance.md), [agent ecosystem checklist](checklists/agent-ecosystem.md), and [human approval matrix](agents/protocol/08-human-approval.md) |
| Agent operating model or escalation | [Operating model](agents/operating-model.md), [permission tiers](agents/permission-tiers.md), [human authorities](agents/human-authorities.md) |
| Gate review | [Gate review procedure](workflow/gates/review-procedure.md), [gate dossier checklist](checklists/gate-dossier.md), relevant file under [workflow/gates/](workflow/gates/) |
| Orchestration or READY computation | [Orchestration runbook](workflow/state-machine/orchestration-runbook.md), [task registry](workflow/task-registry.json), [task_readiness.py](scripts/task_readiness.py) |
| Agent fleet operations | [Agent operations standard](standards/operations/agent-operations.md) |
| Supply chain, SBOM, signing, provenance | [Supply chain standard](standards/cicd/supply-chain.md), [supply-chain checklist](checklists/supply-chain.md) |
| Data protection or external egress | [Data classification](core/03-classifications.md), [data-protection checklist](checklists/data-protection.md) |
| Choosing technology | [Selection procedure](tools/selection-procedure.md) and [landscape](tools/landscape.md) |
| Security finding | [Vulnerability template](templates/vulnerability.md) |
| Incident | [Incident response](standards/operations/incident-response.md) |
| Release | [Release phase](workflow/phases/09-release/README.md) and [release checklist](checklists/release-readiness.md) |
| Querying or refreshing agent memory (Graphify) | [Context ledger](agents/protocol/04-context-ledger.md) and [MEMORY.md](ledger-template/MEMORY.md) |
| Defect or CCR handling | [CCR template](templates/ccr.md), [defect register](ledger-template/DEFECTS.md), [defect handling](standards/testing/defect-handling.md) |
| Test thresholds | [Testing strategy and thresholds](standards/testing/strategy-and-thresholds.md) |
| Ledger initialization | [Ledger template](ledger-template/README.md) and [X-KICKOFF-T03](workflow/kickoff/tasks/X-KICKOFF-T03.md) |
| Definition of done | [Definition of Done](checklists/definition-of-done.md) |
| CI/CD architecture | [Pipeline architecture](standards/cicd/pipeline-architecture.md) |
| Agent capability validation | [Role skill minimums](skills/role-minimums.md), [assessment rubric](skills/assessment-rubric.md), and the Agent Capability Register in [documentation standard](standards/documentation.md) |
| Template coverage | [Template catalog](templates/README.md) |
| Task orchestration | [Task registry](workflow/task-registry.json), [registry doc](workflow/task-registry.md), [dependencies](workflow/state-machine/dependencies.md), [orchestration runbook](workflow/state-machine/orchestration-runbook.md) |
| Repository consistency checks | [check_manual.py](scripts/check_manual.py), [build_task_registry.py](scripts/build_task_registry.py), [generate_derived.py](scripts/generate_derived.py), [task_readiness.py](scripts/task_readiness.py), [scripts README](scripts/README.md) |
| Project tooling (ledger, tasks, gates, init) | [init_project.py](scripts/init_project.py), [new_task.py](scripts/new_task.py), [check_ledger.py](scripts/check_ledger.py), [check_gate.py](scripts/check_gate.py), [ledger README](ledger-template/README.md) |
| Agent skills / runtime packaging | [.devin/skills](.devin/skills/), [agents/runtime/](agents/runtime/README.md), [QUICKSTART.md](QUICKSTART.md) |
| Using EM end-to-end (lifecycle, skills, profiles) | [USAGE.md](USAGE.md) |
| Copy-paste setup prompts (greenfield / mid / near-done) | [PROMPTS.md](PROMPTS.md) |
| Adopting EM into an existing project | [USAGE.md — brownfield](USAGE.md#adopting-mid-project-brownfield), [X-KICKOFF-T05](workflow/kickoff/tasks/X-KICKOFF-T05.md), [adoption-baseline checklist](checklists/adoption-baseline.md), [BASELINE.md template](ledger-template/BASELINE.md) |
| AI/ML work (models, LLM apps, evals) | Skill categories [24](skills/24-ai-ml-engineering.md)–[26](skills/26-ai-security-and-governance.md), [AI/ML Engineer role](agents/roles/ai-ml-engineer.md), [AI/ML standards](standards/ai-ml/model-lifecycle.md), [ml-engineering checklist](checklists/ml-engineering.md), [llm-security checklist](checklists/llm-security.md), [agentic engineering core](core/06-agentic-engineering.md) |
| Process evals | [evals/README.md](evals/README.md), [run_evals.py](scripts/run_evals.py) |
| Enforcement hooks | [tool_guard.py](scripts/hooks/tool_guard.py), [tooling governance](agents/tooling-governance.md#enforcement-hooks) |
| Trivial/small changes | [Fast-track path](agents/protocol/12-fast-track.md) |
| Manual defects found during projects | [PROCESS-FEEDBACK.md](ledger-template/PROCESS-FEEDBACK.md) |
| Second worked example | [Worked example: defect fix](workflow/worked-example-defect-fix.md) |
| Source provenance | [source/README.md](source/README.md), [manifest.json](manifest.json), [REPORT.md](REPORT.md) |
| Manual amendments and governance | [CONTRIBUTING.md](CONTRIBUTING.md), [AMENDMENT-PROCESS.md](AMENDMENT-PROCESS.md), [CHANGELOG.md](CHANGELOG.md) |

## Directory map

| Directory | Purpose |
|---|---|
| `core/` | Non-negotiables, principles, classifications, evidence, document control, agentic engineering principles |
| `workflow/` | SDLC phases, task cards, gates, dependencies, state machine, orchestration, and the task registry |
| `agents/` | Roles, permissions, human authorities, operating model, tooling governance, agent threat model, execution protocol, runtime prompts |
| `skills/` | Competency taxonomy, proficiency levels, assessment rubric, and role minimums |
| `standards/` | Testing, CI/CD, operations, documentation, improvement, supply chain, agent operations |
| `tools/` | Technology and tool selection |
| `templates/` | Reusable evidence, RoE, incident, ADR, CCR, and other templates |
| `checklists/` | Definitions of done and engineering checklists, including agent ecosystem, gate dossier, supply chain, and data protection |
| `ledger-template/` | Starter project state and traceability files |
| `scripts/` | Consistency checks, derived-artifact and registry generators, readiness helper, project ledger tooling, and the tool guard hook |
| `.devin/skills/` | Canonical `em-*` skill sources; `init_project.py --with-skills` installs them into `.agents/skills/` (Codex, Cursor, Cline, OpenCode, Zed, …), `.claude/skills/` (Claude Code), and `.devin/skills/` (Devin), plus a managed `AGENTS.md` block |
| `.github/` | CI workflow for manual checks |
| `source/` | Frozen original generation input and provenance note |
| `XREF.md` | Map of original numbered sections to generated files |

## Original references

The generated files preserve references such as “Part 8” and “§2.3” from the
source manual. They are not automatically rewritten. Use [XREF.md](XREF.md),
the directory map above, or search `source/manual.md`.

## Conflicts

Generated files preserve the source rather than resolving contradictions.
Escalate substantive conflicts to the appropriate human authority. Do not
silently choose whichever rule is more convenient.
