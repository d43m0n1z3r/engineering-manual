#!/usr/bin/env python3
"""Tests for the Engineering Manual tooling scripts.

Run from the repository root:
    python3 -m unittest discover -s scripts/tests -v
"""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SCRIPTS = ROOT / "scripts"
sys.path.insert(0, str(SCRIPTS))

import ledgerlib  # noqa: E402


STATE_MD = """# Project State

- Project: Test
- Current phase: X-KICKOFF

## Gates

| Gate | Status | Evidence | Approver | Date (UTC) | Notes |
|---|---|---|---|---|---|
| G0 | APPROVED | EVD-001 | Eng Authority | 2026-01-01 | ok |
| G1 | IN_REVIEW | | | | |

## Tasks

| Task ID | Status | Owner | Dependencies | Evidence | Next action |
|---|---|---|---|---|---|
| X-KICKOFF-T01 | VERIFIED | orch | | EVD-001 | done |
| X-KICKOFF-T02 | VERIFIED | orch | | EVD-002 | done |
| X-KICKOFF-T03 | VERIFIED | orch | | EVD-003 | done |
| X-KICKOFF-T04 | VERIFIED | orch | | EVD-004 | done |
| P01-T01 | PENDING | | | | |
| P01-T09 | IN_PROGRESS | analyst | | | |
| P02-T01 | VERIFIED | arch | | EVD-010 | |

## Blockers

| ID | Description | Owner | Escalation | Status | Since (UTC) |
|---|---|---|---|---|---|

## Active approvals and access

| ID | Type | Scope | Approver | Expires (UTC) | Status |
|---|---|---|---|---|---|
"""


def run(script: str, *args: str, stdin: str | None = None, cwd: Path | None = None) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, str(SCRIPTS / script), *args],
        input=stdin, capture_output=True, text=True, cwd=cwd or ROOT,
    )


class TestLedgerLib(unittest.TestCase):
    def test_parse_state_md(self):
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "STATE.md"
            p.write_text(STATE_MD, encoding="utf-8")
            state = ledgerlib.parse_state_md(p)
        self.assertEqual(state["gates"]["G0"]["status"], "APPROVED")
        self.assertEqual(state["tasks"]["X-KICKOFF-T01"]["status"], "VERIFIED")
        self.assertEqual(state["tasks"]["P01-T09"]["status"], "IN_PROGRESS")
        self.assertEqual(len(state["tasks"]), 7)

    def test_find_ledger(self):
        with tempfile.TemporaryDirectory() as td:
            proj = Path(td)
            (proj / "STATE.md").write_text(STATE_MD)
            self.assertEqual(ledgerlib.find_ledger(proj), proj / "STATE.md")
            nested = proj / "sub" / "ledger"
            nested.mkdir(parents=True)
            (nested / "STATE.md").write_text(STATE_MD)
            self.assertEqual(ledgerlib.find_ledger(proj / "sub"), nested / "STATE.md")


class TestTaskReadiness(unittest.TestCase):
    def test_ledger_driven_ready(self):
        with tempfile.TemporaryDirectory() as td:
            proj = Path(td)
            (proj / "STATE.md").write_text(STATE_MD, encoding="utf-8")
            out = run("task_readiness.py", "--project", str(proj))
        self.assertEqual(out.returncode, 0, out.stderr)
        # Kickoff verified; P01 tasks need G0 (approved) but depend on kickoff
        # tasks (verified) -> P01-T01..T08 should be READY; P01-T09 depends on
        # P01-T01..T08 which are not verified -> blocked; P01-T09 is claimed anyway.
        self.assertIn("P01-T01", out.stdout)
        self.assertIn("READY", out.stdout)

    def test_cli_flags_still_work(self):
        out = run("task_readiness.py", "--verified", "X-KICKOFF-T01,X-KICKOFF-T02,X-KICKOFF-T03,X-KICKOFF-T04", "--approved-gates", "G0")
        self.assertEqual(out.returncode, 0, out.stderr)
        self.assertIn("P01-T01", out.stdout)


