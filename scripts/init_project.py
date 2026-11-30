#!/usr/bin/env python3
"""Initialize a project under the Engineering Manual.

Copies ``ledger-template/`` into the target project, creates the operational
directories (``TASKS/``, ``GATES/``), writes a ``.gitignore`` for generated or
restricted paths, and optionally installs the ``em-*`` Devin skills into
``.devin/skills/`` with ``{MANUAL}``/``{LEDGER}`` tokens substituted for the
target layout.

Usage:
    python3 scripts/init_project.py /path/to/project
    python3 scripts/init_project.py /path/to/project --ledger workspace/ledger
    python3 scripts/init_project.py /path/to/project --with-devin-skills \
        --manual /path/to/engineering-manual

The script refuses to overwrite an existing STATE.md unless --force is given.
"""

from __future__ import annotations

import argparse
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TEMPLATE = ROOT / "ledger-template"
SKILLS_SRC = ROOT / ".devin" / "skills"


def copy_template(target_ledger: Path, force: bool) -> None:
    state = target_ledger / "STATE.md"
    if state.exists() and not force:
        raise SystemExit(f"{state} already exists; pass --force to overwrite the ledger")
    target_ledger.mkdir(parents=True, exist_ok=True)
    for item in TEMPLATE.iterdir():
        dest = target_ledger / item.name
        if item.is_dir():
            if dest.exists():
                continue
            shutil.copytree(item, dest)
        else:
            shutil.copy2(item, dest)
    for extra in ("TASKS", "GATES"):
        (target_ledger / extra).mkdir(exist_ok=True)


def update_gitignore(project: Path, ledger_name: str) -> None:
    gi = project / ".gitignore"
    existing = gi.read_text(encoding="utf-8") if gi.exists() else ""
    lines = existing.splitlines()
    prefix = "" if ledger_name == "." else f"{ledger_name}/"
    wanted = [f"{prefix}RESTRICTED/", "graphify-out/"]
    missing = [w for w in wanted if w not in lines]
    if not missing:
        return
    with gi.open("a", encoding="utf-8") as fh:
        if existing and not existing.endswith("\n"):
            fh.write("\n")
        fh.write("\n# Engineering Manual\n")
        for w in missing:
            fh.write(f"{w}\n")


def install_skills(project: Path, manual_root: Path, ledger_dir_name: str) -> list[Path]:
    """Copy em-* skills into <project>/.devin/skills with token substitution."""
    if not SKILLS_SRC.is_dir():
        raise SystemExit(f"skills template dir missing: {SKILLS_SRC}")

    # Path from each installed skill dir back to the manual root, relative to
    # the project root when possible.
    skills_dest_root = project / ".devin" / "skills"
    try:
        manual_token = Path(manual_root.resolve()).relative_to(project.resolve()).as_posix()
    except ValueError:
        manual_token = Path(manual_root.resolve()).as_posix()  # absolute fallback
    if manual_token == ".":
        manual_token = "."

    written: list[Path] = []
    for skill_dir in sorted(SKILLS_SRC.iterdir()):
        if not skill_dir.is_dir():
            continue
        for src in skill_dir.rglob("*"):
            if not src.is_file():
                continue
            rel = src.relative_to(SKILLS_SRC)
            dest = skills_dest_root / rel
            dest.parent.mkdir(parents=True, exist_ok=True)
            text = src.read_text(encoding="utf-8")
            text = text.replace("{MANUAL}", manual_token)
            text = text.replace("{LEDGER}", ledger_dir_name)
            dest.write_text(text, encoding="utf-8")
            written.append(dest)
    return written


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("project", help="target project directory (created if needed)")
    ap.add_argument("--ledger", default="ledger", help="ledger dir name relative to project (default: ledger)")
    ap.add_argument("--manual", default=str(ROOT), help="path to the Engineering Manual root")
    ap.add_argument("--with-devin-skills", action="store_true", help="install em-* skills into .devin/skills/")
    ap.add_argument("--force", action="store_true", help="overwrite an existing ledger")
    args = ap.parse_args()

    project = Path(args.project).resolve()
    project.mkdir(parents=True, exist_ok=True)
    ledger = project / args.ledger
    manual_root = Path(args.manual).resolve()
    if not (manual_root / "manifest.json").exists():
        raise SystemExit(f"{manual_root} does not look like an Engineering Manual root (no manifest.json)")

    copy_template(ledger, args.force)
    update_gitignore(project, args.ledger)
    print(f"ledger initialized at {ledger}")

    if args.with_devin_skills:
        written = install_skills(project, manual_root, args.ledger)
        print(f"installed {len(written)} skill files under {project / '.devin' / 'skills'}")

    print("\nNext steps:")
    print(f"  1. python3 {manual_root}/scripts/check_ledger.py {project}")
    print(f"  2. Run the X-KICKOFF tasks (see {manual_root}/workflow/kickoff/README.md)")
    print(f"  3. Track work with {manual_root}/scripts/task_readiness.py --project {project}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
