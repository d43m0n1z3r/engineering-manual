# Vetting Record — trl-training

| Field | Value |
|---|---|
| Upstream | https://github.com/huggingface/skills |
| Upstream path | `skills/trl-training` |
| Pinned SHA | `aafb3adfb80951cc90836cc6fd17bb345aa49eef` |
| License | Apache-2.0 (`LICENSE` vendored) |
| Reviewed | 2026-12-01 |
| Reviewer | Devin (agent), pending human spot-check |
| Risk tier | Medium — instructs authoring and running training code |
| Status | approved |

## Component inventory

- `SKILL.md` — TRL post-training reference (SFT, DPO, GRPO, KTO,
  DistillationTrainer, RewardTrainer): trainer/config pairing, dataset
  formats, SFT fields, GRPO reward functions and vLLM modes, CLI flags.
  Prose-only; no bundled scripts, hooks, or MCP references.

## Findings

- Official Hugging Face skills repository; content is API documentation
  in skill form. No network endpoints beyond documentation links, no
  credential access, no instruction-manipulation patterns, no obfuscated
  content on scan.
- Training itself downloads models/datasets from the HF Hub — normal
  package-manager-class fetch; `huggingface_hub` auth is the user's own
  environment, not embedded by the skill.
- No `allowed-tools` upstream; EM adaptation adds least-privilege set
  below.

## EM adaptations

1. Added `allowed-tools: [read, write, edit, exec]` — the workflow
   authors training scripts and runs them; no webfetch/websearch needed.
2. EM's `em-aiml` skill governs lifecycle/eval/risk; this contrib skill
   is *depth* on the TRL API only. Routing precedence: `em-*` governs,
   contrib provides depth (AGENTS.md rule).
3. Retained upstream `license:`/`metadata:` frontmatter; vendored
   `LICENSE` (Apache-2.0 notice preservation).