class TestCheckLedger(unittest.TestCase):
    def test_scaffolded_ledger_valid(self):
        with tempfile.TemporaryDirectory() as td:
            proj = Path(td) / "proj"
            res = run("init_project.py", str(proj))
            self.assertEqual(res.returncode, 0, res.stderr)
            out = run("check_ledger.py", str(proj))
        self.assertEqual(out.returncode, 0, out.stdout + out.stderr)
        self.assertIn("OK", out.stdout)

    def test_verified_without_evidence_fails(self):
        with tempfile.TemporaryDirectory() as td:
            proj = Path(td)
            res = run("init_project.py", str(proj))
            self.assertEqual(res.returncode, 0, res.stderr)
            state = proj / "ledger" / "STATE.md"
            text = state.read_text()
            text = text.replace(
                "| Task ID | Status | Owner | Dependencies | Evidence | Next action |\n|---|---|---|---|---|---|\n",
                "| Task ID | Status | Owner | Dependencies | Evidence | Next action |\n|---|---|---|---|---|---|\n| P01-T01 | VERIFIED | dev | | | |\n",
            )
            state.write_text(text)
            out = run("check_ledger.py", str(proj))
        self.assertEqual(out.returncode, 1)
        self.assertIn("evidence", out.stdout)


class TestNewTask(unittest.TestCase):
    def test_instantiates_yaml(self):
        with tempfile.TemporaryDirectory() as td:
            proj = Path(td)
            run("init_project.py", str(proj))
            out = run("new_task.py", "P04-T04", "--project", str(proj))
            self.assertEqual(out.returncode, 0, out.stderr)
            task_file = proj / "ledger" / "TASKS" / "P04-T04.yaml"
            self.assertTrue(task_file.exists())
            text = task_file.read_text()
            for field in ("task_id", "name", "objective", "preconditions",
                          "required_inputs", "required_skills", "execution_instructions",
                          "tools_resources", "security_considerations", "expected_outputs",
                          "validation_criteria", "completion_conditions", "failure_handling", "next"):
                self.assertIn(field, text)
            self.assertIn("<FILL:", text)


class TestCheckGate(unittest.TestCase):
    DOSSIER = """# G4 dossier

Gate ID: G4

## Evidence index
- EVD-001 test report

## Criteria checklist
- [x] authZ deny-by-default — EVD-001

## Waivers
None.

## Open risks
None.

## Approvals
Pending Security Authority.

## Reviewer independence
Reviewed by technical-reviewer, not the author.
"""

    def test_valid_dossier(self):
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "G4.md"
            p.write_text(self.DOSSIER)
            out = run("check_gate.py", "G4", "--dossier", str(p))
        self.assertEqual(out.returncode, 0, out.stdout)

    def test_missing_sections_fail(self):
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "G4.md"
            p.write_text("# G4\n\nnothing here\n")
            out = run("check_gate.py", "G4", "--dossier", str(p))
        self.assertEqual(out.returncode, 1)


class TestToolGuard(unittest.TestCase):
    def guard(self, payload) -> dict:
        out = run("hooks/tool_guard.py", stdin=json.dumps(payload) if not isinstance(payload, str) else payload)
        self.assertEqual(out.returncode, 0, out.stderr)
        return json.loads(out.stdout)

    def test_allows_clean_write(self):
        r = self.guard({"tool_name": "write", "tool_input": {"file_path": "src/app.py", "content": "print('hello')"}})
        self.assertEqual(r["decision"], "allow")

    def test_blocks_secret(self):
        r = self.guard({"tool_name": "write", "tool_input": {"file_path": "config.py", "content": "AWS_KEY = 'AKIAIOSFODNN7EXAMPLE'"}})
        self.assertEqual(r["decision"], "block")

    def test_blocks_private_key(self):
        r = self.guard({"tool_name": "exec", "tool_input": {"command": "cat <<EOF\n-----BEGIN RSA PRIVATE KEY-----\nMIIB\nEOF"}})
        self.assertEqual(r["decision"], "block")

    def test_blocks_destructive(self):
        r = self.guard({"tool_name": "exec", "tool_input": {"command": "rm -rf / --no-preserve-root"}})
        self.assertEqual(r["decision"], "block")
        r = self.guard({"tool_name": "exec", "tool_input": {"command": "git push --force origin main"}})
        self.assertEqual(r["decision"], "block")

    def test_claude_format(self):
        out = run("hooks/tool_guard.py", "--format", "claude",
                  stdin=json.dumps({"tool_name": "Write", "tool_input": {"file_path": "x.py", "content": "key='AKIAIOSFODNN7EXAMPLE'"}}))
        self.assertEqual(out.returncode, 0, out.stderr)
        r = json.loads(out.stdout)
        hso = r["hookSpecificOutput"]
        self.assertEqual(hso["hookEventName"], "PreToolUse")
        self.assertEqual(hso["permissionDecision"], "deny")
        self.assertIn("permissionDecisionReason", hso)

        out = run("hooks/tool_guard.py", "--format", "claude",
                  stdin=json.dumps({"tool_name": "Read", "tool_input": {"file_path": "x.py"}}))
        r = json.loads(out.stdout)
        self.assertEqual(r["hookSpecificOutput"]["permissionDecision"], "allow")

    def test_blocks_restricted_path(self):
        r = self.guard({"tool_name": "write", "tool_input": {"file_path": "ledger/RESTRICTED/VULNS.md", "content": "x"}})
        self.assertEqual(r["decision"], "block")


