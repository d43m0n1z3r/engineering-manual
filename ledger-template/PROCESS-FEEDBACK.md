# Process Feedback Register

Record defects, ambiguities, contradictions, stale references, and missing
tooling discovered in the Engineering Manual **while running a project**.
This register is the manual's own improvement loop — distinct from
`DEFECTS.md` (product defects) and `RISKS.md` (project risks).

| ID | Date (UTC) | Manual ref | Type | Description | Impact | Proposed fix | Status | Reporter |
|---|---|---|---|---|---|---|---|---|

## Types

- `AMBIGUITY` — requirement can be read two ways.
- `CONTRADICTION` — two rules conflict.
- `STALE` — outdated standard, tool, or reference.
- `GAP` — missing guidance, template, or tooling.
- `TOOLING` — script/check produced wrong or missing results.

## Rules

- One row per finding; do not batch.
- Reference the manual file and section (§x.y) precisely.
- Do not include secrets, Restricted data, or customer data in descriptions.
- Status values: OPEN, TRIAGED, ACCEPTED, DECLINED, FIXED-UPSTREAM.
- The project lead reviews this register at each gate and at Phase 11
  (improvement); accepted items feed manual amendments per
  `AMENDMENT-PROCESS.md` / `CONTRIBUTING.md`.
- A workaround used because of a manual defect MUST be recorded here and in
  `LOG/` — silent workarounds hide manual debt.
