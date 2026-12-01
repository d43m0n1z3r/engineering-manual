#!/usr/bin/env python3
"""Initialize a project under the Engineering Manual.

Copies ``ledger-template/`` into the target project, creates the operational
directories (``TASKS/``, ``GATES/``), writes a ``.gitignore`` for generated or
restricted paths, and optionally installs agent-facing entry points:

- ``em-*`` skills into per-harness skill directories (``.agents/skills/``
  for Codex/Cursor/Cline/OpenCode/Zed and other Agent-Skills-compatible
  tools, ``.claude/skills/`` for Claude Code, ``.devin/skills/`` for Devin),
  with ``{MANUAL}``/``{LEDGER}`` tokens substituted for the target layout and
  frontmatter adapted per harness.
- a managed ``em`` block in the project ``AGENTS.md`` (created if missing,
  updated in place on re-run) plus pointer files for GitHub Copilot
  (``.github/copilot-instructions.md``) and Gemini CLI (``GEMINI.md``).

Usage:
    python3 scripts/init_project.py /path/to/project
    python3 scripts/init_project.py /path/to/project --ledger workspace/ledger
    python3 scripts/init_project.py /path/to/project --with-skills
    python3 scripts/init_project.py /path/to/project --with-skills \
        --harnesses agents,claude
    python3 scripts/init_project.py /path/to/project --with-agent-instructions
    python3 scripts/init_project.py /path/to/project --with-devin-skills \
        --manual /path/to/engineering-manual

The script refuses to overwrite an existing STATE.md unless --force is given.
"""

from __future__ import annotations

import argparse
import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TEMPLATE = ROOT / "ledger-template"
SKILLS_SRC = ROOT / ".devin" / "skills"
AGENTS_TMPL = ROOT / "agent-install" / "AGENTS.md.tmpl"

EM_BEGIN = "<!-- em:begin -->"
EM_END = "<!-- em:end -->"

# Harness id -> skills directory relative to the project root.
# `.agents/skills/` is the cross-vendor Agent Skills location read by Codex,
# Cursor, Cline, OpenCode, Zed, and others; `.claude/skills/` is Claude Code;
# `.devin/skills/` is Devin.
HARNESS_DIRS = {
    "agents": ".agents/skills",
    "claude": ".claude/skills",
    "devin": ".devin/skills",
}
ALL_HARNESSES = tuple(HARNESS_DIRS)

# Devin-style tool names -> Claude Code allowed-tools names. Unknown names are
# dropped for the claude target; the generic `agents` target omits the field.
CLAUDE_TOOLS = {
    "read": "Read",
    "grep": "Grep",
    "glob": "Glob",
    "exec": "Bash",
    "edit": "Edit",
    "write": "Write",
    "webfetch": "WebFetch",
    "websearch": "WebSearch",
    "notebookedit": "NotebookEdit",
}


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


def mark_adoption(ledger: Path) -> None:
    """Annotate STATE.md for brownfield adoption (X-KICKOFF-T05)."""
    state = ledger / "STATE.md"
    baseline = ledger / "BASELINE.md"
    marker = "Adoption mode: run X-KICKOFF-T05"
    text = state.read_text(encoding="utf-8")
    if marker not in text:
        note = (f"- {marker} and complete `{baseline.name}` before other "
                "kickoff work; inherited items stay INHERITED until "
                "producible-now evidence exists.\n")
        if "## Notes" in text:
            text = text.replace("## Notes\n", "## Notes\n\n" + note, 1)
        else:
            text = text.rstrip() + "\n\n## Notes\n\n" + note
        state.write_text(text, encoding="utf-8")
    print(f"adoption mode: {state} points at {baseline}")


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


def _split_frontmatter(text: str) -> tuple[str, str, str] | None:
    """Return (prefix, frontmatter, rest) for a SKILL.md-style document."""
    if not text.startswith("---"):
        return None
    parts = text.split("---", 2)
    if len(parts) < 3 or parts[0].strip():
        return None
    return parts[0], parts[1], parts[2]


def transform_frontmatter(text: str, harness: str) -> str:
    """Adapt the Devin-style `allowed-tools` frontmatter per harness.

    - ``devin``: verbatim.
    - ``claude``: tool names mapped to Claude Code names; unmapped dropped.
    - ``agents`` (generic Agent Skills): field removed — the spec only
      requires ``name`` and ``description`` and tool names vary by runtime.
    """
    if harness == "devin":
        return text
    split = _split_frontmatter(text)
    if split is None:
        return text
    prefix, fm, rest = split

    block_re = re.compile(r"(?m)^allowed-tools:[^\n]*\n(?:[ \t]+-[^\n]*\n?)+")
    match = block_re.search(fm)
    if not match:
        return text
    names = re.findall(r"-[ \t]+([A-Za-z0-9_-]+)", match.group(0))

    if harness == "agents":
        new_fm = fm[: match.start()] + fm[match.end() :]
    elif harness == "claude":
        mapped = []
        for name in names:
            tool = CLAUDE_TOOLS.get(name.lower())
            if tool and tool not in mapped:
                mapped.append(tool)
        new_block = "allowed-tools:\n" + "".join(f"  - {t}\n" for t in mapped) if mapped else ""
        new_fm = fm[: match.start()] + new_block + fm[match.end() :]
    else:
        return text
    return prefix + "---" + new_fm + "---" + rest


