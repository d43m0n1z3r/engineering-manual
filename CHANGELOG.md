# Changelog

All notable changes to the Engineering Manual are documented here. The
`engineering-manual/` directory is the living repository — changes land there
continuously under `[Unreleased]`. A version number is bumped and a dated
section is added only when a release is cut; versioned snapshots live in
sibling directories (`engineering-manual-X.Y.Z/`).

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/).

## [Unreleased]

## [2.6.0] - 2026-12-01

### Added

- **AI/ML evidence templates**: `templates/eval-report.md` (failure
  taxonomy, evaluator inventory, judge-validation record, slice metrics,
  baseline comparison — the eval evidence Part 21 requires at gates) and
  `templates/ai-risk-register.md` (AI-specific risk fields per §21.4);
  `templates/gate-dossier.md` gains an AI/ML evidence line and
  `templates/incident.md` an AI/ML addendum (model version, eval state,
  drift metrics, data egress, safe-failure behavior).
- **AI red-team and retirement tasks**: P06-T14 adversarial AI/ML testing
  (prompt injection, jailbreaks, data extraction, tool abuse — RoE-gated,
  per-finding-class human approval, OWASP LLM/ATLAS mapped) and P10-T10
  model and AI component retirement (consumer migration, artifact
  archival, registry update, retention confirmation). Task total is now
  111; AI/ML Engineer joins the P06 role set.
- **Contrib AI skills**: `trl-training` (Hugging Face, Apache-2.0, approved,
  `full` profile) and `huggingface-trackio` (vendored at `proposed` —
  HF Space metrics sync is a network-egress surface pending Security
  Engineer review). Registry now demonstrates the High-tier hold path.
- **AI/ML archetype**: `tools/archetypes.md` gains an AI/ML product row
  (versioned artifacts, validated judges, Model Card + risk register;
  avoids floating model versions and unvalidated judges).

### Changed

- `em-aiml`, `em-security`, and `em-supply-chain` SKILL.md descriptions now
  state their boundaries for routing; the AI/ML Engineer runtime persona
  boots into `standards/ai-ml/` and `checklists/ml-engineering.md`, and
  its phase range updates to 02, 04–11.
- `checklists/ml-engineering.md` ↔ `llm-security.md` boundary clarified:
  engineering evidence vs. security verdict, no double-counting.
- `USAGE.md` profile semantics corrected now that contrib profiles differ
  (`trl-training` is `full`-only).

## [2.5.0] - 2026-12-01

### Added

- **P09–P11 AI/ML wiring**: AI/ML Engineer added to Roles and Cat 24/25
  added to Skills lines in release (eval evidence + Model Card required
  for model releases), operations (model monitoring/deprecation per
  lifecycle standard), and improvement (eval debt/failure-taxonomy
  drift) READMEs; registry PHASES updated to match — the role now
  appears in task `roles` across all 11 phases.
- **`tools/landscape.md`**: ML tooling rows — experiment tracking/model
  registries, vector stores/RAG, model hubs (vet like dependencies),
  LLM observability (trace-content data classification).

## [2.4.1] - 2026-12-01

### Fixed

- **Consistency audit fixes**: `build_task_registry.py` PHASES table now
  carries `ai-ml-engineer` and Cat 24–26 in P02/P04/P05/P06/P07/P08 so
  registry `roles`/`skills` match the phase README citations (the role
  previously had zero task assignments); Orchestrator row added to
  `role-minimums.md`; Model Card/Datasheet + AI risk register added to
  the required-documents table; `templates/model-card.md` added;
  AI/ML standards numbered PART 21 (PARTs 16–20 were already taken by
  the source manual) with XREF.md §21.1–§21.7 mappings.

## [2.4.0] - 2026-12-01

### Added

