# Agent Ecosystem Checklist

Use before enabling agent skills, MCP servers, plugins, hooks, A2A peers, or
external model/tool endpoints, and after any change to them. Record Result
as Pass / Fail / N-A (N-A needs justification) and cite evidence per
`checklists/README.md`.

| # | Item | Result | Evidence |
|---|---|---|---|
| 1 | Tooling Register entry exists with source, version/SHA, owner, permissions, egress, and status | | |
| 2 | Provenance reviewed: official source, signed package, or documented fork | | |
| 3 | Version pinned to commit SHA, immutable tag, or digest | | |
| 4 | Permissions are least-privilege; no wildcard scopes or token passthrough | | |
| 5 | Dependencies inventoried and reviewed | | |
| 6 | Network egress endpoints explicit and approved | | |
| 7 | Tool descriptions/schemas/return values treated as untrusted input | | |
| 8 | No secrets or Restricted data required for normal operation | | |
| 9 | Data classification decided before sending data to the tool/endpoint | | |
| 10 | Approval recorded for installation/enablement and for material changes | | |
| 11 | Sandbox/restriction applied where supported | | |
| 12 | Removal/disable procedure tested | | |
| 13 | Logging captures tool name, destination class, data class, decision, and approval ref | | |
| 14 | Change-detection/rug-pull monitoring configured or scheduled | | |
| 15 | External skills enter only via `contrib/skills/` registry (approved status, pinned SHA, VETTING.md present) | | |
