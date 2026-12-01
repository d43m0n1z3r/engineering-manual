# Vetting Record — huggingface-trackio

| Field | Value |
|---|---|
| Upstream | https://github.com/huggingface/skills |
| Upstream path | `skills/huggingface-trackio` |
| Pinned SHA | `aafb3adfb80951cc90836cc6fd17bb345aa49eef` |
| License | Apache-2.0 (`LICENSE` vendored) |
| Reviewed | 2026-12-01 |
| Reviewer | Devin (agent), pending human spot-check |
| Risk tier | High — optional sync of training metrics to HF Spaces (network egress); auto-created Spaces are public by default per upstream docs |
| Status | proposed |

## Component inventory

- `SKILL.md` — Trackio experiment-tracking workflow: Python logging API,
  alerting, CLI retrieval, HF Space dashboard sync.
- `references/logging_metrics.md`, `references/alerts.md`,
  `references/retrieving_metrics.md` — API/CLI reference; webhook URLs
  (Slack/Discord) appear only as user-supplied examples.

## Findings

- Official Hugging Face skills repository; no instruction-manipulation
  patterns, no obfuscated content, no credential access on scan.
- **Held at `proposed`, not `approved`**: the Space-sync path sends
  training metrics to a third-party service, and upstream documents that
  auto-created Spaces are **public by default**. Per
  `contrib/skills/VETTING-TEMPLATE.md`, network-egress skills need
  Security Engineer review and a human approval record before approval.
- Before approval, EM adaptation should add explicit guidance: pass
  `private=True` for non-public metrics, declare the HF Space endpoint as
  an egress surface in the project data-classification review, and keep
  metric names/labels free of Restricted data.

## EM adaptations (pending approval)

1. `allowed-tools: [read, write, edit, exec]` added upstream-missing.
2. Registry `profiles: ["full"]` only — experiment tracking is a
   full-profile concern.
3. Vendored `LICENSE` (Apache-2.0).