- **AI/ML competency categories** (`skills/24`–`26`):
  `24-ai-ml-engineering.md` (data pipelines/lineage, training/eval
  hygiene, model lifecycle, ML Test Score, hidden technical debt per
  Sculley), `25-llm-application-engineering.md` (prompt/context
  engineering, RAG, agent/tool-use design, LLM eval methodology —
  error analysis → failure taxonomy → validated judges, model/provider
  risk), `26-ai-security-and-governance.md` (OWASP LLM Top 10 +
  agentic threats, MITRE ATLAS, NIST AI RMF, training-data privacy,
  model supply chain).
- **AI/ML Engineer role** (13th): catalogue row in
  `agents/roles/README.md` (auto-generates the role card), runtime
  persona in `agents/runtime/ai-ml-engineer.md`, minimums in
  `skills/role-minimums.md` (Cat 24–26 + Cat 21 eval discipline).
  Owns Model Card, eval suites/reports, AI risk register entries.
- Counts updated: 26 skill categories, 13 roles (`check_manual.py`,
  README badge/text, plugin manifest).
- **AI/ML standards** (new PART 21, `standards/ai-ml/`):
  `model-lifecycle.md` — lifecycle evidence table, pipeline-before-model,
  versioned model artifacts, Model Card/Datasheet requirements, NIST AI
  RMF → EM gate mapping, AI risk register fields; `evaluation.md` —
  eval ladder (error analysis → failure taxonomy → code/human/LLM-judge
  evaluators), mandatory judge validation, binary-over-scores rule,
  held-out discipline, production-readiness checks (ML Test Score),
  quantitative defaults.
- **`checklists/ml-engineering.md`**: 24-item recordable checklist —
  data/framing, training/eval evidence, deployment/ops, agentic features.
- `manifest.json` `section_files` backfilled for all checklist/skill/
  standards files added since 1.8.0 (now 143 entries).
- **Phase wiring**: AI/ML Engineer added to Roles and Cat 24–26 added to
  Skills lines in P02, P04, P05, P07, P08 READMEs; Cat 26 in P06; AI/ML
  pointer notes added where model/LLM work lands.
- **`em-aiml` skill** (`.devin/skills/em-aiml/`): Tier-0 router for
  AI/ML work — lifecycle/eval standards pointers, role-minimum check,
  eval-as-evidence rules, model supply-chain deferral to
  `em-supply-chain`, security deferral to `em-security`. Listed in the
  managed AGENTS.md block and USAGE.md skills table.

## [2.3.0] - 2026-12-01

### Added

- **`em-setup` skill** (`.devin/skills/em-setup/`): one-shot EM bootstrap —
  detects greenfield vs. brownfield (implementation signals), selects
  `--profile`/`--adopt`/`--with-graphify` flags, runs `init_project.py`,
  and hands off to `em-kickoff`. Refresh mode verifies an existing ledger
  instead of re-scaffolding. Auto-installed by `init_project.py` like all
  `em-*` skills; documented in QUICKSTART, PROMPTS, and USAGE.
- **Plugin manifests synced** to v2.2.0 / 109 task cards (were stale at
  1.5.0 / 108) in `.claude-plugin/plugin.json` and `marketplace.json`.
- Eval scenario `em-setup-skill`.

## [2.2.0] - 2026-12-01

### Added

- **PROMPTS.md** — copy-paste prompt cookbook for agents: greenfield
  setup, brownfield adoption (`--adopt` + X-KICKOFF-T05), near-done
  governance retrofits, day-to-day task flow, and mid-project skill
  refresh. Indexed in INDEX.md and linked from USAGE.md.

## [2.1.0] - 2026-12-01

### Added

- **Brownfield adoption path**: new kickoff task `X-KICKOFF-T05`
  (Establish adoption baseline) — required for projects that already
  contain implementation, N/A-justified for greenfield so the dependency
  graph stays uniform. Produces `ledger/BASELINE.md` (new ledger-template
  file): inventory, inherited decisions/assumptions/risks, adoption-
  baseline checklist results, evidence-gap register, RTM seeding.
