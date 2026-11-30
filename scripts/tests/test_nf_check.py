#!/usr/bin/env python3
"""Tests for scripts/nf_check.py.

Run from the repository root:
    python3 -m unittest discover -s scripts/tests -v
"""

from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))

import nf_check  # noqa: E402


def rel(name, attributes, dependencies, keys=None):
    r = {"name": name, "attributes": attributes,
         "dependencies": [{"lhs": l, "rhs": r_} for l, r_ in dependencies]}
    if keys is not None:
        r["keys"] = keys
    return r


def analyze(spec_rel):
    relations = nf_check.parse_spec({"relations": [spec_rel]})
    return nf_check.analyze_relation(relations[0])


class TestClosureAndKeys(unittest.TestCase):
    def test_closure_transitive(self):
        fds = [(frozenset({"a"}), frozenset({"b"})),
               (frozenset({"b"}), frozenset({"c"}))]
        self.assertEqual(nf_check.closure(frozenset({"a"}), fds,
                                          frozenset({"a", "b", "c"})),
                         frozenset({"a", "b", "c"}))

    def test_candidate_keys_minimal(self):
        # enrollments: key is {student_id, course_id}; student_id alone is
        # not a key, course_id alone is not a key.
        a = analyze(rel(
            "enrollments",
            ["sid", "sname", "cid", "cname", "instr", "iphone", "grade"],
            [(["sid"], ["sname"]), (["cid"], ["cname"]),
             (["cid"], ["instr"]), (["instr"], ["iphone"]),
             (["sid", "cid"], ["grade"])],
        ))
        self.assertEqual(a["candidate_keys"], [["cid", "sid"]])
        self.assertEqual(set(a["prime_attributes"]), {"cid", "sid"})

    def test_key_hint_for_large_relation(self):
        attrs = [f"a{i}" for i in range(20)]
        a = analyze(rel("big", attrs,
                         [(["a0"], [f"a{i}" for i in range(1, 20)]),
                          (["a1"], [f"a{i}" for i in range(0, 20) if i != 1])],
                         keys=[["a0"], ["a1"], ["a19"]]))
        self.assertEqual(a["candidate_keys"], [["a0"], ["a1"]])

    def test_too_many_attributes_requires_keys(self):
        attrs = [f"a{i}" for i in range(20)]
        with self.assertRaises(ValueError):
            analyze(rel("big", attrs, [(["a0"], ["a1"])]))


class TestNormalForms(unittest.TestCase):
    def test_classic_1nf_violation(self):
        # StudentID,CourseID -> Grade; StudentID -> StudentName (partial);
        # Instructor -> InstructorPhone (transitive).
        a = analyze(rel(
            "enrollments",
            ["sid", "sname", "cid", "cname", "instr", "iphone", "grade"],
            [(["sid"], ["sname"]), (["cid"], ["cname"]),
             (["cid"], ["instr"]), (["instr"], ["iphone"]),
             (["sid", "cid"], ["grade"])],
        ))
        self.assertEqual(a["normal_form"], "1nf")
        self.assertTrue(a["violations"]["2nf_partial_dependencies"])
        self.assertTrue(a["violations"]["3nf_transitive_dependencies"])

    def test_partial_only_is_1nf(self):
        # Only a partial dependency: still fails 2NF -> reported as 1NF.
        a = analyze(rel(
            "r",
            ["k1", "k2", "a", "b"],
            [(["k1"], ["a"]), (["k1", "k2"], ["b"])],
        ))
        self.assertEqual(a["normal_form"], "1nf")
        self.assertEqual(len(a["violations"]["2nf_partial_dependencies"]), 1)

    def test_transitive_only_is_2nf(self):
        # Key {k}; k->x, x->y where y non-prime: 3NF violation, no partial.
        a = analyze(rel(
            "r",
            ["k", "x", "y"],
            [(["k"], ["x"]), (["x"], ["y"])],
        ))
        # candidate key is {k,x}? closure(k)={k,x,y} so {k} is a key.
        self.assertEqual(a["candidate_keys"], [["k"]])
        self.assertEqual(a["normal_form"], "2nf")
        self.assertTrue(a["violations"]["3nf_transitive_dependencies"])
        self.assertFalse(a["violations"]["2nf_partial_dependencies"])

    def test_3nf_not_bcnf(self):
        # {k,p}->{q}, q->p: two candidate keys {k,p} and {k,q}; q->p has a
        # non-superkey determinant but prime RHS, so 3NF holds, BCNF fails.
        a = analyze(rel(
            "r",
            ["k", "p", "q"],
            [(["k", "p"], ["q"]), (["q"], ["p"])],
        ))
        self.assertEqual(a["normal_form"], "3nf")
        self.assertTrue(a["violations"]["bcnf_non_superkey_determinants"])
        self.assertFalse(a["violations"]["3nf_transitive_dependencies"])

    def test_bcnf_example_sjt(self):
        # Classic S,J,T: {s,j}->t, t->j. 3NF but not BCNF.
        a = analyze(rel(
            "sjt",
            ["s", "j", "t"],
            [(["s", "j"], ["t"]), (["t"], ["j"])],
        ))
        self.assertEqual(a["normal_form"], "3nf")
        self.assertTrue(a["violations"]["bcnf_non_superkey_determinants"])

    def test_full_bcnf(self):
        a = analyze(rel(
            "r",
            ["a", "b"],
            [(["a"], ["b"])],
        ))
        self.assertEqual(a["normal_form"], "bcnf")

    def test_minimal_cover_removes_redundant(self):
        # a->b, b->c, a->c : a->c is redundant.
        a = analyze(rel("r", ["a", "b", "c"],
                         [(["a"], ["b"]), (["b"], ["c"]), (["a"], ["c"])]))
        cover = {(tuple(sorted(f["lhs"])), tuple(sorted(f["rhs"])))
                 for f in a["minimal_cover"]}
        self.assertNotIn((("a",), ("c",)), cover)


