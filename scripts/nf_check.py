#!/usr/bin/env python3
"""Normalization checker for relational schemas (1NF-3NF, BCNF awareness).

Stdlib-only. Reads a JSON spec describing relations, their attributes, and
their functional dependencies (FDs), then reports:

- candidate keys and prime attributes
- the minimal cover of the FD set
- the highest normal form reached (1NF/2NF/3NF/BCNF)
- the specific FDs that violate each normal form
- an optional 3NF synthesis decomposition (lossless, dependency-preserving)

1NF (atomic values, no repeating groups) cannot be checked from FDs; this
tool assumes the input is already atomic. Verify 1NF structurally: scalar
column types only, junction tables for many-to-many, no packed lists.

Spec format::

    {
      "relations": [
        {
          "name": "enrollments",
          "attributes": ["student_id", "student_name", "course_id",
                         "course_name", "instructor", "instructor_phone",
                         "grade"],
          "dependencies": [
            {"lhs": ["student_id"], "rhs": ["student_name"]},
            {"lhs": ["course_id"], "rhs": ["course_name"]},
            {"lhs": ["instructor"], "rhs": ["instructor_phone"]},
            {"lhs": ["student_id", "course_id"], "rhs": ["grade"]}
          ],
          "keys": [["student_id", "course_id"]]   // optional hint; when
                                                 // omitted, keys are computed
        }
      ]
    }

Usage::

    python3 scripts/nf_check.py spec.json [--format text|json]
        [--target 1nf|2nf|3nf|bcnf] [--decompose]

Exit status is 0 when every relation meets --target (default: report only,
always 0 unless --target is given), 1 on violations or spec errors, 2 on
usage errors.
"""

from __future__ import annotations

import argparse
import itertools
import json
import sys
from pathlib import Path

# Candidate-key enumeration is exponential in attribute count. Beyond this
# many attributes the spec must supply "keys" explicitly.
MAX_ATTRS_FOR_KEY_SEARCH = 14

NF_ORDER = ["1nf", "2nf", "3nf", "bcnf"]


def _norm_attrs(values, relation_attrs) -> frozenset[str]:
    out = set()
    for v in values:
        if v not in relation_attrs:
            raise ValueError(f"attribute {v!r} is not declared in the relation")
        out.add(v)
    return frozenset(out)


def parse_spec(data: dict) -> list[dict]:
    """Validate and normalize the spec into internal relation records."""
    if not isinstance(data, dict) or "relations" not in data:
        raise ValueError("spec must be an object with a 'relations' list")
    relations = []
    for i, rel in enumerate(data["relations"]):
        name = rel.get("name", f"relation_{i}")
        attrs = rel.get("attributes")
        if not attrs or not all(isinstance(a, str) for a in attrs):
            raise ValueError(f"{name}: 'attributes' must be a non-empty list of strings")
        attr_set = set(attrs)
        if len(attr_set) != len(attrs):
            raise ValueError(f"{name}: duplicate attribute names")
        fds = []
        for fd in rel.get("dependencies", []):
            lhs = _norm_attrs(fd.get("lhs", []), attr_set)
            rhs = _norm_attrs(fd.get("rhs", []), attr_set)
            if not rhs:
                raise ValueError(f"{name}: dependency with empty rhs")
            if lhs & rhs:
                # Trivial FD (A -> A); keep it out of the analysis.
                continue
            fds.append((lhs, rhs))
        keys = None
        if "keys" in rel and rel["keys"] is not None:
            keys = []
            for k in rel["keys"]:
                ks = _norm_attrs(k, attr_set)
                if not ks:
                    raise ValueError(f"{name}: empty candidate key")
                keys.append(ks)
        relations.append({
            "name": name,
            "attributes": frozenset(attr_set),
            "fds": fds,
            "key_hints": keys,
        })
    return relations


def closure(x: frozenset[str], fds, universe: frozenset[str]) -> frozenset[str]:
    """Attribute closure of x under the FD set."""
    result = set(x)
    changed = True
    while changed:
        changed = False
        for lhs, rhs in fds:
            if lhs <= result and not rhs <= result:
                result |= set(rhs)
                changed = True
    return frozenset(result)


def is_superkey(x: frozenset[str], fds, universe: frozenset[str]) -> bool:
    return universe <= closure(x, fds, universe)