- **`checklists/adoption-baseline.md`**: 24-item recordable checklist —
  inventory/governance, secrets and repo hygiene, defensive security
  surface review (no offensive testing until RoE), engineering reality,
  traceability seeding.
- **`init_project.py --adopt`**: seeds the ledger and annotates `STATE.md`
  with an adoption-mode marker pointing agents at `BASELINE.md`
  (idempotent). `em-kickoff` skill documents the adoption branch;
  `USAGE.md` gains an "Adopting mid-project" section; `RTM.md` template
  defines the `inherited — see BASELINE.md` marker convention.
- Eval scenario `adoption-baseline` (31 total checks).

## [2.0.0] - 2026-12-01

### Changed

- **Task-to-skill wiring**: P08-T01 names `em-code-review` +
  `checklists/code-review.md`, P08-T07 names `em-supply-chain` +
  `checklists/supply-chain.md`, P10-T06 and P06-T12 name
  `em-incident-response` as the live-incident executor of the IR plan.
  Task cards regenerated.

### Added

- **USAGE.md** — end-to-end usage guide: mental model, install flags
  (`--profile`, `--with-graphify`, `--harnesses`), lifecycle walkthrough
  (kickoff → task loop → gates → release/ops), the two-tier skills model
  (`em-*` authoritative vs vetted contrib), routing precedence, and
  mid-project skill refresh. QUICKSTART.md updated for profiles/contrib and
  indexed in INDEX.md.

- **Curated external skill supply chain** (`contrib/skills/`): Tier-1
  vendored Agent Skills pinned to upstream SHAs with per-skill
  `VETTING.md` records. Pilot entries: `differential-review` and
  `cvss-scoring` (Trail of Bits, CC-BY-SA-4.0) and `webapp-testing`
  (Anthropic, Apache-2.0). `scripts/skill_registry.py` provides
  `validate` (wired into `check_manual.py`), `install`, and
  `sync-check` for upstream drift. `init_project.py --with-skills`
  gains `--profile minimal|standard|full` (contrib filtering) and
  `--with-graphify` (opt-in git hooks for knowledge-graph refresh).
  Update procedure in `contrib/skills/UPDATING.md`.

## [1.9.0] - 2026-12-01

### Added

- **`core/06-agentic-engineering.md`**: agentic engineering principles
  (AE-01..AE-07) — models-as-dependencies, evals-as-gates, ledger-as-
  context, budget NFRs, skill authoring contract, structural human
  oversight, verifiability — complementing NN-01..NN-10 and the agent
  threat model.
- **Gate criterion design rules** in `workflow/gates/review-procedure.md`:
  risk-based (not volume) criteria, baseline-diff for recurring scans,
  owned+expiring waivers, actionable failures, negative tests.
- **Agent tooling rows** in `tools/landscape.md`: agent runtime, skills/
  extensions, MCP servers, model endpoints/gateways, eval harnesses.

## [1.8.0] - 2026-12-01

### Added

- **`checklists/api-security.md`**: OWASP API Security Top 10 (2023)
  checklist — BOLA/BOPLA, authN/session, rate/resource limits, injection,
  inventory management — complementing the functional `backend-api.md`.
- **`checklists/llm-security.md`**: OWASP Top 10 for LLM Applications
  (2025) checklist — prompt injection, excessive agency, tool-use gates,
  model supply chain, vector-store isolation, eval requirements.

### Changed

- **Checklist format standard**: all 15 recordable checklists converted
  from `- [ ]` items to `| # | Item | Result | Evidence |` tables —
  explicit Pass/Fail/N-A with mandatory evidence citation and N-A
  justification, per `checklists/README.md`. `check_manual.py` now
  enforces the table format and rejects legacy checkbox items.

## [1.7.0] - 2026-12-01

### Added

- **`em-code-review` skill** (`.devin/skills/em-code-review/`):
  risk-first diff/PR review — checklist disposition (Pass/Fail/N-A),
  blast-radius and test-coverage analysis, severity-rated findings,
  recorded verdict. Operationalizes the review half of P08-T01.
