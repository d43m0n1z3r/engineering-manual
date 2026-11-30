## 8.12a Fast-track path for trivial changes

Full task instantiation exists to make non-trivial work auditable. A small
set of changes may use the fast-track path, which reduces ceremony but never
reduces evidence, authorization, or security criteria.

### Qualifies for fast-track

- Documentation, comments, and typo/formatting fixes.
- Configuration changes that stay within existing, approved patterns.
- Dependency patch-version bumps with no API or behavior change.
- Re-running a failed pipeline or regenerating a derived artifact
  (`scripts/generate_derived.py`, `build_task_registry.py`).

### Does NOT qualify (use the full 14-field task schema)

- Anything touching authentication, authorization, cryptography, secrets,
  data models/migrations, API contracts, CI/CD permissions, deployment or
  rollback logic, or production behavior.
- Anything that would feed a gate as a deliverable (release notes content,
  sign-off evidence) — attach the evidence to the gate dossier instead.
- Anything the human requester is unsure about — when in doubt, full track.

### Fast-track obligations (all still apply)

1. Record a dated entry in `LOG/` naming the change, the files touched, and
   the checks run.
2. Run the relevant verification (build, tests, lint, link check) and keep
   the output as evidence — "it was a small change" is not evidence (NN-01).
3. Update `STATE.md`/`RTM.md` when the change is user-visible or
   requirement-bearing.
4. No gate is waived by fast-track; only the gate's approval authority can
   grant a time-boxed waiver (NN-05).
5. If review shows the change was misclassified, convert it to a full task
   and record the misclassification in `PROCESS-FEEDBACK.md`.

### Exit criteria

The change is verified when its checks pass with recorded output and the
LOG/STATE updates are written. Independent review is still required before
VERIFIED status for anything beyond pure documentation typos.