def minimal_cover(fds, universe: frozenset[str]):
    """Return a minimal cover: singleton RHS, no trivial FDs, minimal LHS,
    no redundant FDs."""
    # 1. Split RHS into singletons and drop trivial FDs.
    cover = set()
    for lhs, rhs in fds:
        for a in rhs:
            if a not in lhs:
                cover.add((lhs, frozenset({a})))

    # 2. Minimize each LHS. An attribute B is extraneous in X for X -> A
    # when A is already in the closure of X \\ {B} under the remaining FDs;
    # the FD is then replaced by the smaller determinant.
    minimized = set()
    for lhs, rhs in cover:
        current = set(lhs)
        others = cover - {(lhs, rhs)}
        for a in list(current):
            trial = frozenset(current - {a})
            if rhs <= closure(trial, others, universe):
                current = set(trial)
        minimized.add((frozenset(current), rhs))
    cover = minimized

    # 3. Drop redundant FDs. Test each FD against the CURRENT shrinking set:
    # checking against the original cover lets mutually-implied FDs remove
    # each other and lose dependencies (e.g. a->b2 .. a->bn all "redundant"
    # via a->b1->bn while b1->bn is itself removed the same way).
    result = set(cover)
    for fd in sorted(cover, key=str):
        if fd not in result:
            continue
        lhs, rhs = fd
        if rhs <= closure(lhs, result - {fd}, universe):
            result.discard(fd)
    return result


def candidate_keys(rel) -> list[frozenset[str]]:
    """All candidate keys: minimal attribute sets whose closure is the
    universe. Uses key hints when provided; otherwise enumerates subsets."""
    attrs = sorted(rel["attributes"])
    fds = rel["_cover"]
    universe = rel["attributes"]

    if rel["key_hints"]:
        # Verify each hint is a superkey, then keep only the minimal ones.
        verified = []
        for k in rel["key_hints"]:
            if is_superkey(k, fds, universe):
                verified.append(frozenset(k))
        verified = sorted(set(verified), key=lambda k: (len(k), sorted(k)))
        return [k for k in verified if not any(m < k for m in verified)]

    if len(attrs) > MAX_ATTRS_FOR_KEY_SEARCH:
        raise ValueError(
            f"{rel['name']}: {len(attrs)} attributes exceeds the "
            f"{MAX_ATTRS_FOR_KEY_SEARCH}-attribute key-search limit; "
            "supply 'keys' explicitly in the spec"
        )

    keys = []
    for size in range(1, len(attrs) + 1):
        for combo in itertools.combinations(attrs, size):
            k = frozenset(combo)
            # A candidate key is minimal: skip any set that strictly contains
            # an already-found key.
            if any(k > existing for existing in keys):
                continue
            if is_superkey(k, fds, rel["attributes"]):
                keys.append(k)
    return sorted(set(keys), key=lambda k: (len(k), sorted(k)))


def analyze_relation(rel) -> dict:
    rel = dict(rel)
    universe = rel["attributes"]
    cover = minimal_cover(rel["fds"], universe)
    rel["_cover"] = cover
    keys = candidate_keys(rel)
    prime = frozenset().union(*keys) if keys else frozenset()

    # 2NF: non-prime attribute depends on a proper subset of a candidate key.
    partial = []
    for lhs, rhs in cover:
        for a in rhs:
            if a in prime or a in lhs:
                continue
            for k in keys:
                if lhs < k:  # proper subset of a candidate key
                    partial.append({
                        "fd": f"{_fmt(lhs)} -> {a}",
                        "key": sorted(k),
                        "partial_on": sorted(lhs),
                    })
                    break
            else:
                continue
            break

    # 3NF: non-prime attribute determined by a non-superkey.
    transitive = []
    for lhs, rhs in cover:
        for a in rhs:
            if a in prime:
                continue
            if not is_superkey(lhs, cover, universe):
                transitive.append({
                    "fd": f"{_fmt(lhs)} -> {a}",
                    "determinant": sorted(lhs),
                })

    # BCNF: every determinant must be a superkey.
    bcnf_violations = []
    for lhs, rhs in cover:
        if not is_superkey(lhs, cover, universe):
            bcnf_violations.append({
                "fd": f"{_fmt(lhs)} -> {_fmt(rhs)}",
                "determinant": sorted(lhs),
            })

    if partial:
        nf = "1nf"
    elif transitive:
        nf = "2nf"
    elif bcnf_violations:
        nf = "3nf"
    else:
        nf = "bcnf"

    return {
        "name": rel["name"],
        "attributes": sorted(universe),
        "candidate_keys": [sorted(k) for k in keys],
        "prime_attributes": sorted(prime),
        "minimal_cover": [
            {"lhs": sorted(l), "rhs": sorted(r)} for l, r in sorted(cover, key=str)
        ],
        "normal_form": nf,
        "violations": {
            "2nf_partial_dependencies": partial,
            "3nf_transitive_dependencies": transitive,
            "bcnf_non_superkey_determinants": bcnf_violations,
        },
        "_rel": rel,
        "_cover": cover,
        "_keys": keys,
        "_prime": prime,
    }


