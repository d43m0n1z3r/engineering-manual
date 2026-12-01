# Adoption Baseline Checklist

Use once during X-KICKOFF-T05 when adopting the Engineering Manual into a
project that already contains implementation. This checklist produces *real,
producible-now* evidence about the inherited system — it never certifies
pre-adoption work as compliant. Record Result as Pass / Fail / N-A (N-A needs
justification) and cite evidence per `checklists/README.md`. Fail items become
risks, defects, or vulnerabilities — never buried comments.

Scope note: this is an inventory and gap-finding pass, not a penetration
test. No offensive testing occurs until the RoE (X-KICKOFF-T04) exists.

## Inventory and governance

| # | Item | Result | Evidence |
|---|---|---|---|
| 1 | Repository, environments, deployment state, and current release inventoried | | |
| 2 | Existing team, tools, and CI/CD pipelines identified and recorded in the Access Register | | |
| 3 | Inherited decisions recorded in `DECISIONS/` marked `inherited` with source notes | | |
| 4 | Inherited assumptions recorded in `ASSUMPTIONS.md`; blocking unknowns escalated | | |
| 5 | Process profile and adoption scope (remaining work vs. whole system) agreed with the Engineering Authority | | |

## Secrets and repository hygiene

| # | Item | Result | Evidence |
|---|---|---|---|
| 6 | Secret-pattern scan run over the repository (history included where feasible); findings remediated or logged as risks | | |
| 7 | No live credentials in source, configs, CI files, or docs (NN-03 spot-check) | | |
| 8 | `.gitignore` covers secrets, env files, build output, and restricted storage paths | | |
| 9 | Dependency manifests and lockfiles inventoried per ecosystem | | |

## Security surface (defensive review only)

| # | Item | Result | Evidence |
|---|---|---|---|
| 10 | Authentication and session mechanism identified; known weaknesses logged | | |
| 11 | Authorization model mapped at object and function level where determinable | | |
| 12 | Public API/external surface enumerated (endpoints, webhooks, file uploads) | | |
| 13 | Data stores classified per `core/03-classifications.md`; Restricted data locations identified | | |
| 14 | Known-vulnerability scan of dependencies run where tooling exists; results triaged | | |
| 15 | Encryption in transit and at rest status recorded (TLS config, disk/DB encryption) | | |
| 16 | Logging and audit-trail capability assessed; gaps logged as risks | | |

## Engineering reality

| # | Item | Result | Evidence |
|---|---|---|---|
| 17 | Test suite existence, coverage, and last-known-green state recorded honestly (including "no tests") | | |
| 18 | Build and deploy pipeline documented as-found; manual steps and tribal knowledge flagged | | |
| 19 | Rollback capability assessed; gaps logged | | |
| 20 | Existing incidents/known defects imported into `DEFECTS.md`/`INCIDENTS.md` where records exist | | |

## Traceability seeding

| # | Item | Result | Evidence |
|---|---|---|---|
| 21 | `RTM.md` seeded with existing functionality rows marked `inherited — see baseline dossier` | | |
| 22 | `STATE.md` set to adoption mode: current phase reflects actual project state, not assumed P01 | | |
| 23 | `ledger/BASELINE.md` completed: inventory, inherited items, evidence gaps, and forward plan | | |
| 24 | Evidence gaps that cannot be produced retroactively are logged as risks — none fabricated | | |

## Completion

The baseline is complete when every section has been reviewed, all Fail items
have a logged disposition (risk/defect/vulnerability/accepted-with-approver),
and the Engineering Authority has acknowledged the dossier at G0. The
checklist does not approve the inherited system — it establishes what is
known, what is assumed, and what must be verified going forward.
