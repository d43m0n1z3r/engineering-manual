---
name: em-code-review
description: Risk-first code review of a diff, PR, or commit — design, security, and test-coverage analysis against the manual's review checklist, with severity-rated findings and recorded evidence
argument-hint: "<PR number, commit range, or branch to review>"
allowed-tools:
  - read
  - grep
  - glob
  - exec
---

Perform a structured code review under the Engineering Manual. This
operationalizes the review half of P08-T01 (Git workflow, branching, PRs,
review) and the security-review expectations of P06-T01, using
`{MANUAL}/checklists/code-review.md` as the item source. The output is a
verdict with severity-rated findings — not a summary.

Setup tokens: `{MANUAL}` = Engineering Manual root (`.` inside the manual
repo), `{LEDGER}` = project ledger directory. If `{MANUAL}`/`{LEDGER}` appear literally, this copy was installed without token substitution (e.g. via `npx skills add` or a plugin). Locate the Engineering Manual checkout (a directory containing `manifest.json` and `AGENTS.md`), or run `python3 <manual>/scripts/init_project.py <project> --with-skills` to install substituted copies, then restart the skill.

## Inputs to read first

- `{LEDGER}/STATE.md`, the task card for the change (check
  `workflow/task-registry.json` for `gate_required`/`human_approval`), and
  `{MANUAL}/checklists/code-review.md` (the item source — every applicable
  item must be dispositioned).
- `{MANUAL}/agents/protocol/12-fast-track.md` — classify the change size
  first; trivial changes still get a review pass but a lighter one.
- `{MANUAL}/core/04-evidence-standard.md` for how the verdict is recorded.

## Workflow

### 1. Scope the review

- Resolve the diff: `git diff <base>...<head>`, `gh pr diff <N>`, or the
  commit range given. Record base/head SHAs in the review notes.
- List changed files and classify: docs-only, config, code, migrations,
  security-sensitive paths (auth, crypto, tenant scoping, payments —
  CODEOWNERS paths need the security-aware pass regardless of size).
- Read the *surrounding* code for every changed function — a diff hunk
  without context misses the bug the change interacts with. For large
  diffs, prioritize by risk: authN/authZ → injection → crypto/secrets →
  tenant isolation → data integrity → concurrency → everything else.

### 2. Analyze against the checklist

Walk `checklists/code-review.md` section by section (Design, Security,
Quality, plus Tests). For each applicable item record PASS / FAIL /
N-A with a one-line basis. Non-applicable items are N-A with a reason —
never silently skip.

Security items that must be verified in the diff, not assumed:

- Inputs validated server-side (type, length, range, allowlist).
- Queries parameterized; output encoded per context.
- Object-level authZ present and the tenant ID is not client-supplied.
- Mass-assignment prevented (DTO allowlist); no secrets in code, config,
  or logs; vetted crypto only.
- New dependencies flagged for the supply-chain review.
- Rate/resource limits and timeouts on new outbound calls.

### 3. Check what the change could break

- **Blast radius:** find callers of every changed public function/type —
  `grep`/`rg` for usages; a signature or semantics change with unupdated
  callers is a finding even if tests pass.
- **Test coverage of the diff:** identify modified code paths with no
  test exercising them. New behavior without a test is at minimum a
  SHOULD-FIX.
- **Re-introduced bugs:** `git log -p`/`git blame` on touched lines —
  check whether the diff reverts a previous fix.
- **Idempotency and retries:** operations retried by callers must be
  safe to repeat.

### 4. Verify, don't trust

- Run the project's test suite for the touched area if executable
  (`pytest`, `npm test`, etc.). A review that didn't run tests says so.
- If the change claims a fix, reproduce the original failure mode
  mentally or with a command — confirm the diff actually closes it.

### 5. Verdict and findings

Produce the review record:

- **Verdict:** APPROVE / REQUEST-CHANGES / BLOCK, with the checklist
  disposition counts.
- **Findings** ordered by severity (Blocker / High / Medium / Low),
  each with: file:line, the violated checklist item, why it matters
  (attack scenario or failure mode), and the requested change.
- **Explicit non-findings:** risks you checked and cleared — reviewers
  must show coverage, not just problems.
- Record the review per `{MANUAL}/core/04-evidence-standard.md`; for
  security-relevant findings use `{MANUAL}/templates/vulnerability.md`
  and restricted storage when exploit detail is sensitive.

## Hard rules

- Never approve your own diff or a diff you authored in this session —
  independent review is a manual requirement (NN on self-approval).
- A passing CI pipeline does not substitute for reading the diff;
  conversely, style nits are not findings — cite the checklist item or
  drop it.
- Do not modify the code under review. Review output only; fixes are a
  separate change.
- Findings about secrets or exploitable issues go to the restricted
  register, never into tickets or chat (NN-03/NN-09).
