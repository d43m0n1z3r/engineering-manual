# Using the Engineering Manual

How EM actually works day to day: what each piece is, the lifecycle a project
follows, and how the two skill layers (`em-*` and curated contrib skills) fit
in. For a five-minute install path see [QUICKSTART.md](QUICKSTART.md); for
navigation see [INDEX.md](INDEX.md).

## The mental model

EM is a **governance spine**, not a framework you import. Four moving parts:

| Piece | What it is | Where it lives |
|---|---|---|
| **Manual** | Rules, phases, task cards, standards, checklists — the "what must be true" | this repo |
| **Ledger** | Per-project state: `STATE.md`, `RTM.md`, risks, evidence, handoffs | `<project>/ledger/` |
| **Gates G0–G10** | Human approval checkpoints between phases | `<project>/GATES/` |
| **Skills** | Agent-invocable procedures that operationalize the manual | `.devin/skills/`, `.claude/skills/`, `.agents/skills/` |

The agent does the work; the manual constrains *how*; the ledger proves *what
happened*; gates let humans *approve or stop*.

## Install

```bash
python3 scripts/init_project.py /path/to/project \
    --with-skills \
    --harnesses agents,claude,devin \
    --profile standard \
    --with-graphify
```

What each flag does:

| Flag | Effect |
|---|---|
| `--with-skills` | Copies all `em-*` skills plus approved contrib skills into the chosen harness skill dirs, with `{MANUAL}`/`{LEDGER}` paths substituted and per-harness frontmatter translated |
| `--harnesses` | `agents` (`.agents/skills/`, Agent Skills spec), `claude` (`.claude/skills/`), `devin` (`.devin/skills/`), or `all` |
| `--profile` | `minimal` = `em-*` only; `standard` = `em-*` + contrib skills approved for standard; `full` = `em-*` + all approved contrib skills (including full-only entries like `trl-training`) |
| `--with-graphify` | Installs graphify git hooks for knowledge-graph refresh (needs the `graphify` CLI; run `graphify <project>` once for the initial build). Omit for small repos — the graph is opt-in |
| *(default)* | The managed `AGENTS.md` block + Copilot/Gemini pointer files — every agent that reads `AGENTS.md` gets the governance rules and the skill routing list |

Re-running the command is **idempotent** — it updates skill dirs, the managed
block (including the contrib routing bullet), and skips an existing ledger
unless `--force`.

## The lifecycle

### 1. Kickoff (pre-phase, gate G0)

Invoke `em-kickoff` (or tell the agent "run the EM kickoff"). It produces the
charter, named human authorities, access register, ledger init, and the
security-testing baseline (RoE decision). **Nothing else starts until G0 is
approved by the accountable human.**

### 2. The task loop (phases P01–P11)

For every unit of work:

```bash
python3 scripts/task_readiness.py --project .        # what's READY/BLOCKED
python3 scripts/new_task.py <TASK-ID> --project .    # instantiate the card schema
python3 scripts/check_ledger.py .                    # validate before claiming done
```

Then, in the agent:

1. The agent reads `STATE.md`, the task card, the phase README, and the role
   card — `em-task` walks this end-to-end.
2. Work executes inside the assigned permission tier.
3. Evidence is recorded per `core/04-evidence-standard.md` — no evidence, not
   done.
4. `em-sdlc` routes the task to the right specialist skill (below).
5. Handoff written to `ledger/HANDOFFS/<task-id>.md`.

Trivial changes (docs, typos, comment-only) take `em-fast-track` — less
ceremony, never less evidence.

### 3. Gates (G0–G10)

Between phases, `em-gate` assembles the dossier (evidence index, criteria
results, waivers, approvals). Review follows
`workflow/gates/review-procedure.md`: gate on risk not volume, baseline-diff
scans, waivers have owners and expiry. Humans approve; agents never
self-approve.

### 4. Release (P09) and operations (P10)

Release readiness checklist → signed artifacts per P08-T07 → deploy.
Incidents follow `em-incident-response` under the IR plan written by P06-T12.

## The skills layer

EM ships **two tiers** of skills. They are installed into the same directories
and invoked the same way — what differs is provenance and authority.

### Tier 0 — `em-*` skills (authoritative)

| Skill | Invoke when |
|---|---|
| `em-setup` | Bootstrapping EM into a project — detects greenfield/brownfield, runs `init_project.py`, hands off to `em-kickoff` |
| `em-kickoff` | Project start, G0 dossier |
| `em-sdlc` | Routing/orchestration questions across phases |
| `em-task` | Executing any task card end-to-end |
| `em-security` | Phase 06 work, threat models, authZ, RoE-scoped testing |
| `em-gate` | Assembling/validating any gate dossier |
| `em-fast-track` | Trivial/small changes |
| `em-data-model` | ERD/data modeling, normalization, DBML |
| `em-code-review` | Diff/PR/commit review (P08-T01) |
| `em-supply-chain` | Dependencies, SBOM, signing, CI hardening (P08-T07) |
| `em-incident-response` | Live incidents under the IR plan (P06-T12/P10-T06) |
| `em-aiml` | Model/LLM/agentic features — lifecycle, evals, model docs, AI risk (Cat 24–26) |

`em-*` skills encode the manual's own procedures — they *are* the workflow.

### Tier 1 — contrib skills (curated, vetted)

Approved external skills vendored at `contrib/skills/` with pinned upstream
SHAs, licenses, and per-skill `VETTING.md` records. Current set:

| Skill | Specialty | Upstream |
|---|---|---|
| `differential-review` | Deep diff review: blast radius, git history, test-coverage gaps | Trail of Bits |
| `cvss-scoring` | CVSS vector calculation and scoring | Trail of Bits |
| `webapp-testing` | Playwright-driven web app testing | Anthropic |
| `trl-training` | TRL post-training for LLMs (SFT/DPO/GRPO/KTO) — `full` profile only | Hugging Face |

`huggingface-trackio` (experiment tracking) is vendored but held at
`status: proposed` pending Security Engineer review — its HF Space sync is
a network-egress surface. See its `VETTING.md`.

Install only via `--profile standard|full`; `minimal` installs `em-*` alone.
See `contrib/skills/registry.json`, `UPDATING.md`, and
`agents/tooling-governance.md`.

### How routing works (and stays reliable)

The agent picks a skill from its `description` field — that's why the vetting
template screens descriptions and why the catalog stays small. On top of that,
the managed `AGENTS.md` block installs an explicit rule:

> `em-*` skills govern. When a task matches both an `em-*` skill and a contrib
> skill, run the `em-*` workflow and invoke the contrib skill for its
> specialty; when routing is ambiguous, prefer the `em-*` skill.

Practical consequences:

- **"Review this PR for security issues"** → `em-code-review` leads;
  `differential-review` may be invoked for its deeper analysis. Both appear in
  the review evidence.
- **"Score this CVE"** → `cvss-scoring` directly; no `em-*` equivalent exists.
- **"There's been a breach"** → `em-incident-response` (contrib skills never
  override EM procedures or permission tiers).
- If an agent picks wrong, correct it once — the AGENTS.md rule plus distinct
  descriptions make repeat errors unlikely. Persistent mis-routing is a
  vetting defect: record it via `ledger-template/PROCESS-FEEDBACK.md`.

### Updating skills mid-project

Skill changes are supply-chain events — reviewed per project, never pushed:

```bash
# in the engineering-manual repo — check upstream drift (manual side)
python3 scripts/skill_registry.py sync-check

# in the project — refresh installed skills + AGENTS.md routing bullet
python3 scripts/init_project.py /path/to/project --with-skills \
    --harnesses <same set> --profile <same profile>
```

Full procedure: `contrib/skills/UPDATING.md`.

## Graphify (optional)

`--with-graphify` installs git hooks so the knowledge graph refreshes on
commits; run `graphify <project>` once for the initial build. Agents query the
graph before editing and refresh after changes (AGENTS.md rule 11). Skip it for
small repos — a stale graph is worse than none.

## Adopting mid-project (brownfield)

EM is designed to be adopted into existing projects — the kickoff pre-phase
has a dedicated task for it. The rule: **baseline honestly, govern forward,
never fabricate evidence.**

```bash
python3 scripts/init_project.py /path/to/existing-project \
    --with-skills --adopt          # seeds ledger + marks STATE.md for T05
```

Then `em-kickoff` runs all five kickoff tasks; **X-KICKOFF-T05** is the
adoption baseline:

1. **Inventory** the existing system — repo, environments, deployment state,
   team, tooling — into `ledger/BASELINE.md`.
2. **Record inherited items** — past decisions → `DECISIONS/` marked
   `inherited`, assumptions → `ASSUMPTIONS.md`, risks → `RISKS.md`.
3. **Run `checklists/adoption-baseline.md`** against the live system —
   secrets scan, authZ surface map, data classification, dependency/vuln
   scan, test-coverage reality, rollback reality. This produces *real*
   evidence about what exists today.
4. **Seed `RTM.md`** with existing functionality marked
   `inherited — see baseline dossier`.
5. **Log evidence gaps** — work done before adoption can't be backfilled;
   each gap gets a forward disposition (risk, defect, re-verification task,
   or approved waiver).

Greenfield projects still execute T05 — they record an N/A justification in
`BASELINE.md` and move on, so the dependency graph stays uniform.

**Near-done projects:** skip ahead — run the code-review, supply-chain, and
release-readiness checklists against existing artifacts to produce real
evidence for the relevant gates. Earlier gates stay NOT_STARTED unless a
human authority approves a time-boxed waiver; agents never self-approve.
RoE rules are unchanged: no offensive testing of the existing system until
X-KICKOFF-T04 + a signed RoE.

For copy-paste agent prompts per scenario (greenfield, mid-project,
near-done), see [PROMPTS.md](PROMPTS.md).

## Cheat sheet

```bash
# install
python3 scripts/init_project.py <proj> --with-skills --profile standard --with-graphify

# daily loop
python3 scripts/task_readiness.py --project .
python3 scripts/new_task.py <TASK-ID> --project .
# ... agent works via em-* skills, records evidence ...
python3 scripts/check_ledger.py .

# gates
# invoke em-gate → dossier in <proj>/GATES/ → human approval recorded

# skills maintenance
python3 scripts/skill_registry.py validate        # registry + spec conformance
python3 scripts/skill_registry.py sync-check      # upstream drift
```

## Common questions

**Do I need all 108 task cards?** No — they're a menu, not a mandate.
`em-fast-track` + the AGENTS.md invariants cover small work; gates scale with
risk.

**Can I add my own skills?** Yes — drop a spec-conformant `SKILL.md` into the
project's skill dir. It still operates under EM rules: evidence, tiers, and
human approvals are not optional. For org-wide additions, propose it through
the manual's contrib vetting process instead.

**What if my agent doesn't support skills?** The managed AGENTS.md block tells
it to follow `agents/protocol/` directly — same rules, prose form.
