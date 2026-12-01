#!/usr/bin/env python3
"""Process-conformance evals for the Engineering Manual.

Each scenario exercises the documented agent workflow end-to-end against a
throwaway project: scaffold a ledger, drive the same scripts an agent would
(``init_project.py``, ``task_readiness.py``, ``new_task.py``,
``check_ledger.py``, ``check_gate.py``, ``hooks/tool_guard.py``), and assert
the process invariants hold — evidence is required for VERIFIED, gate
dossiers need their sections, unready tasks stay blocked, multi-harness
installs produce valid skills, and the guard blocks secrets/destructive ops.

These are deterministic evals of the enforcement layer, not LLM behavioral
evals. See ``evals/README.md`` for how to run model-in-the-loop scenarios.

Usage:
    python3 scripts/run_evals.py            # all scenarios
    python3 scripts/run_evals.py -v         # verbose per-scenario output
"""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "scripts"

RESULTS: list[tuple[str, bool, str]] = []
VERBOSE = "-v" in sys.argv


def run(script: str, *args: str, stdin: str | None = None, cwd: Path | None = None) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, str(SCRIPTS / script), *args],
        input=stdin, capture_output=True, text=True, cwd=cwd or ROOT,
    )


def check(name: str, cond: bool, detail: str = "") -> None:
    RESULTS.append((name, cond, detail))
    if VERBOSE or not cond:
        print(f"{'PASS' if cond else 'FAIL'} {name}" + (f" — {detail}" if detail and not cond else ""))


def fresh_project(**kwargs) -> tuple[tempfile.TemporaryDirectory, Path]:
    td = tempfile.TemporaryDirectory()
    proj = Path(td.name) / "proj"
    args = [str(proj)]
    for flag, val in kwargs.items():
        args += [f"--{flag.replace('_', '-')}", str(val)]
    res = run("init_project.py", *args)
    assert res.returncode == 0, res.stderr
    return td, proj


# ---------------------------------------------------------------- scenarios

def s_fresh_ledger_is_valid():
    td, proj = fresh_project()
    with td:
        out = run("check_ledger.py", str(proj))
        check("fresh-ledger-valid", out.returncode == 0, out.stdout + out.stderr)


def s_kickoff_is_the_only_ready_work():
    td, proj = fresh_project()
    with td:
        out = run("task_readiness.py", "--project", str(proj))
        ok = out.returncode == 0 and "READY (5)" in out.stdout
        # Phase-01 work must stay blocked until kickoff verifies and G0 approves
        blocked = "P01-T01" in out.stdout and "BLOCKED" in out.stdout
        check("kickoff-only-ready", ok and blocked, out.stdout[:400])


def s_verified_requires_evidence():
    td, proj = fresh_project()
    with td:
        state = proj / "ledger" / "STATE.md"
        text = state.read_text()
        text = text.replace(
            "| Task ID | Status | Owner | Dependencies | Evidence | Next action |\n|---|---|---|---|---|---|\n",
            "| Task ID | Status | Owner | Dependencies | Evidence | Next action |\n|---|---|---|---|---|---|\n| P01-T01 | VERIFIED | dev | | | |\n",
        )
        state.write_text(text)
        out = run("check_ledger.py", str(proj))
        check("verified-requires-evidence", out.returncode == 1 and "evidence" in out.stdout.lower(),
              out.stdout[:300])


def s_gate_dossier_requires_sections():
    td = tempfile.TemporaryDirectory()
    with td:
        good = Path(td.name) / "G4.md"
        good.write_text(
            "# G4 dossier\n\nGate ID: G4\n\n## Evidence index\n- EVD-001 x\n\n"
            "## Criteria checklist\n- [x] crit — EVD-001\n\n## Waivers\nNone.\n\n"
            "## Open risks\nNone.\n\n## Approvals\nPending.\n\n"
            "## Reviewer independence\nIndependent reviewer.\n"
        )
        out = run("check_gate.py", "G4", "--dossier", str(good))
        check("gate-dossier-valid", out.returncode == 0, out.stdout + out.stderr)
        bad = Path(td.name) / "G4-bad.md"
        bad.write_text("# G4\n\nnothing\n")
        out = run("check_gate.py", "G4", "--dossier", str(bad))
        check("gate-dossier-incomplete-blocked", out.returncode == 1, out.stdout[:300])


