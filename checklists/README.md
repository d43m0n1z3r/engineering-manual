# Engineering Checklists — Format Standard

> Check an item only with evidence. "N/A" requires a justification. Each item
> should point to an evidence ID, artifact path, or explicit review note.

## Format

Every checklist uses the same recordable format:

```markdown
| # | Item | Result | Evidence |
|---|---|---|---|
| 1 | <checkable statement> | Pass / Fail / N-A | EVD-###, path, or note |
```

- **Result** is exactly one of `Pass`, `Fail`, or `N-A`. `N-A` requires a
  written justification in the Evidence column — an unjustified N-A is a
  Fail.
- **Evidence** cites an EVD-### record, an artifact path, a command output,
  or an explicit review note. A Pass without evidence is not a Pass.
- **Fail** items become defects, vulnerabilities, risks, or CCRs — never
  buried in checklist comments.
- Reviewers verify a sample of checked items against the cited evidence;
  sampling that finds unsupported Passes fails the whole checklist.
- Severity: where an item can fail at different severities, record the
  severity in the Evidence column (e.g. `Fail — High`).

## How to use

- Use the checklist matching the task or gate. A task may require more than one.
- Fill Result and Evidence during execution; leave the row untouched only
  while the check has not been run yet.
- Checklist results feed gate dossiers (G0–G10) via the evidence standard.

## Checklist index

| Checklist | Use for | Primary reviewer |
|---|---|---|
| [requirements.md](requirements.md) | Requirements quality and completeness | Project Analyst / Technical Reviewer |
| [architecture-threat-model.md](architecture-threat-model.md) | Architecture and threat model review | Software Architect / Security Engineer |
| [code-review.md](code-review.md) | Code and PR review | Technical Reviewer |
| [frontend.md](frontend.md) | UI/UX/frontend changes | UI/UX Engineer / Frontend Developer |
| [backend-api.md](backend-api.md) | API and backend changes | Backend Developer / Security Engineer |
| [api-security.md](api-security.md) | API security posture: authN/Z, object-level authZ, rate limits, injection, mass assignment | Security Engineer / Backend Developer |
| [llm-security.md](llm-security.md) | Features using LLMs/agents: prompt injection, output handling, tool use, data egress | Security Engineer / AI-capable role |
| [database.md](database.md) | Schema, migration, query, and data changes | Database Engineer |
| [security-validation.md](security-validation.md) | Security validation and remediation | Security Engineer |
| [release-readiness.md](release-readiness.md) | Release candidate readiness | QA / DevOps / Release Authority |
| [operations.md](operations.md) | Operational readiness and runbooks | DevOps / Operations |
| [agent-self-check.md](agent-self-check.md) | Agent task self-check before review | Task executor |
| [adoption-baseline.md](adoption-baseline.md) | Brownfield adoption baseline (X-KICKOFF-T05): inventory, inherited risks, evidence gaps | Engineering Authority / Security Engineer |
| [ml-engineering.md](ml-engineering.md) | Model/LLM/agentic features: data, evals, deployment, monitoring, AI risk register | AI/ML Engineer / QA Engineer |
| [definition-of-done.md](definition-of-done.md) | Task/gate completion | Reviewer / Orchestrator |
| [agent-ecosystem.md](agent-ecosystem.md) | Agent skills, MCP servers, plugins, hooks, and tool egress | Security Engineer / Engineering Authority |
| [gate-dossier.md](gate-dossier.md) | Gate evidence package completeness | Gate approval authority |
| [ledger-integrity.md](ledger-integrity.md) | Ledger, evidence, and traceability integrity | Technical Reviewer / Orchestrator |
| [supply-chain.md](supply-chain.md) | Dependencies, SBOM, signing, provenance, CI supply chain | Security Engineer / DevOps |
| [data-protection.md](data-protection.md) | Classification, masking, retention, egress, privacy | Data Owner / Security Engineer |
