# X-KICKOFF-T05 — Establish adoption baseline (brownfield projects)

> Generated from [workflow/kickoff/README.md](../README.md). This card is a derived
> view of the original task table, not a substitute for the phase guidance.

## Source task and objective

Establish adoption baseline (brownfield projects)

## Execution instructions

Determine whether the project already contains implementation (code, deployed environments, live users). If greenfield, record an N/A justification in `ledger/BASELINE.md` and stop. If brownfield: inventory the repository, environments, deployment state, and current release; record inherited decisions in `DECISIONS/`, assumptions in `ASSUMPTIONS.md`, and risks in `RISKS.md`; run `checklists/adoption-baseline.md` against the existing system and file results as baseline evidence; seed `RTM.md` rows for existing functionality marked `inherited — see baseline dossier`. Never fabricate evidence for pre-adoption work; inherited items stay INHERITED until producible-now evidence exists. No offensive testing until the RoE from T04 exists.

## Expected outputs

Baseline Dossier (`ledger/BASELINE.md`), adoption-baseline checklist results

## Validation

Every inherited item is marked INHERITED with a source note; no pre-adoption work claims VERIFIED without evidence produced after adoption; checklist Fail items are logged as risks or defects.

## Required context and task instantiation

1. Read the [phase or kickoff overview](../README.md) and the
   [source section](../README.md). The source section may contain
   additional requirements, including authorization prerequisites.
2. Instantiate all 14 task fields using the
   [task execution schema](../../../agents/protocol/01-task-schema.md). Specify project-specific
   preconditions, inputs, skills, security considerations, failure handling,
   completion conditions, and transition. Do not invent missing facts.
3. Record validation using the
   [evidence standard](../../../core/04-evidence-standard.md).
4. Request independent review before marking this task verified.

## Source table headings

- Task column: Task
- Execution column: Execution
- Output column: Output
- Validation column: Validation
