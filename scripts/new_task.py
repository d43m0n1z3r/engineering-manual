#!/usr/bin/env python3
"""Instantiate a task card into a project ledger task file.

Writes ``<ledger>/TASKS/<task-id>.yaml`` containing the mandatory 14-field
task schema (agents/protocol/01-task-schema.md). Fields that the manual and
registry can determine are prefilled; project-specific facts are left as
``<FILL: ...>`` markers — fill them before execution. The script never
invents preconditions, inputs, or approvals.

Usage:
    python3 scripts/new_task.py P04-T04 --project /path/to/project
    python3 scripts/new_task.py P04-T04 --ledger /path/to/ledger
    python3 scripts/new_task.py --list-ready --project /path/to/project
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ledgerlib  # noqa: E402
import task_readiness  # noqa: E402

FILL = "<FILL: required before execution — do not leave placeholders>"


def ledger_dir_for(args) -> Path:
    if args.ledger:
        p = Path(args.ledger)
        return p if p.is_dir() else p.parent
    if args.project:
        state = ledgerlib.find_ledger(Path(args.project))
        return state.parent
    raise SystemExit("provide --project or --ledger")


def yaml_scalar(value: str) -> str:
    if not value:
        return ""
    if any(ch in value for ch in ':#{}[],&*?|>!%@`"\'') or value != value.strip():
        return '"' + value.replace("\\", "\\\\").replace('"', '\\"') + '"'
    return value


def render_task_yaml(task_id: str, reg_task: dict, card_path: Path) -> str:
    deps = ", ".join(reg_task.get("depends_on", [])) or "none"
    gates = ", ".join(reg_task.get("gate_required", [])) or "none"
    feeds = ", ".join(reg_task.get("feeds_gates", [])) or "none"
    human = reg_task.get("human_approval") or "none recorded"
    skills = ", ".join(str(s) for s in reg_task.get("skills", [])) or "per role-minimums"

    lines = [
        f"task_id: {task_id}",
        f"name: {yaml_scalar(reg_task.get('name', task_id))}",
        "objective: >",
        f"  {FILL}",
        "preconditions:",
        f"  - {FILL} (registry depends_on: {deps}; gate_required: {gates})",
        "required_inputs:",
        f"  - {FILL} (card: {card_path})",
        f"required_skills: [{skills}]",
        "execution_instructions:",
        f"  - 1. {FILL} — follow {reg_task.get('card', card_path)} and its source phase file",
        f"tools_resources: [{FILL}]",
        "security_considerations:",
        f"  - {FILL} (see phase security sections and checklists)",
        "expected_outputs:",
        f"  - {FILL}",
        "validation_criteria:",
        f"  - {FILL} — card validation: {reg_task.get('validation', '')}",
        "completion_conditions:",
        "  - validation passed AND evidence recorded AND reviewed by independent agent AND handoff written",
        "failure_handling:",
        f"  - {FILL} — max 3 fix/rerun cycles then escalate; design gaps go to the owning authority",
        f"next: [{feeds}]  # feeds_gates={feeds}; transition per phase README",
        "",
        "# Registry metadata (do not edit):",
        f"#   role: {reg_task.get('role')}",
        f"#   roles: {', '.join(reg_task.get('roles', []))}",
        f"#   human_approval: {human}",
        "# After filling, update ledger STATE.md and record the claim in LOG/.",
    ]
    return "\n".join(lines) + "\n"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("task_id", nargs="?", help="task ID, e.g. P04-T04")
    ap.add_argument("--project", help="project dir containing STATE.md or ledger/STATE.md")
    ap.add_argument("--ledger", help="ledger directory or STATE.md path")
    ap.add_argument("--list-ready", action="store_true", help="print READY tasks and exit")
    args = ap.parse_args()

    ledger = ledger_dir_for(args)
    state_path = ledgerlib.find_ledger(ledger)
    state = ledgerlib.parse_state_md(state_path)
    verified = {t for t, r in state["tasks"].items() if r.get("status", "").upper() in ledgerlib.TASK_VERIFIED}
    claimed = {t for t, r in state["tasks"].items() if r.get("status", "").upper() in ledgerlib.TASK_CLAIMED}
    gates = {g for g, r in state["gates"].items() if r.get("status", "").upper() in ledgerlib.GATE_APPROVED}

    reg = ledgerlib.load_registry()
    tasks = {t["id"]: t for t in reg["tasks"]}

    if args.list_ready:
        for tid, t in tasks.items():
            if tid in verified or tid in claimed:
                continue
            missing_deps = [d for d in t.get("depends_on", []) if d not in verified]
            missing_gates = [g for g in t.get("gate_required", []) if g not in gates]
            if not missing_deps and not missing_gates:
                print(f"{tid}\t{t.get('name', '')}\trole={t.get('role')}")
        return 0

    if not args.task_id:
        ap.error("task_id is required unless --list-ready")
    task_id = args.task_id
    if task_id not in tasks:
        print(f"unknown task id {task_id}; known ids are in workflow/task-registry.json", file=sys.stderr)
        return 2

    reg_task = tasks[task_id]
    manual_root = Path(__file__).resolve().parents[1]
    card_path = manual_root / reg_task["card"]
    if not card_path.exists():
        print(f"card file missing: {reg_task['card']}", file=sys.stderr)
        return 2

    tasks_dir = ledger / "TASKS"
    tasks_dir.mkdir(parents=True, exist_ok=True)
    out = tasks_dir / f"{task_id}.yaml"
    if out.exists():
        print(f"{out} already exists; not overwriting", file=sys.stderr)
        return 2
    out.write_text(render_task_yaml(task_id, reg_task, reg_task["card"]), encoding="utf-8")
    print(f"wrote {out}")
    print("Next: fill every <FILL: ...> marker, update STATE.md (claim the task), and log in LOG/.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
