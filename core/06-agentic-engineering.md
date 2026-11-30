# 2.5 Agentic Engineering Principles

> Principles for building and operating software *with* AI agents and for
> software *that uses* AI models. These extend NN-01..NN-10; they do not
> replace them. Enforcement details live in
> [agents/agent-threat-model.md](../agents/agent-threat-model.md),
> [agents/tooling-governance.md](../agents/tooling-governance.md),
> [agents/protocol/](../agents/protocol/),
> [standards/operations/agent-operations.md](../standards/operations/agent-operations.md),
> [evals/README.md](../evals/README.md), and the
> [agent-ecosystem](../checklists/agent-ecosystem.md) /
> [LLM security](../checklists/llm-security.md) checklists.

## AE-01 — Models and model infrastructure are dependencies

LLM endpoints, embedding models, vector stores, agent runtimes, and skill/
plugin packages change behavior without a code diff. Treat them like any
other dependency: pin versions where the platform allows, record the
provider/model/version in evidence, and re-evaluate on change — a silent
model upgrade is a supply-chain event, not a config tweak.

## AE-02 — Evals gate agent-facing behavior

Agentic features (skills, prompts, tool use, RAG) require evaluation before
release and after material change: deterministic evals for the machinery
(`scripts/run_evals.py` class) and behavioral evals for the agent
(`evals/README.md` §2). An agent feature without an eval plan is not
release-ready — "it seemed to work in chat" is not evidence (NN-01, NN-06).

## AE-03 — Context is a ledger artifact, not a chat buffer

An agent's working state must be reconstructible from the project ledger:
`STATE.md`, task schemas, handoffs, RTM, and evidence records. If the work
cannot survive context loss, it is not done. Handoffs are written for a
receiver with zero context — no references to "as discussed above."

## AE-04 — Budgets are requirements

Token cost, latency, and tool-call count are non-functional requirements
(REQ-N-###) with measurable targets where the feature is agent-facing.
Unbounded loops, unbounded context, and unbounded tool fan-out are defects,
not inefficiencies.

## AE-05 — Skill and tool authoring has a contract

Executable skills (`SKILL.md`) must declare: purpose, inputs to read
first, a numbered workflow, hard rules, and evidence/handoff expectations —
the shape used by `em-*` skills. Ad-hoc prompt files without verification
steps and stop conditions are prohibited as governed tooling; they may
exist as personal aids but carry no authority.

## AE-06 — Human oversight is structural

Approval gates (permission tiers T0–T3, RoE, Release Authority) apply to
agent actions exactly as to human ones — the agent is the actor, the tier
is the control. No autonomy claim, confidence score, or "the model decided"
substitutes for a recorded human approval where NN-04/NN-05 require one.

## AE-07 — Verifiability beats fluency

Agent output is a claim until evidenced. Reviews verify artifacts, not
prose; status language (verified / awaiting verification / assumed /
not done / not run) applies to agent reports unchanged. An agent that
cannot produce the evidence should say "not run" — that is compliance,
not failure.
