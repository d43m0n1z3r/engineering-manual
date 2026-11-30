# Vetting Record Template

Copy this file to `contrib/skills/<name>/VETTING.md` for every candidate
skill. A registry entry without a completed VETTING.md fails
`skill_registry.py validate`.

| Field | Value |
|---|---|
| Upstream | repo URL |
| Upstream path | path to skill dir inside repo |
| Pinned SHA | full 40-char commit SHA (never a branch/tag) |
| License | SPDX id; note share-alike/copy-left implications |
| Reviewed | date |
| Reviewer | who performed the review |
| Risk tier | Low / Medium / High (see below) |
| Status | proposed / approved / suspended / retired |

## Risk tiers

- **Low** — prose-only skill (no scripts, no exec-class tools).
- **Medium** — executes local commands (`exec`/`Bash`) or writes files.
- **High** — network egress, credential access, hooks, MCP references,
  filesystem scope outside the project, or instruction-manipulation
  patterns. High-tier skills need Security Engineer review and a human
  approval record before `approved`.

## Component inventory

List every file/dir as a separate risk object (SKILL.md, scripts/,
references/, hooks, MCP refs, agents/, assets). State what was installed
vs. deliberately dropped and why.

## Required checks

- [ ] Provenance: official upstream repo, pinned SHA recorded.
- [ ] License compatible; LICENSE file vendored where required.
- [ ] Frontmatter spec-conformant (`name` == dir name, description
      present, `allowed-tools` in Devin list form).
- [ ] Scan for: network/exfil endpoints, credential access, embedded
      instruction overrides ("ignore previous", "do not tell the user"),
      obfuscated content (base64 blobs), path traversal (`../`).
- [ ] Every bundled script read line-by-line; behavior matches stated
      purpose; no hidden network or filesystem scope.
- [ ] `allowed-tools` is least-privilege for the stated workflow.
- [ ] Description does not duplicate an `em-*` skill's trigger; any
      overlap is resolved by the AGENTS.md precedence note (em-* governs,
      contrib provides depth) and recorded here.
- [ ] No conflict with NN-01..NN-10 or permission tiers; conflicts
      resolved by EM adaptation (documented) or rejection.
- [ ] Egress endpoints declared (default: none).
- [ ] EM adaptations listed explicitly.