def install_skills(
    project: Path,
    manual_root: Path,
    ledger_dir_name: str,
    harnesses: list[str],
    profile: str = "standard",
) -> list[Path]:
    """Copy em-* skills (Tier 0) and approved contrib skills (Tier 1,
    filtered by ``profile``) into each harness's skill dir with token
    substitution."""
    if not SKILLS_SRC.is_dir():
        raise SystemExit(f"skills template dir missing: {SKILLS_SRC}")

    # Path from each installed skill dir back to the manual root, relative to
    # the project root when possible.
    try:
        manual_token = Path(manual_root.resolve()).relative_to(project.resolve()).as_posix()
    except ValueError:
        manual_token = Path(manual_root.resolve()).as_posix()  # absolute fallback
    if manual_token == ".":
        manual_token = "."

    written: list[Path] = []
    for harness in harnesses:
        skills_dest_root = project / HARNESS_DIRS[harness]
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
                text = transform_frontmatter(text, harness)
                dest.write_text(text, encoding="utf-8")
                written.append(dest)

    # Tier-1 curated external skills (contrib/skills, approved + profile match)
    contrib_names: list[str] = []
    try:
        sys.path.insert(0, str(Path(__file__).resolve().parent))
        import skill_registry  # noqa: E402
        contrib, contrib_names = skill_registry.install(
            manual_root, project, ledger_dir_name, harnesses, profile
        )
        written.extend(contrib)
    except Exception as exc:  # contrib install must not break em-* install
        print(f"warning: contrib skill install skipped ({exc})", file=sys.stderr)
    return written, contrib_names


POINTER_TEXT = (
    "This project is governed by the Engineering Manual. Follow the managed\n"
    "`em` block in `AGENTS.md` (between `<!-- em:begin -->` and\n"
    "`<!-- em:end -->`) before making changes.\n"
)


