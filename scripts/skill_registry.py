#!/usr/bin/env python3
"""Curated external skill registry for the Engineering Manual.

Tier-1 skills live in ``contrib/skills/`` — vendored snapshots of
open-source Agent Skills, pinned to upstream commit SHAs and vetted per
``contrib/skills/VETTING-TEMPLATE.md``. Only ``status: approved`` entries
whose ``profiles`` include the requested profile are installed by
``init_project.py --with-skills``.

Subcommands:
    validate [--manual ROOT]     check registry + vendored skills (CI gate)
    install PROJECT [opts]       copy approved skills into harness dirs
    sync-check [NAME]            detect upstream drift vs pinned SHA
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CONTRIB = ROOT / "contrib" / "skills"
REGISTRY = CONTRIB / "registry.json"

VALID_STATUSES = {"proposed", "approved", "suspended", "retired"}
VALID_PROFILES = {"minimal", "standard", "full"}
KNOWN_TOOLS = {
    "read", "grep", "glob", "exec", "edit", "write", "webfetch",
    "websearch", "notebookedit",
}
SHA_RE = re.compile(r"^[0-9a-f]{40}$")
NAME_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")


def load_registry(manual_root: Path) -> dict:
    path = manual_root / "contrib" / "skills" / "registry.json"
    if not path.is_file():
        return {"skills": []}
    return json.loads(path.read_text(encoding="utf-8"))


def _frontmatter(path: Path) -> dict[str, str] | None:
    text = path.read_text(encoding="utf-8")
    if not text.startswith("---"):
        return None
    parts = text.split("---", 2)
    if len(parts) < 3:
        return None
    fm: dict[str, str] = {}
    for line in parts[1].splitlines():
        m = re.match(r"^([a-zA-Z_-]+):\s*(.*)$", line)
        if m:
            fm[m.group(1)] = m.group(2).strip()
    return fm


def _allowed_tools(path: Path) -> list[str]:
    """Parse the allowed-tools YAML list from SKILL.md frontmatter."""
    text = path.read_text(encoding="utf-8")
    if not text.startswith("---"):
        return []
    parts = text.split("---", 2)
    if len(parts) < 3:
        return []
    tools: list[str] = []
    in_block = False
    for line in parts[1].splitlines():
        if re.match(r"^allowed-tools:", line):
            in_block = True
            # scalar form: "allowed-tools: a b c"
            scalar = line.split(":", 1)[1].strip()
            if scalar:
                tools.extend(scalar.split())
            continue
        if in_block:
            m = re.match(r"^\s+-\s+([A-Za-z0-9_-]+)", line)
            if m:
                tools.append(m.group(1))
            elif line.strip() and not line.startswith((" ", "\t")):
                in_block = False
    return [t.lower() for t in tools]


def validate(manual_root: Path) -> list[str]:
    """Return a list of validation errors (empty = valid)."""
    errors: list[str] = []
    contrib = manual_root / "contrib" / "skills"
    reg_path = contrib / "registry.json"
    if not reg_path.is_file():
        return errors  # no curated skills configured

    try:
        registry = json.loads(reg_path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        return [f"registry.json: invalid JSON: {exc}"]

    entries = registry.get("skills", [])
    seen: set[str] = set()
    for entry in entries:
        name = entry.get("name", "<unnamed>")
        seen.add(name)
        prefix = f"registry[{name}]"

        for field in ("name", "upstream", "upstream_path", "pinned_sha",
                      "license", "profiles", "status"):
            if field not in entry:
                errors.append(f"{prefix}: missing field '{field}'")
        if name != entry.get("name") or not NAME_RE.match(str(name)):
            errors.append(f"{prefix}: invalid skill name")
        if not SHA_RE.match(str(entry.get("pinned_sha", ""))):
            errors.append(f"{prefix}: pinned_sha must be a full 40-char SHA")
        if entry.get("status") not in VALID_STATUSES:
            errors.append(f"{prefix}: status must be one of {sorted(VALID_STATUSES)}")
        bad_profiles = set(entry.get("profiles", [])) - VALID_PROFILES
        if bad_profiles:
            errors.append(f"{prefix}: unknown profiles {sorted(bad_profiles)}")

        skill_dir = contrib / str(name)
        skill_md = skill_dir / "SKILL.md"
        vetting = skill_dir / "VETTING.md"
        if not skill_md.is_file():
            errors.append(f"{prefix}: missing {skill_md.relative_to(manual_root)}")
            continue
        if entry.get("status") == "approved" and not vetting.is_file():
            errors.append(f"{prefix}: approved skill missing VETTING.md")

        fm = _frontmatter(skill_md)
        if fm is None:
            errors.append(f"{prefix}: SKILL.md has no YAML frontmatter")
        else:
            if fm.get("name") != name:
                errors.append(f"{prefix}: frontmatter name '{fm.get('name')}' != dir '{name}'")
            desc = fm.get("description", "")
            if not desc or len(desc) > 1024:
                errors.append(f"{prefix}: description missing or >1024 chars")
        for tool in _allowed_tools(skill_md):
            if tool not in KNOWN_TOOLS:
                errors.append(f"{prefix}: unknown allowed-tools entry '{tool}'")

    # Orphan dirs: a skill dir not in the registry is unvetted supply chain.
    if contrib.is_dir():
        for child in sorted(contrib.iterdir()):
            if (child.is_dir() and child.name not in {"."}
                    and (child / "SKILL.md").exists()
                    and child.name not in seen
                    and child.name not in {p.name for p in contrib.glob("*") if p.name.startswith(".")}):
                errors.append(f"contrib/skills/{child.name}: skill dir not in registry.json")

    return errors


def approved_for_profile(manual_root: Path, profile: str) -> list[dict]:
    registry = load_registry(manual_root)
    return [
        e for e in registry.get("skills", [])
        if e.get("status") == "approved" and profile in e.get("profiles", [])
    ]


def install(manual_root: Path, project: Path, ledger_name: str,
            harnesses: list[str], profile: str) -> tuple[list[Path], list[str]]:
    """Copy approved contrib skills into each harness's skill dir.

    Applies the same {MANUAL}/{LEDGER} substitution and per-harness
    frontmatter transform as em-* skills (imports init_project helpers).
    Returns (written files, installed skill names).
    """
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import init_project  # noqa: E402

    try:
        manual_token = manual_root.resolve().relative_to(project.resolve()).as_posix()
    except ValueError:
        manual_token = manual_root.resolve().as_posix()
    if manual_token == ".":
        manual_token = "."

    contrib = manual_root / "contrib" / "skills"
    written: list[Path] = []
    names: list[str] = []
    for entry in approved_for_profile(manual_root, profile):
        names.append(entry["name"])
        src_dir = contrib / entry["name"]
        for src in sorted(src_dir.rglob("*")):
            if not src.is_file() or src.name == "VETTING.md":
                continue
            rel = src.relative_to(contrib)
            for harness in harnesses:
                dest = project / init_project.HARNESS_DIRS[harness] / rel
                dest.parent.mkdir(parents=True, exist_ok=True)
                text = src.read_text(encoding="utf-8")
                text = text.replace("{MANUAL}", manual_token)
                text = text.replace("{LEDGER}", ledger_name)
                text = init_project.transform_frontmatter(text, harness)
                dest.write_text(text, encoding="utf-8")
                written.append(dest)
    return written, names


def _github_raw(url: str, sha: str, path: str) -> str | None:
    """Fetch a file at a SHA from a github.com/<owner>/<repo> upstream."""
    m = re.match(r"https://github\.com/([^/]+)/([^/]+)", url)
    if not m:
        return None
    owner, repo = m.groups()
    raw = (f"https://raw.githubusercontent.com/{owner}/{repo}/{sha}/{path}")
    try:
        out = subprocess.run(
            ["curl", "-sfL", "--max-time", "20", raw],
            capture_output=True, text=True, timeout=30,
        )
        return out.stdout if out.returncode == 0 else None
    except Exception:
        return None


def sync_check(manual_root: Path, only: str | None = None) -> int:
    """Compare vendored skills against upstream HEAD. Advisory only."""
    registry = load_registry(manual_root)
    drift = 0
    for entry in registry.get("skills", []):
        name = entry["name"]
        if only and name != only:
            continue
        pinned = entry["pinned_sha"]
        upstream = entry["upstream"]
        try:
            out = subprocess.run(
                ["git", "ls-remote", upstream, "HEAD"],
                capture_output=True, text=True, timeout=30,
            )
            head = out.stdout.split()[0] if out.returncode == 0 and out.stdout else None
        except Exception:
            head = None
        if not head:
            print(f"{name}: could not reach upstream ({upstream}) — skipped")
            continue
        status = "current" if head == pinned else "DRIFT"
        if head != pinned:
            drift += 1
        print(f"{name}: pinned {pinned[:12]}… upstream HEAD {head[:12]}… -> {status}")
        if head != pinned:
            vendored = (manual_root / "contrib" / "skills" / name / "SKILL.md")
            fresh = _github_raw(upstream, head, entry["upstream_path"] + "/SKILL.md")
            if vendored.is_file() and fresh is not None:
                if vendored.read_text(encoding="utf-8") != fresh:
                    print(f"  SKILL.md differs at upstream HEAD — review before updating")
                else:
                    print("  SKILL.md unchanged at HEAD (drift is in other files)")
            print("  re-vet per contrib/skills/UPDATING.md before bumping pinned_sha")
    return 1 if drift else 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--manual", default=str(ROOT), help="Engineering Manual root")
    sub = ap.add_subparsers(dest="cmd", required=True)

    sub.add_parser("validate", help="validate registry and vendored skills")

    p_install = sub.add_parser("install", help="install approved skills into a project")
    p_install.add_argument("project")
    p_install.add_argument("--ledger", default="ledger")
    p_install.add_argument("--harnesses", default="all")
    p_install.add_argument("--profile", default="standard",
                           choices=sorted(VALID_PROFILES))

    p_sync = sub.add_parser("sync-check", help="check upstream drift")
    p_sync.add_argument("name", nargs="?", default=None)

    args = ap.parse_args()
    manual_root = Path(args.manual).resolve()

    if args.cmd == "validate":
        errors = validate(manual_root)
        if errors:
            for e in errors:
                print(f"FAIL: {e}", file=sys.stderr)
            return 1
        count = len(load_registry(manual_root).get("skills", []))
        print(f"OK: skill registry valid ({count} entr{'y' if count == 1 else 'ies'})")
        return 0

    if args.cmd == "install":
        project = Path(args.project).resolve()
        raw = args.harnesses.strip().lower()
        if raw in ("", "all"):
            harnesses = list(init_harness_order())
        else:
            harnesses = [h.strip() for h in raw.split(",") if h.strip()]
        sys.path.insert(0, str(Path(__file__).resolve().parent))
        import init_project  # noqa: E402
        unknown = set(harnesses) - set(init_project.HARNESS_DIRS)
        if unknown:
            print(f"unknown harness(es): {', '.join(sorted(unknown))}", file=sys.stderr)
            return 2
        ordered = [h for h in init_project.ALL_HARNESSES if h in harnesses]
        written, names = install(manual_root, project, args.ledger, ordered, args.profile)
        print(f"installed {len(written)} contrib skill files "
              f"(profile={args.profile}): {', '.join(names) or 'none'}")
        return 0

    if args.cmd == "sync-check":
        return sync_check(manual_root, args.name)
    return 2


def init_harness_order() -> list[str]:
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import init_project  # noqa: E402
    return list(init_project.ALL_HARNESSES)


if __name__ == "__main__":
    sys.exit(main())