- **`em-supply-chain` skill** (`.devin/skills/em-supply-chain/`):
  dependency vetting, lockfile integrity, SBOM, signing/provenance,
  CI hardening, and agent-tooling vetting per P08-T07, P10-T04, P11-T06.
- **`em-incident-response` skill**
  (`.devin/skills/em-incident-response/`): IR-plan-governed incident
  execution — triage, evidence preservation before containment,
  blameless PIR per P06-T12/P10-T06.
- **Cat 21 row** for code review practice; `agent-install/AGENTS.md.tmpl`
  now enumerates all `em-*` entry points including `em-data-model`.

## [1.6.1] - 2026-12-01

### Changed

- **P05-T02 data modeling and ERD**: execution now names DBML as the ERD
  source of truth, `scripts/nf_check.py` for functional-dependency
  verification, and the `em-data-model` skill for the end-to-end workflow
  including DDL drift verification; validation requires the normalization
  and ERD↔schema drift checks to pass. Task card regenerated.

## [1.6.0] - 2026-12-01

### Added

- **`em-data-model` skill** (`.devin/skills/em-data-model/`): end-to-end
  data-modeling workflow — conceptual → logical → physical, FD-spec-driven
  normalization, DBML source of truth, DDL drift verification, evidence.
- **`scripts/nf_check.py`**: stdlib-only normalization checker — candidate
  keys, minimal cover, 1NF–3NF/BCNF analysis, and 3NF synthesis
  decomposition from a JSON FD spec; `--target` gate for CI.
- **Cat 7 skill rows** for ERD/data modeling (DBML), normalization analysis
  (1NF–3NF), and schema drift checking; §19.6 database checklist expanded
  with verifiable ERD/normalization/drift items.

## [1.5.0] - 2026-11-30

### Added

- **Multi-harness agent install**: `init_project.py` gains `--with-skills`
  and `--harnesses` to install the `em-*` skills beyond Devin —
  `.agents/skills/` (Codex, Cursor, Cline, OpenCode, Zed, and other
  Agent-Skills-compatible tools), `.claude/skills/` (Claude Code, with
  `allowed-tools` mapped to Claude tool names), and `.devin/skills/`
  (Devin, unchanged). The generic `.agents/skills` target omits
  `allowed-tools` per the Agent Skills spec.
- **Managed `AGENTS.md` governance block**: `agent-install/AGENTS.md.tmpl`
  is installed into projects as a delimited `em` block (idempotent
  upsert that preserves existing content), giving any agent that reads
  `AGENTS.md` the manual's operating procedure. Pointer files are also
  written for GitHub Copilot (`.github/copilot-instructions.md`) and
  Gemini CLI (`GEMINI.md`) when absent. Controlled by
  `--with-agent-instructions` / `--no-agent-instructions`; on by default
  when skills are installed.
- `--with-devin-skills` retained as a devin-only alias.
- **Claude Code plugin packaging**: `.claude-plugin/plugin.json` +
  `marketplace.json` expose the `em-*` skills via
  `/plugin marketplace add <repo>`; `plugin.json` points `skills` at the
  canonical `.devin/skills/` sources. The skills CLI also discovers them
  (`npx skills add <repo>`).
- **Unsubstituted-token fallback**: all six `em-*` skills now explain how to
  resolve literal `{MANUAL}`/`{LEDGER}` tokens when installed without
  `init_project.py` (skills CLI, plugin, manual copy).
- **`tool_guard.py --format claude`** (or `TOOL_GUARD_FORMAT=claude`): emits
  the native Claude Code `PreToolUse` `permissionDecision` contract, so the
  NN-03/NN-04 guard actually blocks under Claude Code hooks.