class TestDecomposition(unittest.TestCase):
    def test_classic_decomposition(self):
        a = analyze(rel(
            "enrollments",
            ["sid", "sname", "cid", "cname", "instr", "iphone", "grade"],
            [(["sid"], ["sname"]), (["cid"], ["cname"]),
             (["cid"], ["instr"]), (["instr"], ["iphone"]),
             (["sid", "cid"], ["grade"])],
        ))
        dec = nf_check.decompose_3nf(a)
        attr_sets = {frozenset(d["attributes"]) for d in dec}
        self.assertIn(frozenset({"sid", "sname"}), attr_sets)
        self.assertIn(frozenset({"cid", "cname", "instr"}), attr_sets)
        self.assertIn(frozenset({"instr", "iphone"}), attr_sets)
        self.assertIn(frozenset({"sid", "cid", "grade"}), attr_sets)

    def test_decomposition_preserves_dependencies(self):
        # After decomposition every original FD must still be implied by the
        # union of the decomposed relations' FDs (approximated: each FD's
        # attributes must appear together in some relation).
        a = analyze(rel(
            "enrollments",
            ["sid", "sname", "cid", "cname", "instr", "iphone", "grade"],
            [(["sid"], ["sname"]), (["cid"], ["cname"]),
             (["cid"], ["instr"]), (["instr"], ["iphone"]),
             (["sid", "cid"], ["grade"])],
        ))
        dec = nf_check.decompose_3nf(a)
        for fd in a["_rel"]["fds"]:
            lhs, rhs = fd
            for r_ in rhs:
                needed = set(lhs) | {r_}
                self.assertTrue(
                    any(needed <= set(d["attributes"]) for d in dec),
                    f"FD {sorted(lhs)}->{r_} not preserved",
                )


class TestCli(unittest.TestCase):
    def _write_spec(self, payload):
        f = tempfile.NamedTemporaryFile("w", suffix=".json", delete=False)
        json.dump(payload, f)
        f.close()
        self.addCleanup(lambda: Path(f.name).unlink(missing_ok=True))
        return Path(f.name)

    def test_cli_json_and_target(self):
        spec = self._write_spec({"relations": [rel(
            "r", ["k", "x", "y"], [(["k"], ["x"]), (["x"], ["y"])])]})
        report, code = nf_check.run(spec, "3nf", do_decompose=False)
        self.assertEqual(code, 1)  # relation is 2NF < 3NF
        self.assertEqual(report["relations"][0]["normal_form"], "2nf")

    def test_cli_target_met(self):
        spec = self._write_spec({"relations": [rel(
            "r", ["a", "b"], [(["a"], ["b"])])]})
        _, code = nf_check.run(spec, "3nf", do_decompose=False)
        self.assertEqual(code, 0)

    def test_cli_bad_spec(self):
        spec = self._write_spec({"relations": [{"name": "x"}]})
        with self.assertRaises(ValueError):
            nf_check.run(spec, None, False)

    def test_cli_main_exit_codes(self):
        spec = self._write_spec({"relations": [rel(
            "r", ["k", "x", "y"], [(["k"], ["x"]), (["x"], ["y"])])]})
        self.assertEqual(nf_check.main([str(spec)]), 0)
        self.assertEqual(nf_check.main([str(spec), "--target", "3nf"]), 1)
        self.assertEqual(nf_check.main([str(spec), "--format", "json"]), 0)
        self.assertEqual(nf_check.main(["/nonexistent.json"]), 2)


if __name__ == "__main__":
    unittest.main()
