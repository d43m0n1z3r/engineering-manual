# Vetting Record — webapp-testing

| Field | Value |
|---|---|
| Upstream | https://github.com/anthropics/skills |
| Upstream path | `skills/webapp-testing` |
| Pinned SHA | `e4bb5d960d87126ff3b3a8af1a104b7db67560ba` |
| License | Apache-2.0 (`LICENSE.txt` vendored) |
| Reviewed | 2026-12-01 |
| Reviewer | Devin (agent), pending human spot-check |
| Risk tier | Medium — bundles executable scripts (`exec`) |
| Status | approved |

## Component inventory

- `SKILL.md` — Playwright-based local webapp testing workflow;
  decision tree, server lifecycle guidance.
- `scripts/with_server.py` — reviewed: starts/stops user-specified local
  dev servers on localhost ports, waits for readiness, runs a command.
  Localhost-only (`socket.create_connection(('localhost', port))`), no
  network egress, no credential access. Executes whatever command the
  agent passes — acceptable under `exec` permission tier; the skill text
  correctly instructs `--help`-first usage.
- `examples/*.py` — three small Playwright examples; reviewed, benign.

## Findings

- Requires `playwright` Python package at runtime — environment
  dependency, noted for project setup (not auto-installed by EM).
- No secrets, no external endpoints, no instruction-manipulation
  patterns found on scan.
- No `allowed-tools` upstream; EM adaptation adds `read` + `exec`.

## EM adaptations

1. Added `allowed-tools: [read, exec]` (field absent upstream).
2. Added `compatibility:` frontmatter declaring the Playwright runtime
   requirement (Agent Skills spec field, absent upstream).
3. Retained `LICENSE.txt` (Apache-2.0 requires notice preservation).