def install_agent_instructions(
    project: Path,
    manual_root: Path,
    ledger_dir_name: str,
    contrib_skills: list[str] | None = None,
) -> list[Path]:
    """Install the managed AGENTS.md block and pointer files for agents that
    read instruction files rather than (or in addition to) SKILL.md skills."""
    try:
        manual_token = Path(manual_root.resolve()).relative_to(project.resolve()).as_posix()
    except ValueError:
        manual_token = Path(manual_root.resolve()).as_posix()

    if not AGENTS_TMPL.is_file():
        raise SystemExit(f"agent instructions template missing: {AGENTS_TMPL}")
    if contrib_skills:
        names = ", ".join(f"`{n}`" for n in contrib_skills)
        contrib_bullet = (
            "- Curated contrib skills installed: " + names + ". They provide\n"
            "  domain depth only — the `em-*` skills govern. When a task\n"
            "  matches both, run the `em-*` workflow and invoke the contrib\n"
            "  skill for its specialty; when routing is ambiguous, prefer\n"
            "  the `em-*` skill."
        )
    else:
        contrib_bullet = ""
    block = (
        AGENTS_TMPL.read_text(encoding="utf-8")
        .replace("{MANUAL}", manual_token)
        .replace("{LEDGER}", ledger_dir_name)
        .replace("{CONTRIB_BULLET}", contrib_bullet)
    )

    written: list[Path] = []
    agents_md = project / "AGENTS.md"
    if agents_md.exists():
        text = agents_md.read_text(encoding="utf-8")
        if EM_BEGIN in text and EM_END in text:
            new_text = re.sub(
                re.escape(EM_BEGIN) + r".*?" + re.escape(EM_END),
                lambda _m: block.strip("\n"),
                text,
                count=1,
                flags=re.DOTALL,
            )
        else:
            new_text = text.rstrip() + "\n\n" + block
        agents_md.write_text(new_text if new_text.endswith("\n") else new_text + "\n", encoding="utf-8")
    else:
        agents_md.write_text("# Agent instructions\n\n" + block, encoding="utf-8")
    written.append(agents_md)

    # Pointer files for harnesses that read their own instruction file. Never
    # clobber an existing file — a project's own instructions take precedence.
    for rel in (".github/copilot-instructions.md", "GEMINI.md"):
        path = project / rel
        if path.exists():
            continue
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(POINTER_TEXT, encoding="utf-8")
        written.append(path)
    return written


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("project", help="target project directory (created if needed)")
    ap.add_argument("--ledger", default="ledger", help="ledger dir name relative to project (default: ledger)")
    ap.add_argument("--manual", default=str(ROOT), help="path to the Engineering Manual root")
    ap.add_argument("--with-skills", action="store_true",
                    help="install em-* skills into agent skill directories")
    ap.add_argument("--harnesses", default="all",
                    help="comma-separated harnesses for --with-skills: "
                         + ",".join(ALL_HARNESSES) + ",all (default: all)")
    ap.add_argument("--profile", default="standard",
                    choices=["minimal", "standard", "full"],
                    help="contrib skill profile for --with-skills: minimal = em-* only, "
                         "standard/full = approved contrib skills matching the profile")
    ap.add_argument("--with-devin-skills", action="store_true",
                    help="deprecated alias: --with-skills --harnesses devin")
    ap.add_argument("--with-graphify", action="store_true",
                    help="install graphify git hooks for knowledge-graph auto-refresh "
                         "(requires the graphify CLI; run `graphify <project>` for the "
                         "initial build)")
    ap.add_argument("--with-agent-instructions", action=argparse.BooleanOptionalAction,
                    default=None,
                    help="install the managed AGENTS.md block plus Copilot/Gemini "
                         "pointer files (default: on when skills are installed; "
                         "use --no-agent-instructions to disable)")
    ap.add_argument("--adopt", action="store_true",
                    help="brownfield adoption: mark STATE.md for X-KICKOFF-T05 "
                         "and point agents at ledger/BASELINE.md")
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

    if args.adopt:
        mark_adoption(ledger)

    # Resolve harness selection.
    harnesses: set[str] = set()
    raw = args.harnesses.strip().lower()
    if raw in ("", "all"):
        harnesses.update(ALL_HARNESSES)
    else:
        for name in raw.split(","):
            name = name.strip()
            if name and name != "all":
                harnesses.add(name)
    unknown = harnesses - set(HARNESS_DIRS)
    if unknown:
        raise SystemExit(f"unknown harness(es): {', '.join(sorted(unknown))}; choose from {', '.join(ALL_HARNESSES)},all")

    skills_requested = args.with_skills or args.with_devin_skills
    if args.with_devin_skills and not args.with_skills:
        harnesses = {"devin"}  # legacy flag keeps its original devin-only target
    elif args.with_devin_skills:
        harnesses.add("devin")
    instructions = args.with_agent_instructions
    if instructions is None:
        instructions = skills_requested

    contrib_names: list[str] = []
    if skills_requested:
        if not harnesses:
            raise SystemExit("no harnesses selected; pass --harnesses or use 'all'")
        ordered = [h for h in ALL_HARNESSES if h in harnesses]
        written, contrib_names = install_skills(
            project, manual_root, args.ledger, ordered, args.profile
        )
        dirs = ", ".join(str(project / HARNESS_DIRS[h]) for h in ordered)
        print(f"installed {len(written)} skill files under {dirs} "
              f"({len(contrib_names)} contrib skills, profile={args.profile})")

    if args.with_graphify:
        import shutil
        import subprocess
        graphify = shutil.which("graphify")
        if not (project / ".git").exists():
            print("note: --with-graphify skipped — project is not a git "
                  "repository; run `git init` then `graphify hook install`",
                  file=sys.stderr)
        elif graphify:
            proc = subprocess.run(
                [graphify, "hook", "install"], cwd=project,
                capture_output=True, text=True,
            )
            if proc.returncode == 0:
                print("graphify hooks installed (post-commit/checkout/merge/rewrite)")
            else:
                print(f"warning: graphify hook install failed: {proc.stderr.strip()}",
                      file=sys.stderr)
        else:
            print("warning: graphify CLI not found — install with "
                  "`pipx install graphifyy` (or `pip install graphifyy`), then run "
                  "`graphify hook install` and `graphify <project>`", file=sys.stderr)
        print("  next: graphify " + str(project) + "   # initial graph build")

    if instructions:
        written = install_agent_instructions(
            project, manual_root, args.ledger, contrib_names
        )
        print(f"installed agent instructions: {', '.join(str(p.relative_to(project)) for p in written)}")

    print("\nNext steps:")
    print(f"  1. python3 {manual_root}/scripts/check_ledger.py {project}")
    print(f"  2. Run the X-KICKOFF tasks (see {manual_root}/workflow/kickoff/README.md)")
    print(f"  3. Track work with {manual_root}/scripts/task_readiness.py --project {project}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