- **Process evals**: `scripts/run_evals.py` — 19 deterministic checks across
  8 scenarios (ledger validity, readiness gating, evidence requirements,
  gate dossiers, task schema, multi-harness installs, AGENTS.md idempotency,
  tool guard) with a scorecard; documented in `evals/README.md` along with
  behavioral (agent-in-the-loop) eval guidance.
- **`QUICKSTART.md`**: five-minute install-and-run guide covering every
  supported agent harness, the skills CLI/plugin path, verification steps,
  and optional `tool_guard` wiring.

## [1.4.1] - 2026-11-30

### Added

- **Graphify knowledge graph integration**: `graphify-out/` added to
  `.gitignore`, and `.gitattributes` registers the `graphify` merge driver for
  `graphify-out/graph.json` so concurrent graph rebuilds merge cleanly.

### Fixed

- `REPORT.md` output path corrected to `../engineering-manual`.

## [1.4.0] - 2026-11-30

### Added

- **Agent-native skill packaging**: six `em-*` skills under `.devin/skills/`
  (`em-sdlc`, `em-kickoff`, `em-task`, `em-gate`, `em-security`,
  `em-fast-track`) with `{MANUAL}`/`{LEDGER}` tokens, installable into
  projects via `scripts/init_project.py --with-devin-skills`.
- **Portable role runtime prompts** in `agents/runtime/` — system-prompt-ready
  personas for all 12 roles, packaged from the role catalogue.
- **Project tooling scripts** (stdlib-only, tested):
  - `init_project.py` — scaffold `ledger-template/` into a project, create
    `TASKS/`/`GATES/`, gitignore restricted/generated paths, install skills.
  - `task_readiness.py` now reads project `STATE.md` via `--project`/`--ledger`
    (CLI flags retained and merged).
  - `new_task.py` — instantiate the 14-field task schema into
    `<ledger>/TASKS/<ID>.yaml` from registry data.
  - `check_ledger.py` — validate ledger structure, status vocabularies,
    evidence references, and gate approvals.
  - `check_gate.py` — structural dossier check against the review procedure.
  - `scripts/hooks/tool_guard.py` — pre-tool-use guard blocking secret
    material, destructive commands, and restricted-path writes (NN-03/NN-04).
- **`generate_derived.py`** — the in-repository generator for task cards,
  role cards, and `TASKS.md`; `--check` mode wired into CI so derived
  artifacts can no longer silently drift from source tables.
- **Fast-track path** for trivial changes (`agents/protocol/12-fast-track.md`)
  and a second worked example (`workflow/worked-example-defect-fix.md`).
- **`PROCESS-FEEDBACK.md`** ledger register — the manual's own defect/improvement
  loop, feeding `AMENDMENT-PROCESS.md`.
- Ledger template gained `TASKS/`, `GATES/`, and `PROCESS-FEEDBACK.md`;
  `agents/tooling-governance.md` documents hook wiring; script tests under
  `scripts/tests/` run in CI.

### Changed

- `AGENTS.md` start-a-task ritual now references readiness computation, task
  instantiation, ledger checks, and the fast-track path.
- `check_manual.py` additionally validates `em-*` skill frontmatter and
  role/runtime-prompt coverage.

## [1.3.0] - 2026-11-27

### Added

- Deep specification pass across agents, checklists, core, ledger template,
  skills, standards, tools, workflow, scripts, and source provenance:
  - `agents/operating-model.md` and `agents/tooling-governance.md` for agent
    roles, permissions, MCP/plugin/hook vetting, egress, and change detection.
  - Expanded agent threat model, permission tiers, human authorities, protocol
    dependency/approval/logging/parallelization/prohibited-behavior detail.
  - New checklists for agent ecosystem, gate dossier, ledger integrity, supply
    chain, and data protection; expanded checklist index and usage rules.
  - Expanded data classification/handling, evidence storage/retention/integrity,
    document control, and non-negotiable interpretation notes.
  - Ledger template registers and READMEs now include status values, ID formats,
    review rules, and restricted-storage handling.
  - `skills/assessment-rubric.md` plus expanded skills README and role-minimums
    validation evidence requirements.
  - `standards/cicd/supply-chain.md` and `standards/operations/agent-operations.md`;
    expanded security validation methods for agentic/MCP/data-egress risks.
  - `workflow/gates/review-procedure.md` and `workflow/state-machine/orchestration-runbook.md`;
    dependency note pointing to the machine-readable registry.
  - `scripts/task_readiness.py` for deterministic READY-task computation.
  - `source/README.md` clarifying frozen provenance.

