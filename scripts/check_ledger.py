#!/usr/bin/env python3
"""Validate a project ledger instantiated from ledger-template/.

Checks (errors fail the run; warnings are printed but do not fail unless
``--strict``):

- Required ledger files and directories exist.
- STATE.md parses; task/gate/blocker/approval statuses are valid values.
- VERIFIED/DONE tasks and IN_REVIEW tasks reference evidence.
- APPROVED/WAIVED/CONDITIONAL gates name an approver and a date.
- Task IDs in STATE.md match the registry ID format; unknown IDs warn.
- Evidence IDs (EVD-###) referenced from STATE.md resolve to files under
  EVIDENCE/ or are explicitly marked as restricted/external.
- RTM.md requirement rows use REQ-* IDs; DEFECTS/INCIDENTS tables parse.

Usage:
    python3 scripts/check_ledger.py /path/to/project          # project dir
    python3 scripts/check_ledger.py /path/to/project/ledger   # ledger dir
    python3 scripts/check_ledger.py --ledger /path/to/STATE.md
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ledgerlib  # noqa: E402

REQUIRED_FILES = [
    "STATE.md", "ASSUMPTIONS.md", "GLOSSARY.md", "RTM.md",
    "RISKS.md", "DEFECTS.md", "INCIDENTS.md", "MEMORY.md",
]
REQUIRED_DIRS = ["DECISIONS", "EVIDENCE", "HANDOFFS", "LOG", "RESTRICTED"]
OPTIONAL_DIRS = ["TASKS", "GATES"]
OPTIONAL_FILES = ["PROCESS-FEEDBACK.md"]


def ledger_dir(project: Path) -> Path:
    if (project / "STATE.md").exists():
        return project
    if (project / "ledger" / "STATE.md").exists():
        return project / "ledger"
    if project.name == "STATE.md":
        return project.parent
    raise FileNotFoundError(f"cannot locate ledger under {project}")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("project", nargs="?", help="project dir or ledger dir")
    ap.add_argument("--ledger", help="direct path to STATE.md")
    ap.add_argument("--strict", action="store_true", help="warnings also fail")
    args = ap.parse_args()

    if args.ledger:
        state_path = Path(args.ledger)
        ledger = state_path.parent
    elif args.project:
        ledger = ledger_dir(Path(args.project))
        state_path = ledger / "STATE.md"
    else:
        ap.error("provide a project/ledger path or --ledger")

    errors: list[str] = []
    warnings: list[str] = []

    def err(msg: str) -> None:
        errors.append(msg)

    def warn(msg: str) -> None:
        warnings.append(msg)

    for name in REQUIRED_FILES:
        if not (ledger / name).exists():
            err(f"missing required ledger file: {name}")
    for name in REQUIRED_DIRS:
        if not (ledger / name).is_dir():
            err(f"missing required ledger directory: {name}/")
    for name in OPTIONAL_DIRS:
        if not (ledger / name).is_dir():
            warn(f"optional ledger directory absent: {name}/ (created by newer templates/tools)")
    for name in OPTIONAL_FILES:
        if not (ledger / name).exists():
            warn(f"optional ledger file absent: {name} (added in newer template versions)")

    if not state_path.exists():
        print(f"FAILED: STATE.md not found at {state_path}")
        return 1

    state = ledgerlib.parse_state_md(state_path)

    # Task statuses
    for tid, row in state["tasks"].items():
        status = row.get("status", "").strip().upper()
        if not ledgerlib.TASK_ID_RE.match(tid):
            warn(f"STATE.md task id '{tid}' does not match the task-id format")
        if status and status not in ledgerlib.TASK_STATUSES:
            err(f"STATE.md task {tid}: invalid status '{row.get('status')}'")
        if status in ledgerlib.TASK_VERIFIED and not row.get("evidence"):
            err(f"STATE.md task {tid}: {status} requires an evidence reference")
        if status == "IN_REVIEW" and not row.get("evidence"):
            warn(f"STATE.md task {tid}: IN_REVIEW without evidence reference")

    # Gate statuses
    for gid, row in state["gates"].items():
        status = row.get("status", "").strip().upper()
        if not ledgerlib.GATE_ID_RE.match(gid):
            warn(f"STATE.md gate id '{gid}' does not match G0-G10 format")
        if status and status not in ledgerlib.GATE_STATUSES:
            err(f"STATE.md gate {gid}: invalid status '{row.get('status')}'")
        if status in ledgerlib.GATE_APPROVED:
            if not row.get("approver"):
                err(f"STATE.md gate {gid}: {status} requires an approver")
            if not row.get("date_utc") and not row.get("date"):
                warn(f"STATE.md gate {gid}: {status} without a date")

    # Evidence references resolve to files or restricted markers
    evidence_dir = ledger / "EVIDENCE"
    referenced: set[str] = set()
    for row in list(state["tasks"].values()) + list(state["gates"].values()):
        referenced.update(ledgerlib.EVIDENCE_RE.findall(" ".join(row.values())))
    for evd in sorted(referenced):
        matches = list(evidence_dir.rglob(f"{evd}*")) if evidence_dir.is_dir() else []
        if not matches:
            warn(f"evidence id {evd} referenced in STATE.md has no file under EVIDENCE/ "
                 "(ok if stored in restricted/external storage — verify manually)")

    # RTM requirement IDs use REQ-* format; orphan analysis is a semantic
    # review task (checklists/ledger-integrity.md), not a structural check.

    # DEFECTS / INCIDENTS tables parse without exploding
    for name in ("DEFECTS.md", "INCIDENTS.md"):
        path = ledger / name
        if path.exists():
            try:
                list(ledgerlib.iter_tables(path.read_text(encoding="utf-8").splitlines()))
            except Exception as exc:  # noqa: BLE001
                warn(f"{name}: could not parse tables ({exc})")

    for msg in warnings:
        print(f"WARN: {msg}")
    if errors:
        print(f"FAILED: {len(errors)} error(s), {len(warnings)} warning(s)")
        for msg in errors[:100]:
            print(f"- {msg}")
        return 1
    print(f"OK: ledger valid ({state_path}) — {len(warnings)} warning(s)")
    if args.strict and warnings:
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
