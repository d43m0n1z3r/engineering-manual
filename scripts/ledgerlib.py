#!/usr/bin/env python3
"""Shared parsers for the Engineering Manual project ledger.

Stdlib-only. Understands the Markdown table formats used by
``ledger-template/STATE.md`` and the ledger register files. Imported by the
other scripts in this directory; not meant to be run directly.
"""

from __future__ import annotations

import json
import re
from pathlib import Path

TASK_ID_RE = re.compile(r"^(?:P\d{2}|X-KICKOFF)-T\d{2}$")
GATE_ID_RE = re.compile(r"^G(?:[0-9]|10)$")
EVIDENCE_RE = re.compile(r"\bEVD-\d{3,}\b")
REQ_ID_RE = re.compile(r"\bREQ-(?:F|N|S|P)-\d{3,}\b")

GATE_STATUSES = {
    "NOT_STARTED", "READY", "IN_REVIEW", "APPROVED",
    "CONDITIONAL", "REJECTED", "WAIVED", "BLOCKED",
}
GATE_APPROVED = {"APPROVED", "CONDITIONAL", "WAIVED"}
TASK_STATUSES = {
    "PENDING", "READY", "IN_PROGRESS", "BLOCKED", "IN_REVIEW",
    "VERIFIED", "DONE", "FAILED", "ESCALATED", "CANCELLED",
}
TASK_VERIFIED = {"VERIFIED", "DONE"}
TASK_CLAIMED = {"READY", "IN_PROGRESS", "BLOCKED", "IN_REVIEW", "FAILED", "ESCALATED"}


def rel(path: Path, root: Path) -> str:
    try:
        return path.relative_to(root).as_posix()
    except ValueError:
        return path.as_posix()


def split_row(line: str) -> list[str]:
    """Split a Markdown table row into stripped cell texts."""
    return [c.strip() for c in line.strip().strip("|").split("|")]


def is_separator(line: str) -> bool:
    return bool(re.match(r"^\|[\s:|-]+\|?\s*$", line.strip()))


def iter_tables(lines: list[str]):
    """Yield (headers, rows) for each Markdown table; rows are cell lists."""
    i = 0
    while i < len(lines):
        if lines[i].strip().startswith("|") and i + 1 < len(lines) and is_separator(lines[i + 1]):
            headers = split_row(lines[i])
            rows = []
            i += 2
            while i < len(lines) and lines[i].strip().startswith("|"):
                rows.append(split_row(lines[i]))
                i += 1
            yield headers, rows
            continue
        i += 1


def parse_state_md(path: Path) -> dict:
    """Parse STATE.md into {gates, tasks, blockers, approvals}.

    Each entry is a dict keyed by the table's first column.
    """
    text = path.read_text(encoding="utf-8")
    lines = text.splitlines()
    state: dict = {"gates": {}, "tasks": {}, "blockers": {}, "approvals": {}}

    # Parse each known section independently.
    for headers, rows in _tables_in_section(lines, "Gates"):
        for row in rows:
            if not row:
                continue
            state["gates"][row[0]] = _row_dict(headers, row)
    for headers, rows in _tables_in_section(lines, "Tasks"):
        for row in rows:
            if not row:
                continue
            state["tasks"][row[0]] = _row_dict(headers, row)
    for headers, rows in _tables_in_section(lines, "Blockers"):
        for row in rows:
            if not row:
                continue
            state["blockers"][row[0]] = _row_dict(headers, row)
    for headers, rows in _tables_in_section(lines, "Active approvals and access"):
        for row in rows:
            if not row:
                continue
            state["approvals"][row[0]] = _row_dict(headers, row)
    return state


def _tables_in_section(lines: list[str], heading: str):
    """Yield (headers, rows) for tables inside a '## heading' section."""
    start = None
    for idx, line in enumerate(lines):
        if line.startswith("## ") and line[3:].strip() == heading:
            start = idx + 1
            break
    if start is None:
        return
    end = len(lines)
    for idx in range(start, len(lines)):
        if lines[idx].startswith("## "):
            end = idx
            break
    yield from iter_tables(lines[start:end])


def _row_dict(headers: list[str], row: list[str]) -> dict:
    out = {}
    for i, h in enumerate(headers):
        key = re.sub(r"[^a-z0-9]+", "_", h.lower()).strip("_")
        out[key] = row[i] if i < len(row) else ""
    return out


def find_ledger(project: Path) -> Path:
    """Locate STATE.md for a project directory.

    Accepts a directory containing STATE.md, a directory containing
    ledger/STATE.md, or a direct path to STATE.md.
    """
    if project.is_file():
        return project
    for candidate in (project / "STATE.md", project / "ledger" / "STATE.md"):
        if candidate.exists():
            return candidate
    raise FileNotFoundError(
        f"no STATE.md found under {project} (tried STATE.md and ledger/STATE.md)"
    )


def load_registry(manual_root: Path | None = None) -> dict:
    root = manual_root or Path(__file__).resolve().parents[1]
    path = root / "workflow" / "task-registry.json"
    return json.loads(path.read_text(encoding="utf-8"))