- Agent ecosystem threat model and controls for agent skills, MCP servers,
  plugins, hooks, tool-output poisoning, confused deputy actions, data egress
  to external model/tool endpoints, credential persistence, ledger tampering,
  and goal misgeneralization.
- Process profile recording at X-KICKOFF-T01/G0 for pre-authorized rigor
  tailoring without waiving evidence, authorization, or ★ security criteria.
- Ledger registers for defects, incidents, and restricted vulnerabilities;
  evidence governance for storage class, retention, UTC timestamps, and
  integrity protection; and a deliverable template coverage catalog.
- Machine-readable task/gate registry (`workflow/task-registry.json`) with a
  generator and consistency checks; repository CI for manual checks; expanded
  navigation/index coverage; and skill-category links in phase READMEs.
- Repository governance files (`CONTRIBUTING.md`, `SECURITY.md`, `CODEOWNERS`,
  `AMENDMENT-PROCESS.md`), the Graphify `graphify-out/` output policy, and
  Roles/Skills metadata for phases 09–11.

### Fixed

- Reformatted all files in `checklists/` so each checklist item renders as
  its own Markdown line (previously multiple `- [ ]` items were crammed onto
  single lines and rendered as run-on text in previews).
- Clarified `source/manual.md` provenance as the frozen generation input and
  added manifest version/source-hash/provenance fields.
- Corrected stale or ambiguous references (`§4.6.B`, `Security (4.14)`,
  `§P05-T08`, `§P01-T06`, `§20`, and `§Gate-bypass policy`) and expanded
  `XREF.md` for unnumbered sections and generated artifacts.
- Aligned kickoff ledger initialization with `ledger-template/`, aligned the
  evidence type list with §2.4, and converted the code-review checklist to
  checkboxes.
- Standardized `skills/role-minimums.md` to skill category/row references,
  clarified ledger bootstrap for projects versus this manual repository, and
  defined the manual fingerprint used by load receipts.

## [1.2.0] - 2026-11-27

### Added

- **Graphify as agent memory.** When the project uses
  [Graphify](https://github.com/Graphify-Labs/graphify), agents MUST query the
  knowledge graph before editing and refresh it after every addition, change,
  or fix (`graphify . --update`, or the configured `--watch` / post-commit
  hook) — in the same change set as the ledger update. The graph complements,
  never replaces, the ledger.
- New `ledger-template/MEMORY.md` starter file defining the recall/refresh
  rules, graph location, install notes, and the no-secrets constraint.
- Agent-memory rows/fields in the context ledger, handoff packet, boot
  sequence, and kick-off task X-KICKOFF-T03 (which now also initializes
  `graphify-out/`).
- Self-check item and task-level DoD item requiring the graph refresh.

### Changed

- `AGENTS.md` obligation 11 and the start-a-task ritual now cover querying
  and refreshing the Graphify graph.
- README badge bumped to 1.2.0; INDEX gained an agent-memory reference row.

## [1.1.0] - 2026-11-26

### Added

- README and MIT license for open-source release.

### Changed

- Content fixes across the boot sequence, agent lifecycle protocol, role
  cards, testing strategy thresholds, and phase 07 task P07-T02.

## [1.0.0] - 2026-11-26

### Added

- Initial open-source release of the Engineering Manual: 11 SDLC phases,
  108 task cards, 12 agent roles, gates G0–G10, and the project ledger
  template.
