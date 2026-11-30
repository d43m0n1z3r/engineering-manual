# Vetting Record — cvss-scoring

| Field | Value |
|---|---|
| Upstream | https://github.com/trailofbits/skills |
| Upstream path | `plugins/cvss-scoring/skills/cvss-scoring` |
| Pinned SHA | `149d7b21f4067765b82e67029730b42d228ef4b4` |
| License | CC-BY-SA-4.0 (repo-level; LICENSE vendored) |
| Reviewed | 2026-12-01 |
| Reviewer | Devin (agent), pending human spot-check |
| Risk tier | Low — read-only scoring guide |
| Status | approved |

## Component inventory

- `SKILL.md` — CVSS v4.0 vector production guide; explicitly refuses
  non-vulnerability input and directs scoring to the FIRST.org calculator
  (no numeric computation, no fabricated metrics — aligns with NN-06).
- `references/metrics.md`, `references/examples.md` — metric definitions
  and worked examples; prose only.
- `.calcifier/recipe.py` — **removed at vendoring**: imports the
  `calcifier` package which is not part of the Agent Skills spec and is
  unavailable in project environments; it is ToB's internal eval harness,
  not skill functionality.

## Findings

- No network calls in retained content (the FIRST.org calculator is a
  user-facing link, not an agent fetch).
- Strong anti-hallucination properties: explicit refusal cases,
  "do not fabricate metrics," version-mismatch surfacing — compatible
  with NN-06.
- `allowed-tools` normalized `- Read` → `- read`.

## EM adaptations

1. `allowed-tools` lowercased to Devin tool names.
2. `.calcifier/recipe.py` dropped (dead dependency; see above).
