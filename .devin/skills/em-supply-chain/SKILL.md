---
name: em-supply-chain
description: Dependency, build, and artifact supply-chain security — dependency vetting, lockfile integrity, SBOM, signing/provenance, CI hardening, and agent-tooling vetting per P08-T07. Model artifacts and model hubs follow the same vetting rules; for evals/lifecycle use em-aiml.
argument-hint: "<scope: new dependency, release pipeline, or full audit>"
allowed-tools:
  - read
  - grep
  - glob
  - exec
  - edit
  - write
---

Run supply-chain security work under the Engineering Manual. This
operationalizes P08-T07 (supply chain security) with inputs from
P10-T04 (vulnerability/dependency/patch management) and P11-T06
(dependency lifecycle), against `{MANUAL}/checklists/supply-chain.md`
and `{MANUAL}/checklists/agent-ecosystem.md` (agent tooling is part of
the supply chain).

Setup tokens: `{MANUAL}` = Engineering Manual root (`.` inside the manual
repo), `{LEDGER}` = project ledger directory. If `{MANUAL}`/`{LEDGER}` appear literally, this copy was installed without token substitution (e.g. via `npx skills add` or a plugin). Locate the Engineering Manual checkout (a directory containing `manifest.json` and `AGENTS.md`), or run `python3 <manual>/scripts/init_project.py <project> --with-skills` to install substituted copies, then restart the skill.

## Inputs to read first

- `{LEDGER}/STATE.md`, the relevant task card(s) from
  `workflow/task-registry.json`, and `{MANUAL}/checklists/supply-chain.md`
  — disposition every item.
- `{MANUAL}/agents/agent-threat-model.md` and
  `{MANUAL}/checklists/agent-ecosystem.md` when the scope includes agent
  skills, MCP servers, plugins, hooks, or model endpoints.
- `{MANUAL}/standards/` CI/CD documents and `{MANUAL}/core/04-evidence-standard.md`.

## Workflow

### 1. Inventory

- Enumerate dependencies from lockfiles/manifest(s) — direct and
  transitive. Record the tool used (e.g. `npm ls --all`, `pip-audit`,
  `cargo tree`, OSV-Scanner, Grype/Syft for containers).
- Produce or refresh the SBOM (SPDX or CycloneDX) for release artifacts;
  store it with the release evidence.
- Inventory agent-facing supply chain separately: skills, MCP servers,
  plugins, hooks, and model endpoints in use — each is an untrusted
  execution surface (agent threat model).

### 2. Vet new or changed dependencies

For every added/updated dependency, record:

- **Identity:** exact name, version, source registry; check for
  typosquatting and namespace confusion.
- **Maintenance:** last release, maintainer count, bus-factor signals.
- **License:** compatibility with the project's license policy.
- **Install-time behavior:** install scripts, postinstall hooks,
  binary downloads, network calls at install time.
- **Advisories:** query OSV/NVD/GHSA for known CVEs at the pinned
  version; note reachability, not just presence.
- **Permissions:** what the package can access (filesystem, network,
  env vars) — least privilege applies to dependencies too.

### 3. Verify controls are real, not declared

Run the negative checks the checklist demands:

- Lockfile integrity hashes present; no floating `latest`/`*` ranges in
  release paths.
- CI actions/plugins pinned to SHA/digest — grep workflow files for
  tag-only references.
- Deploy pipeline *refuses* unsigned/unverified artifacts — verify by
  test or by reading the gate logic; a signing step that nothing checks
  is not a control.
- CI uses OIDC/federation or short-lived credentials; no long-lived
  secrets in CI variables.
- Secret scanning, SCA, IaC scanning, and container scanning actually
  run in the pipeline (check the pipeline config, not the docs).

### 4. Remediate and record

- Fix or risk-accept each finding. Risk acceptance requires an owner,
  rationale, and expiry — undocumented acceptance is a finding itself.
- Record evidence per `{MANUAL}/core/04-evidence-standard.md`: SBOM
  location, scan outputs, signature/provenance verification output,
  and the checklist disposition.
- Update `{LEDGER}/RTM.md` and `{LEDGER}/LOG/`; dependency lifecycle
  decisions (adopt/replace/remove) belong in `{LEDGER}/DECISIONS/` as
  ADRs when they outlive the sprint (P11-T06).

## Hard rules

- Pin everything that reaches a release artifact; floating ranges are
  findings, not style issues.
- Never disable a security check to make a pipeline green — fix the
  finding or file a time-boxed, owned risk acceptance.
- Do not run `curl | sh` install patterns for tooling; fetch, inspect,
  then execute.
- Agent skills/MCP/plugins get the same vetting as code dependencies —
  an unvetted skill is arbitrary instruction injection (NN-12 threat
  surface).
