#!/usr/bin/env python3
"""Regenerate derived artifacts: task cards, role cards, and TASKS.md.

Task cards are derived from the task tables in workflow/**/README.md and the
phase security files (e.g. 06-security/A-*.md); role cards are derived from the
role catalogue table in agents/roles/README.md; TASKS.md is derived from the
task cards on disk. This is the in-repository generator referenced by
scripts/README.md — run it after editing a source table, then run
``--check`` in CI to detect drift.

Usage:
    python3 scripts/generate_derived.py          # rewrite derived files
    python3 scripts/generate_derived.py --check  # fail if any derived file is stale
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

PHASE_DIRS = {
    "X-KICKOFF": "workflow/kickoff",
    "P01": "workflow/phases/01-discovery-requirements",
    "P02": "workflow/phases/02-architecture",
    "P03": "workflow/phases/03-ui-ux-frontend",
    "P04": "workflow/phases/04-backend-api",
    "P05": "workflow/phases/05-database",
    "P06": "workflow/phases/06-security",
    "P07": "workflow/phases/07-testing-qa",
    "P08": "workflow/phases/08-devops-cicd",
    "P09": "workflow/phases/09-release",
    "P10": "workflow/phases/10-operations",
    "P11": "workflow/phases/11-improvement",
}
PHASE_ORDER = [f"P{i:02d}" for i in range(1, 12)] + ["X-KICKOFF"]

TASK_ID_RE = re.compile(r"^((?:P\d{2}|X-KICKOFF)-T\d{2})$")
BOLD_RE = re.compile(r"\*\*([^*]+)\*\*")


def slugify(text: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")
    return slug


def parse_markdown_tables(path: Path) -> list[dict]:
    """Return [{headers, rows}] for each table in the file."""
    tables: list[dict] = []
    lines = path.read_text(encoding="utf-8").splitlines()
    i = 0
    while i < len(lines):
        line = lines[i].strip()
        if line.startswith("|") and i + 1 < len(lines) and re.match(r"^\|[\s:|-]+\|?\s*$", lines[i + 1].strip()):
            headers = [c.strip() for c in line.strip("|").split("|")]
            rows = []
            i += 2
            while i < len(lines) and lines[i].strip().startswith("|"):
                cells = [c.strip() for c in lines[i].strip().strip("|").split("|")]
                rows.append(cells)
                i += 1
            tables.append({"headers": headers, "rows": rows})
            continue
        i += 1
    return tables


def find_task_row(phase: str) -> dict:
    """Locate the task-table row for every task id in a phase directory."""
    phase_dir = ROOT / PHASE_DIRS[phase]
    found: dict[str, dict] = {}
    for md in sorted(phase_dir.glob("*.md")):
        for table in parse_markdown_tables(md):
            for cells in table["rows"]:
                if not cells:
                    continue
                m = TASK_ID_RE.match(cells[0].strip())
                if not m:
                    continue
                task_id = m.group(1)
                if task_id in found:
                    raise SystemExit(f"duplicate task row for {task_id} in {md}")
                found[task_id] = {
                    "file": md,
                    "headers": table["headers"],
                    "cells": cells,
                }
    return found


def column_map(headers: list[str]) -> dict[str, int]:
    """Map content columns to Task/Execution/Output/Validation labels."""
    mapping = {}
    patterns = [
        ("task", re.compile(r"task|objective|name", re.I)),
        ("execution", re.compile(r"execut|how", re.I)),
        ("output", re.compile(r"output|deliverable|artifact", re.I)),
        ("validation", re.compile(r"valid|accept|verif", re.I)),
    ]
    for idx, header in enumerate(headers[1:], start=1):
        for key, pat in patterns:
            if key not in mapping and pat.search(header):
                mapping[key] = idx
                break
    return mapping


def card_name(task_cell: str) -> str:
    m = BOLD_RE.search(task_cell)
    if m:
        return m.group(1).strip().rstrip(".")
    return task_cell.strip().rstrip(".")


def render_task_card(task_id: str, info: dict) -> str:
    phase = "X-KICKOFF" if task_id.startswith("X-KICKOFF") else task_id.split("-")[0]
    tasks_dir = ROOT / PHASE_DIRS[phase] / "tasks"
    source = info["file"]
    source_rel = source.relative_to(ROOT).as_posix()
    # relative link from tasks/ to the source file inside the same phase dir
    source_href = (Path("..") / source.name).as_posix()
    depth = "../../../" if phase == "X-KICKOFF" else "../../../../"

    cmap = column_map(info["headers"])
    cells = info["cells"]

    def cell(key: str) -> str:
        idx = cmap.get(key)
        return cells[idx] if idx is not None and idx < len(cells) else ""

    headings = [
        ("Task", cmap.get("task", 1)),
        ("Execution", cmap.get("execution", 2)),
        ("Output", cmap.get("output", 3)),
        ("Validation", cmap.get("validation", 4)),
    ]
    heading_lines = []
    for label, idx in headings:
        header = info["headers"][idx] if idx < len(info["headers"]) else ""
        heading_lines.append(f"- {label} column: {header}")

    return f"""# {task_id} — {card_name(cells[1] if len(cells) > 1 else cells[0])}