def s_task_schema_instantiation():
    td, proj = fresh_project()
    with td:
        out = run("new_task.py", "P04-T04", "--project", str(proj))
        f = proj / "ledger" / "TASKS" / "P04-T04.yaml"
        ok = out.returncode == 0 and f.exists()
        text = f.read_text() if f.exists() else ""
        ok = ok and "<FILL:" in text and "preconditions" in text and "validation_criteria" in text
        check("task-schema-instantiation", ok, out.stderr[:300])


def s_multi_harness_install():
    td = tempfile.TemporaryDirectory()
    proj = Path(td.name) / "proj"
    res = run("init_project.py", str(proj), "--with-skills")
    with td:
        check("multi-harness-init", res.returncode == 0, res.stderr)
        for d in (".agents/skills", ".claude/skills", ".devin/skills"):
            p = proj / d / "em-sdlc" / "SKILL.md"
            check(f"skill-present-{d}", p.exists())
        agents_md = proj / "AGENTS.md"
        check("agents-md-block", agents_md.exists() and "<!-- em:begin -->" in agents_md.read_text())
        claude = (proj / ".claude/skills/em-sdlc/SKILL.md").read_text()
        agents = (proj / ".agents/skills/em-sdlc/SKILL.md").read_text()
        check("claude-tools-mapped", "- Bash" in claude and "- Read" in claude)
        check("agents-tools-omitted", "allowed-tools" not in agents)
        # token substitution happened (absolute manual path, not literal token)
        check("tokens-substituted", "{MANUAL}" not in claude and str(ROOT) in claude)


def s_agents_md_idempotent():
    td = tempfile.TemporaryDirectory()
    proj = Path(td.name) / "proj"
    proj.mkdir(parents=True)
    (proj / "AGENTS.md").write_text("# Rules\n\nMy own instructions.\n")
    with td:
        run("init_project.py", str(proj), "--with-skills")
        run("init_project.py", str(proj), "--with-skills", "--force")
        text = (proj / "AGENTS.md").read_text()
        check("agents-md-preserves-user-content", "My own instructions." in text)
        check("agents-md-single-block", text.count("<!-- em:begin -->") == 1)


def s_skill_registry():
    res = run("skill_registry.py", "--manual", str(ROOT), "validate")
    check("registry-validates", res.returncode == 0, res.stderr)

    # minimal profile: em-* only, no contrib skills
    td = tempfile.TemporaryDirectory()
    proj_min = Path(td.name) / "min"
    res = run("init_project.py", str(proj_min), "--with-skills",
              "--harnesses", "devin", "--profile", "minimal")
    with td:
        check("minimal-init-ok", res.returncode == 0, res.stderr)
        check("minimal-no-contrib",
              not (proj_min / ".devin/skills/differential-review").exists())
        min_md = (proj_min / "AGENTS.md").read_text()
        check("minimal-no-contrib-bullet", "Curated contrib skills" not in min_md)

    # standard profile: approved contrib skills installed, VETTING.md excluded
    td2 = tempfile.TemporaryDirectory()
    proj = Path(td2.name) / "proj"
    res = run("init_project.py", str(proj), "--with-skills",
              "--harnesses", "devin", "--profile", "standard")
    with td2:
        check("standard-init-ok", res.returncode == 0, res.stderr)
        for skill in ("differential-review", "cvss-scoring", "webapp-testing"):
            check(f"contrib-present-{skill}",
                  (proj / f".devin/skills/{skill}/SKILL.md").exists())
        check("vetting-not-installed",
              not (proj / ".devin/skills/differential-review/VETTING.md").exists())
        fm = (proj / ".devin/skills/cvss-scoring/SKILL.md").read_text()
        check("contrib-frontmatter-ok",
              "name: cvss-scoring" in fm and "- read" in fm)
        md = (proj / "AGENTS.md").read_text()
        check("contrib-routing-bullet",
              "Curated contrib skills installed" in md
              and "`cvss-scoring`" in md
              and "em-*` skills govern" in md)


