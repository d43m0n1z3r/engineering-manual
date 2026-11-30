# Updating Curated Skills

Vendored skills are **snapshots pinned to a commit SHA** — they never
auto-update. Every upstream change is a supply-chain event requiring
re-vetting.

## Checking for upstream drift

```bash
python3 scripts/skill_registry.py sync-check            # all skills
python3 scripts/skill_registry.py sync-check <name>     # one skill
```

`sync-check` fetches the upstream repo, compares HEAD against the pinned
SHA, and diffs `SKILL.md` plus every bundled file. Output is advisory —
it does not modify the vendored copy.

## Applying an update

1. Run `sync-check`; review the diff for every changed file, treating
   each bundled component as a separate risk object.
2. Re-run the VETTING-TEMPLATE checks on the new content — especially
   scripts, `allowed-tools`, and any new files.
3. Update the vendored files, bump `pinned_sha` in `registry.json`, and
   update `VETTING.md` (new review date, reviewer, findings).
4. Record the change in `CHANGELOG.md` under `[Unreleased]`.
5. Projects receive updates on their next skills refresh — re-run
   `init_project.py <project> --with-skills --harnesses <same set>
   --profile <same profile>` (idempotent; the managed `AGENTS.md` block
   and skill dirs are updated in place, including the contrib routing
   bullet). Skill changes are per-project approved, never pushed.

## Deprecation

Set `status: "retired"` in `registry.json` when a skill is abandoned
upstream or superseded. Retired skills stop installing but remain in the
repo for audit. `suspended` pauses installation pending re-review.
