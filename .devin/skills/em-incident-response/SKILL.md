---
name: em-incident-response
description: Run a security or operational incident under the IR plan — triage, evidence preservation, containment, recovery, and blameless post-incident review per P06-T12 and P10-T06
argument-hint: "<incident description or alert reference>"
allowed-tools:
  - read
  - grep
  - glob
  - exec
  - edit
  - write
---

Execute incident response under the Engineering Manual. This
operationalizes P06-T12 (incident response readiness) during live
incidents and P10-T06 (incident management) for the lifecycle. The IR
plan in the project ledger is the authority — this skill executes it,
it does not improvise one.

Setup tokens: `{MANUAL}` = Engineering Manual root (`.` inside the manual
repo), `{LEDGER}` = project ledger directory. If `{MANUAL}`/`{LEDGER}` appear literally, this copy was installed without token substitution (e.g. via `npx skills add` or a plugin). Locate the Engineering Manual checkout (a directory containing `manifest.json` and `AGENTS.md`), or run `python3 <manual>/scripts/init_project.py <project> --with-skills` to install substituted copies, then restart the skill.

## Inputs to read first

- `{LEDGER}/STATE.md` and the project's **IR plan** (roles, severity
  definitions, communication paths, containment options per scenario —
  produced under P06-T12). If no IR plan exists, this is a readiness
  gap: escalate and run P06-T12 first; do not invent severity levels.
- `{MANUAL}/templates/incident.md` for the incident record format.
- `{MANUAL}/checklists/operations.md` and
  `{MANUAL}/agents/roles/security-engineer.md` /
  `penetration-tester.md` for the responders' authority boundaries.
- `{MANUAL}/core/04-evidence-standard.md` — incident evidence is
  Restricted by default.

## Workflow

### 1. Detect and triage

- Capture the alert/signal as received: timestamp, source, raw content.
  Do not paraphrase away details — the raw artifact is evidence.
- Answer triage questions in order: Is this real (vs. noise/test)?
  What is affected (systems, data classes, tenants)? Is it ongoing?
  What is the blast radius so far?
- Assign severity per the IR plan's definitions. When between levels,
  choose the higher and downgrade later with rationale — under-triage
  is the expensive error.

### 2. Declare and preserve evidence FIRST

- Declare the incident to the IC (Incident Commander) and open the
  incident record from `{MANUAL}/templates/incident.md` in the ledger.
- **Before containment:** preserve volatile evidence in the order the
  IR plan specifies (memory → network connections → process list →
  disk). Containment destroys evidence; a contained incident you cannot
  investigate is worse than a contained one you can.
- Restrict incident artifacts to Restricted storage; chain of custody
  notes on every copy (who, when, hash).

### 3. Contain → eradicate → recover

- Execute the containment option the IR plan names for this scenario
  (revoke tokens, rotate keys, isolate host, disable account, block IP,
  feature-flag off). Prefer the least-destructive effective action.
- Verify containment worked — an unverified "contained" is still
  ongoing. Record the verification output.
- Eradicate the root cause; recover service via the documented restore
  path (never ad-hoc). Validate integrity after restore.
- Every action gets a timeline entry: timestamp, actor, action, result.
  The timeline is the PIR's skeleton — write it as you go, not after.

### 4. Communicate within authority

- Internal comms per the IR plan's paths and cadence.
- **External communication, regulatory notification, and customer
  messaging are human-owned** (P06-T12, NN-04). Prepare the draft;
  the human authority sends it. Privacy/legal duties flagged in the IR
  plan take precedence over engineering convenience.
- If the incident involves agent tooling or model endpoints, apply the
  agent-ecosystem checklist — an agent may be part of the attack
  surface or the responder.

### 5. Post-incident review

- Sev1/Sev2 require a PIR within 5 business days (P10-T06 validation);
  Sev3 within the plan's window. Blameless format: contributing
  factors, not blame.
- Action items are tracked to closure in the ledger — an PIR whose
  actions never land is a finding for the next audit.
- Feed lessons back: IR plan updates, detection gaps → P10 monitoring
  tasks, runbook fixes → change control.

## Hard rules

- Evidence preservation precedes containment. Always.
- Stop conditions and scope limits apply even mid-incident; an
  out-of-scope discovery is escalated, not exploited (NN-02).
- Never paste secrets, PII, or exploit detail into open tickets or
  chat — Restricted storage only (NN-03/NN-09).
- Recovery claims require verification output, not intent (NN-01).