def _fmt(attrs) -> str:
    return ",".join(sorted(attrs))


def decompose_3nf(analysis: dict) -> list[dict]:
    """3NF synthesis: group minimal-cover FDs by determinant, add relations
    for candidate keys not covered, drop embedded relations."""
    rel = analysis["_rel"]
    universe = rel["attributes"]
    cover = analysis["_cover"]
    keys = analysis["_keys"]

    groups: dict[frozenset, set] = {}
    for lhs, rhs in cover:
        groups.setdefault(lhs, set()).update(rhs)

    relations = []
    for lhs, rhs_attrs in groups.items():
        relations.append(set(lhs) | rhs_attrs)

    for k in keys:
        if not any(k <= r for r in relations):
            relations.append(set(k))

    # Drop relations fully contained in another.
    deduped = []
    for r in sorted(relations, key=lambda s: (len(s), sorted(s))):
        if not any(r < other for other in relations if other is not r):
            deduped.append(r)

    return [
        {"name": f"{analysis['name']}_{i+1}", "attributes": sorted(r)}
        for i, r in enumerate(deduped)
    ]


def check_target(nf: str, target: str) -> bool:
    return NF_ORDER.index(nf) >= NF_ORDER.index(target)


def run(spec_path: Path, target: str | None, do_decompose: bool) -> tuple[dict, int]:
    data = json.loads(spec_path.read_text(encoding="utf-8"))
    relations = parse_spec(data)
    analyses = [analyze_relation(r) for r in relations]

    report = {
        "spec": str(spec_path),
        "assumption": "1NF atomicity is assumed; verify structurally "
                      "(scalar types, junction tables, no packed lists).",
        "relations": [],
    }
    worst = 0
    for a in analyses:
        entry = {k: v for k, v in a.items() if not k.startswith("_")}
        if do_decompose or NF_ORDER.index(a["normal_form"]) < NF_ORDER.index("3nf"):
            entry["decomposition_3nf"] = decompose_3nf(a)
        report["relations"].append(entry)
        if target and not check_target(a["normal_form"], target):
            worst = 1

    return report, worst if target else 0


def _fmt_fd(fd: dict) -> str:
    return f"{','.join(fd['lhs'])} -> {','.join(fd['rhs'])}"


def print_text(report: dict) -> None:
    print(f"Spec: {report['spec']}")
    print(f"Note: {report['assumption']}")
    for rel in report["relations"]:
        print(f"\n== {rel['name']} ==")
        print(f"  attributes: {', '.join(rel['attributes'])}")
        print(f"  candidate keys: {[', '.join(k) for k in rel['candidate_keys']]}")
        print(f"  prime attributes: {', '.join(rel['prime_attributes']) or '(none)'}")
        print(f"  minimal cover:")
        for fd in rel["minimal_cover"]:
            print(f"    {', '.join(fd['lhs'])} -> {', '.join(fd['rhs'])}")
        print(f"  normal form: {rel['normal_form'].upper()}")
        v = rel["violations"]
        for label, key in (
            ("2NF partial dependencies", "2nf_partial_dependencies"),
            ("3NF transitive dependencies", "3nf_transitive_dependencies"),
            ("BCNF non-superkey determinants", "bcnf_non_superkey_determinants"),
        ):
            for item in v[key]:
                print(f"    [{label}] {item['fd']}")
        if "decomposition_3nf" in rel:
            print("  3NF decomposition:")
            for d in rel["decomposition_3nf"]:
                print(f"    {d['name']}: ({', '.join(d['attributes'])})")


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(
        description="Check relational schemas against 1NF-3NF/BCNF and "
                    "optionally emit a 3NF decomposition.",
    )
    parser.add_argument("spec", type=Path, help="JSON spec file")
    parser.add_argument("--format", choices=["text", "json"], default="text")
    parser.add_argument("--target", choices=NF_ORDER, default=None,
                        help="exit 1 if any relation is below this normal form")
    parser.add_argument("--decompose", action="store_true",
                        help="include a 3NF synthesis decomposition for every relation")
    args = parser.parse_args(argv)

    try:
        report, code = run(args.spec, args.target, args.decompose)
    except (OSError, json.JSONDecodeError, ValueError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2

    if args.format == "json":
        print(json.dumps(report, indent=2))
    else:
        print_text(report)
    return code


if __name__ == "__main__":
    sys.exit(main())
