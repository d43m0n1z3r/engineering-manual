#!/usr/bin/env python3
"""Check a gate dossier against the manual's gate review procedure.

Verifies that a dossier file (see templates/gate-dossier.md and
workflow/gates/review-procedure.md) contains the required content areas
before submission. This is a structural check — it cannot verify evidence
truthfulness; independent review still applies.

Usage:
    python3 scripts/check_gate.py G4 --dossier path/to/G4-dossier.md
    python3 scripts/check_gate.py G4 --project /path/to/project --dossier ledger/GATES/G4.md
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

# Required content signals, mapped to the review-procedure dossier list.
REQUIRED_SECTIONS = [
    ("gate identification", re.compile(r"gate\s*id|gate:\s*G\d+|## .*G\d+", re.I)),
    ("evidence index", re.compile(r"evidence|EVD-", re.I)),
    ("criteria checklist", re.compile(r"criteria|acceptance|checklist", re.I)),
    ("waivers", re.compile(r"waiver|waiv", re.I)),
    ("open risks/defects/vulns", re.compile(r"risk|defect|vulnerab|finding", re.I)),
    ("human approvals", re.compile(r"approv", re.I)),
    ("reviewer independence", re.compile(r"independen|reviewer", re.I)),
]


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("gate", help="gate id, e.g. G4 or G10")
    ap.add_argument("--dossier", required=True, help="path to the dossier markdown file")
    args = ap.parse_args()

    gate = args.gate.upper()
    if not re.fullmatch(r"G(?:[0-9]|10)", gate):
        print(f"invalid gate id {args.gate}", file=sys.stderr)
        return 2

    dossier = Path(args.dossier)
    if not dossier.exists():
        print(f"dossier not found: {dossier}", file=sys.stderr)
        return 2
    text = dossier.read_text(encoding="utf-8")

    errors: list[str] = []
    for label, pat in REQUIRED_SECTIONS:
        if not pat.search(text):
            errors.append(f"missing required dossier content: {label}")

    if gate not in text:
        errors.append(f"dossier does not reference gate id {gate}")

    # ★ critical criteria cannot be waived by agents — flag waivers for review
    if re.search(r"waiv", text, re.I) and re.search(r"\b(agent|model)\b.{0,40}waiv", text, re.I | re.S):
        errors.append("possible agent-issued waiver; only the named approval authority may waive (NN-05)")

    if errors:
        print(f"FAILED: {len(errors)} issue(s) in {dossier}")
        for e in errors:
            print(f"- {e}")
        return 1
    print(f"OK: dossier {dossier} covers required content areas for {gate}")
    print("Note: this is a structural check only — evidence freshness and "
          "independent review are still required (workflow/gates/review-procedure.md).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