class TestInitProjectHarnesses(unittest.TestCase):
    def test_with_skills_installs_all_harnesses(self):
        with tempfile.TemporaryDirectory() as td:
            proj = Path(td) / "proj"
            res = run("init_project.py", str(proj), "--with-skills")
            self.assertEqual(res.returncode, 0, res.stderr)
            for d in (".agents/skills", ".claude/skills", ".devin/skills"):
                self.assertTrue((proj / d / "em-sdlc" / "SKILL.md").exists(), d)
            # AGENTS.md block installed by default with skills
            agents_md = (proj / "AGENTS.md").read_text()
            self.assertIn("<!-- em:begin -->", agents_md)
            self.assertIn("<!-- em:end -->", agents_md)
            self.assertIn("Engineering Manual", agents_md)
            self.assertTrue((proj / ".github/copilot-instructions.md").exists())
            self.assertTrue((proj / "GEMINI.md").exists())

    def test_frontmatter_adapted_per_harness(self):
        with tempfile.TemporaryDirectory() as td:
            proj = Path(td) / "proj"
            res = run("init_project.py", str(proj), "--with-skills")
            self.assertEqual(res.returncode, 0, res.stderr)
            devin = (proj / ".devin/skills/em-sdlc/SKILL.md").read_text()
            claude = (proj / ".claude/skills/em-sdlc/SKILL.md").read_text()
            agents = (proj / ".agents/skills/em-sdlc/SKILL.md").read_text()
            self.assertIn("- exec", devin)
            self.assertIn("- Bash", claude)
            self.assertNotIn("allowed-tools", agents)
            for text in (devin, claude, agents):
                self.assertIn("name: em-sdlc", text)
                self.assertIn("description:", text)

    def test_harnesses_subset_and_legacy_flag(self):
        with tempfile.TemporaryDirectory() as td:
            proj = Path(td) / "p1"
            res = run("init_project.py", str(proj), "--with-skills", "--harnesses", "agents,claude")
            self.assertEqual(res.returncode, 0, res.stderr)
            self.assertTrue((proj / ".agents/skills/em-task/SKILL.md").exists())
            self.assertTrue((proj / ".claude/skills/em-task/SKILL.md").exists())
            self.assertFalse((proj / ".devin").exists())

            proj2 = Path(td) / "p2"
            res = run("init_project.py", str(proj2), "--with-devin-skills")
            self.assertEqual(res.returncode, 0, res.stderr)
            self.assertTrue((proj2 / ".devin/skills/em-task/SKILL.md").exists())
            self.assertFalse((proj2 / ".agents").exists())
            self.assertFalse((proj2 / ".claude").exists())

    def test_agents_md_idempotent_and_preserves_user_content(self):
        with tempfile.TemporaryDirectory() as td:
            proj = Path(td) / "proj"
            (proj / "AGENTS.md").parent.mkdir(parents=True)
            (proj / "AGENTS.md").write_text("# My rules\n\nDo my own thing.\n", encoding="utf-8")
            res = run("init_project.py", str(proj), "--with-skills")
            self.assertEqual(res.returncode, 0, res.stderr)
            text = (proj / "AGENTS.md").read_text()
            self.assertIn("Do my own thing.", text)
            self.assertEqual(text.count("<!-- em:begin -->"), 1)
            # Re-run replaces the block, does not duplicate it
            res = run("init_project.py", str(proj), "--with-skills", "--force")
            self.assertEqual(res.returncode, 0, res.stderr)
            text2 = (proj / "AGENTS.md").read_text()
            self.assertEqual(text2.count("<!-- em:begin -->"), 1)
            self.assertIn("Do my own thing.", text2)

    def test_agent_instructions_without_skills(self):
        with tempfile.TemporaryDirectory() as td:
            proj = Path(td) / "proj"
            res = run("init_project.py", str(proj), "--with-agent-instructions")
            self.assertEqual(res.returncode, 0, res.stderr)
            self.assertTrue((proj / "AGENTS.md").exists())
            self.assertFalse((proj / ".agents").exists())


class TestGenerateDerived(unittest.TestCase):
    def test_check_passes(self):
        out = run("generate_derived.py", "--check")
        self.assertEqual(out.returncode, 0, out.stdout + out.stderr)


if __name__ == "__main__":
    unittest.main()
