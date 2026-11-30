# Vetting Record — differential-review

| Field | Value |
|---|---|
| Upstream | https://github.com/trailofbits/skills |
| Upstream path | `plugins/differential-review/skills/differential-review` |
| Pinned SHA | `149d7b21f4067765b82e67029730b42d228ef4b4` |
| License | CC-BY-SA-4.0 (repo-level; LICENSE vendored) — share-alike applies to this skill's content only |
| Reviewed | 2026-12-01 |
| Reviewer | Devin (agent), pending human spot-check |
| Risk tier | Medium — review methodology + `exec` (git/blame) |
| Status | approved |

## Component inventory (each treated as separate risk object)

- `SKILL.md` — review methodology; risk-first workflow, rationalization
  table, codebase-size strategy.
- `methodology.md`, `patterns.md`, `reporting.md`, `adversarial.md` —
  reference prose; no executable content.
- `agents/openai.yaml` — upstream agent binding; **not installed** (not
  part of the Agent Skills spec; EM uses role cards instead).
- `assets/trail-of-bits-mark.svg` — branding asset; **not installed**.

## Findings

- No network calls, no credential access, no instruction-manipulation
  patterns found on scan (grep for exfil/injection indicators: clean).
- `allowed-tools` normalized from Claude scalar form to Devin list form
  (read/write/grep/glob/exec) — EM adaptation.
- Content complements `em-code-review`: this skill is the deep
  diff-analysis methodology; `em-code-review` remains the governance
  wrapper (checklist disposition, verdict, evidence). No rule conflicts
  with NN-01..NN-10 — the skill's "always write a report" aligns with the
  evidence standard.
- Egress: none declared; git commands are local.

## EM adaptations

1. `allowed-tools` converted to Devin YAML list form.
2. Dropped `agents/openai.yaml` and `assets/` (non-spec, nonessential).
