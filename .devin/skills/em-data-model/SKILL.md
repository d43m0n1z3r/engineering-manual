---
name: em-data-model
description: Design, normalize, and verify a database data model / ERD — conceptual to physical, 1NF–3NF functional-dependency checks, DBML as source of truth, DDL drift verification, evidence
argument-hint: "<feature or requirement area, e.g. billing>"
allowed-tools:
  - read
  - grep
  - glob
  - exec
  - edit
  - write
---

Produce a verified data model for a feature under the Engineering Manual.
This operationalizes P05-T02 (data modeling and ERD): the deliverable is not
a picture — it is a normalized logical model, a DBML source of truth, DDL that
provably matches it, and recorded evidence.

Setup tokens: `{MANUAL}` = Engineering Manual root (`.` inside the manual
repo), `{LEDGER}` = project ledger directory. If `{MANUAL}`/`{LEDGER}` appear literally, this copy was installed without token substitution (e.g. via `npx skills add` or a plugin). Locate the Engineering Manual checkout (a directory containing `manifest.json` and `AGENTS.md`), or run `python3 <manual>/scripts/init_project.py <project> --with-skills` to install substituted copies, then restart the skill.

## Inputs to read first

- `{MANUAL}/workflow/phases/05-database/README.md` and the P05-T02 task card
  (`{MANUAL}/workflow/**/tasks/P05-T02.md` plus its generated card).
- `{MANUAL}/skills/07-database-engineering.md` (Cat 7 requirements) and
  `{MANUAL}/checklists/database.md` §19.6.
- `{LEDGER}/STATE.md`, `{LEDGER}/RTM.md` (REQ-F data needs this model must
  cover), `{LEDGER}/DECISIONS/` (existing ADRs — polyglot stores need one per
  store), and `{MANUAL}/core/04-evidence-standard.md`.
- If the task is not READY per
  `python3 {MANUAL}/scripts/task_readiness.py --project .`, stop and report
  the missing dependencies/gates.

## Workflow

### 1. Conceptual model

From the requirements, list entities, attributes, and relationships with
cardinality (1:1, 1:N, M:N). Every REQ-F data need in the RTM must map to at
least one entity. Do not invent entities or attributes — record gaps in
`{LEDGER}/ASSUMPTIONS.md` and escalate blocking questions to the human
authority (NN-04 applies to scope-changing answers).

### 2. Logical model + normalization spec

For each entity, write a relation spec: attributes, candidate keys, and the
functional dependencies implied by business rules. Save as JSON, e.g.
`{LEDGER}/data-model/<feature>-fds.json`:

```json
{"relations": [{
  "name": "enrollments",
  "attributes": ["student_id", "student_name", "course_id",
                 "course_name", "instructor", "instructor_phone", "grade"],
  "dependencies": [
    {"lhs": ["student_id"], "rhs": ["student_name"]},
    {"lhs": ["course_id"], "rhs": ["course_name"]},
    {"lhs": ["course_id"], "rhs": ["instructor"]},
    {"lhs": ["instructor"], "rhs": ["instructor_phone"]},
    {"lhs": ["student_id", "course_id"], "rhs": ["grade"]}
  ]
}]}
```

Derive FDs from stated business rules only ("each course has one instructor",
"grade belongs to the enrollment"). If a business rule is ambiguous, mark the
FD `AMBIGUOUS` in the spec notes and ask — do not guess (NN-06).

Run the checker:

```bash
python3 {MANUAL}/scripts/nf_check.py {LEDGER}/data-model/<feature>-fds.json \
    --target 3nf --decompose
```

- Iterate the logical model until every relation reports **3NF or better**.
  The script reports candidate keys, the minimal cover, and the exact FDs
  violating 2NF (partial dependencies) and 3NF (transitive dependencies).
- 1NF is structural, not FD-checkable: verify scalar column types only,
  junction tables for M:N, no packed lists or JSON blobs standing in for
  relations.
- Denormalize only for a *measured* read need, and record the consistency
  strategy in an ADR (P05-T02). A denormalized relation must be flagged in
  the spec and justified in the data dictionary.
- Relations over 14 attributes: supply `"keys"` explicitly in the spec —
  key search is exponential.

### 3. Physical model — DBML is the source of truth

Author `{LEDGER}/data-model/<feature>.dbml` (or the project's docs/data
directory). DBML is version-controlled text that round-trips to SQL —
prefer it over Mermaid for anything that must become DDL. Include per-table
notes for owning module and data classification (P05-T02 requires both).

```dbml
Table students {
  id integer [pk]
  name varchar [not null]
  email varchar [unique, not null]
}

Table enrollments {
  student_id integer [ref: > students.id]
  course_id integer
  grade varchar
  indexes { (student_id, course_id) [pk] }
}
```

Generate and apply DDL against a scratch database — never the development
database:

```bash
npx -y @dbml/cli@latest db2sql {LEDGER}/data-model/<feature>.dbml \
    -o {LEDGER}/data-model/<feature>.sql
sqlite3 /tmp/<feature>-scratch.db < {LEDGER}/data-model/<feature>.sql
# or: docker run --rm -e POSTGRES_PASSWORD=... postgres:16  for PG-specific types
```

For an existing database going the other direction (introspect → ERD), use
`db2dbml`, SchemaCrawler, tbls, or `eralchemy2`/`erdify` for ORM models —
record which tool produced the diagram in the evidence.

### 4. Verification (the ERD must match reality)

- **Drift check (acceptance criterion):** introspect the scratch database's
  actual catalog (sqlite `PRAGMA table_info`/`foreign_key_list`, or
  `information_schema` on Postgres) and diff tables, columns, types, PKs,
  FKs, and indexes against the DBML model. Any mismatch is drift — fix the
  model or the DDL until the diff is empty. Save the diff output as evidence.
- **Constraint check:** confirm PK/FK/UNIQUE/CHECK/NOT NULL constraints in
  the DDL enforce the integrity the FDs imply (checklist §19.6).
- **NF re-check:** if the physical model added columns (surrogate keys,
  audit columns, tenant columns), update the FD spec and re-run
  `nf_check.py --target 3nf`. Audit columns (`created_at`, `updated_at`)
  dependent only on the PK do not break 3NF.
- Run every applicable item in `{MANUAL}/checklists/database.md` §19.6.

### 5. Evidence and handoff

- Record an EVD-### evidence record per `{MANUAL}/core/04-evidence-standard.md`
  covering: FD spec, nf_check output, DBML file, generated DDL, drift-check
  output, checklist result.
- Deliverables per P05-T02: the ERD (rendered diagram + DBML source), the
  data dictionary (table → owner, classification, key choices, denormalization
  justifications), and the migration-readiness notes for P05-T03.
- Update `{LEDGER}/RTM.md` (REQ-F coverage), `{LEDGER}/LOG/`, and write
  `{LEDGER}/HANDOFFS/<task>.md`. Run
  `python3 {MANUAL}/scripts/check_ledger.py .` before claiming completion.
- Request independent review per `{MANUAL}/agents/protocol/` — a reviewer
  must re-run `nf_check.py` and the drift check, not just read the diagram.

## Hard rules

- DBML (or the project's declared modeling format) is the source of truth;
  diagrams rendered from it are views, never edited independently.
- No completion claim without the drift-check diff and nf_check output
  attached as evidence (NN-01, NN-06).
- Scratch/throwaway databases only for verification — production and shared
  dev databases are out of scope without the applicable approval (NN-04).