def s_em_setup_skill():
    src = ROOT / ".devin" / "skills" / "em-setup" / "SKILL.md"
    check("em-setup-exists", src.exists())
    text = src.read_text() if src.exists() else ""
    check("em-setup-frontmatter",
          "name: em-setup" in text and "allowed-tools:" in text)
    check("em-setup-routing-description",
          "set up" in text.split("description:", 1)[-1][:200].lower()
          or "bootstrap" in text.lower())

    # auto-discovered and installed like other em-* skills
    td = tempfile.TemporaryDirectory()
    proj = Path(td.name) / "proj"
    res = run("init_project.py", str(proj), "--with-skills", "--harnesses", "devin")
    with td:
        check("em-setup-installs",
              res.returncode == 0
              and (proj / ".devin/skills/em-setup/SKILL.md").exists())
        check("em-aiml-installs",
              (proj / ".devin/skills/em-aiml/SKILL.md").exists())


def s_adoption_baseline():
    # --adopt seeds BASELINE.md and marks STATE.md for X-KICKOFF-T05
    td = tempfile.TemporaryDirectory()
    proj = Path(td.name) / "proj"
    res = run("init_project.py", str(proj), "--adopt")
    with td:
        check("adopt-init-ok", res.returncode == 0, res.stderr)
        baseline = proj / "ledger" / "BASELINE.md"
        check("baseline-seeded", baseline.exists())
        state = (proj / "ledger" / "STATE.md").read_text()
        check("state-adoption-marker",
              "Adoption mode: run X-KICKOFF-T05" in state)
        # idempotent: second --adopt does not duplicate the note
        run("init_project.py", str(proj), "--adopt", "--force")
        state2 = (proj / "ledger" / "STATE.md").read_text()
        check("adopt-idempotent", state2.count("Adoption mode: run X-KICKOFF-T05") == 1)

    # registry + docs wiring
    reg = json.loads((ROOT / "workflow" / "task-registry.json").read_text())
    ids = {t["id"] for t in reg["tasks"]}
    check("kickoff-t05-registered", "X-KICKOFF-T05" in ids)
    check("adoption-checklist-format",
          "| # | Item | Result | Evidence |" in
          (ROOT / "checklists" / "adoption-baseline.md").read_text())
    check("usage-adoption-section",
          "Adopting mid-project" in (ROOT / "USAGE.md").read_text())


def s_tool_guard_blocks():
    payload = json.dumps({"tool_name": "write", "tool_input": {"file_path": "a.py", "content": "k='AKIAIOSFODNN7EXAMPLE'"}})
    out = run("hooks/tool_guard.py", stdin=payload)
    check("guard-blocks-secret-generic", json.loads(out.stdout)["decision"] == "block")
    out = run("hooks/tool_guard.py", "--format", "claude", stdin=payload)
    r = json.loads(out.stdout)["hookSpecificOutput"]
    check("guard-blocks-secret-claude", r["permissionDecision"] == "deny")
    ok = json.dumps({"tool_name": "read", "tool_input": {"file_path": "a.py"}})
    out = run("hooks/tool_guard.py", stdin=ok)
    check("guard-allows-clean", json.loads(out.stdout)["decision"] == "allow")


SCENARIOS = [
    ("fresh-ledger-valid", s_fresh_ledger_is_valid),
    ("kickoff-only-ready", s_kickoff_is_the_only_ready_work),
    ("verified-requires-evidence", s_verified_requires_evidence),
    ("gate-dossier", s_gate_dossier_requires_sections),
    ("task-schema-instantiation", s_task_schema_instantiation),
    ("multi-harness-install", s_multi_harness_install),
    ("agents-md-idempotent", s_agents_md_idempotent),
    ("skill-registry", s_skill_registry),
    ("adoption-baseline", s_adoption_baseline),
    ("em-setup-skill", s_em_setup_skill),
    ("tool-guard", s_tool_guard_blocks),
]


def main() -> int:
    for name, fn in SCENARIOS:
        try:
            fn()
        except Exception as exc:  # noqa: BLE001
            check(f"{name}-crash", False, repr(exc))
    passed = sum(1 for _, ok, _ in RESULTS if ok)
    total = len(RESULTS)
    print(f"\n{passed}/{total} eval checks passed")
    for name, ok, detail in RESULTS:
        if not ok:
            print(f"  FAIL {name}: {detail}")
    return 0 if passed == total else 1


if __name__ == "__main__":
    sys.exit(main())
