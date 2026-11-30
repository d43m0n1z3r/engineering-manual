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

    def test_blocks_restricted_path(self):
        r = self.guard({"tool_name": "write", "tool_input": {"file_path": "ledger/RESTRICTED/VULNS.md", "content": "x"}})
        self.assertEqual(r["decision"], "block")


class TestGenerateDerived(unittest.TestCase):
    def test_check_passes(self):
        out = run("generate_derived.py", "--check")
        self.assertEqual(out.returncode, 0, out.stdout + out.stderr)


if __name__ == "__main__":
    unittest.main()
