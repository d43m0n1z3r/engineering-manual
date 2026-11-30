# Gate Dossiers

Gate dossiers assembled per `workflow/gates/review-procedure.md` and
`templates/gate-dossier.md` are stored here as `<GATE-ID>.md` (for example
`G4.md`).

Rules:

- Check structure with `scripts/check_gate.py <GATE-ID> --dossier <file>`
  before submission — this verifies required content areas only; evidence
  freshness and independent review still apply.
- Record the decision (PASS / CONDITIONAL / REJECT / ESCALATE) in the
  dossier, `STATE.md`, and `LOG/`.
- Restricted evidence is referenced by location, never copied here.