> Generated from [{source_rel}]({source_href}). This card is a derived
> view of the original task table, not a substitute for the phase guidance.

## Source task and objective

{cell("task")}

## Execution instructions

{cell("execution")}

## Expected outputs

{cell("output")}

## Validation

{cell("validation")}

## Required context and task instantiation

1. Read the [phase or kickoff overview](../README.md) and the
   [source section]({source_href}). The source section may contain
   additional requirements, including authorization prerequisites.
2. Instantiate all 14 task fields using the
   [task execution schema]({depth}agents/protocol/01-task-schema.md). Specify project-specific
   preconditions, inputs, skills, security considerations, failure handling,
   completion conditions, and transition. Do not invent missing facts.
3. Record validation using the
   [evidence standard]({depth}core/04-evidence-standard.md).
4. Request independent review before marking this task verified.

## Source table headings

{chr(10).join(heading_lines)}
"""


def render_role_card(role: str, cells: list[str], headers: list[str]) -> str:
    name = BOLD_RE.search(cells[0])
    display = name.group(1).strip() if name else cells[0].strip()
    return f"""# {display}

> Generated from the [role catalogue](README.md). The catalogue remains
> the authoritative source for this role card.

## Primary responsibilities

{cells[1] if len(cells) > 1 else ""}

## Owned artifacts

{cells[2] if len(cells) > 2 else ""}

## Phases

{cells[3] if len(cells) > 3 else ""}

## Approval authority

{cells[4] if len(cells) > 4 else ""}

## Prohibited actions

{cells[5] if len(cells) > 5 else ""}

## Required references

- [Role skill minimums](../../skills/role-minimums.md)
- [Agent permission tiers](../permission-tiers.md)
- [Task schema](../protocol/01-task-schema.md)
"""


def render_tasks_md(task_ids: list[tuple[str, str]]) -> str:
    lines = [
        "# Task Index",
        "",
        "Task cards are derived from the source manual's task tables.",
        "Read each card's linked phase and source section before execution.",
        "",
    ]
    for phase in PHASE_ORDER:
        ids = sorted(tid for _, tid in task_ids if tid.split("-")[0] == phase or (phase == "X-KICKOFF" and tid.startswith("X-KICKOFF")))
        if not ids:
            continue
        lines.append(f"## {phase}")
        lines.append("")
        for tid in ids:
            card = next(p for p, t in task_ids if t == tid)
            lines.append(f"- [{tid}]({card})")
        lines.append("")
    return "\n".join(lines).rstrip("\n") + "\n"


def collect() -> dict[Path, str]:
    """Compute the full set of derived files and their rendered content."""
    outputs: dict[Path, str] = {}
    card_paths: list[tuple[str, str]] = []  # (card rel path, task id)

    for phase in PHASE_ORDER:
        rows = find_task_row(phase)
        tasks_dir = ROOT / PHASE_DIRS[phase] / "tasks"
        for task_id in sorted(rows):
            info = rows[task_id]
            content = render_task_card(task_id, info)
            path = tasks_dir / f"{task_id}.md"
            outputs[path] = content
            card_paths.append((path.relative_to(ROOT).as_posix(), task_id))

    # Role cards from agents/roles/README.md
    roles_readme = ROOT / "agents" / "roles" / "README.md"
    for table in parse_markdown_tables(roles_readme):
        if "Role" not in table["headers"]:
            continue
        for cells in table["rows"]:
            if not cells or not cells[0].strip().startswith("**"):
                continue
            role_name = BOLD_RE.search(cells[0])
            if not role_name:
                continue
            display = role_name.group(1).strip()
            slug = slugify(display)
            path = ROOT / "agents" / "roles" / f"{slug}.md"
            outputs[path] = render_role_card(display, cells, table["headers"])

    outputs[ROOT / "TASKS.md"] = render_tasks_md(card_paths)
    return outputs


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true", help="fail if derived files are stale")
    args = ap.parse_args()

    outputs = collect()
    stale: list[str] = []
    for path, content in sorted(outputs.items()):
        current = path.read_text(encoding="utf-8") if path.exists() else None
        if current != content:
            stale.append(path.relative_to(ROOT).as_posix())

    if args.check:
        if stale:
            print(f"stale derived files ({len(stale)}); run scripts/generate_derived.py")
            for name in stale[:50]:
                print(f"- {name}")
            return 1
        print(f"derived files are up to date ({len(outputs)} files)")
        return 0

    for path, content in sorted(outputs.items()):
        if not path.exists() or path.read_text(encoding="utf-8") != content:
            path.write_text(content, encoding="utf-8")
    print(f"wrote {len(outputs)} derived files")
    return 0


if __name__ == "__main__":
    sys.exit(main())
