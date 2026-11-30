#!/usr/bin/env python3
"""Pre-tool-use guard for Engineering Manual projects.

Reads a JSON hook payload on stdin and blocks tool calls that would violate
the manual's non-negotiables:

- NN-03: secrets (private keys, cloud/API tokens, credential assignments)
  about to be written into files, commands, or prompts.
- NN-04: clearly destructive operations (recursive deletes of root/home,
  filesystem formatting, DROP/TRUNCATE on databases, force-push to shared
  history, fork bombs, shutdown/reboot).

Payload shapes understood:
- Claude Code PreToolUse: {"tool_name": "...", "tool_input": {...}}
- Generic:                {"tool": "...", "input": {...}}
- Plain string on stdin is treated as the content to scan.

Output: a JSON decision on stdout — {"decision": "block", "reason": ...} or
{"decision": "allow"}. Exit code is always 0 so the hook never crashes the
agent loop; wire it per your tool's hook documentation (examples in
agents/tooling-governance.md).

Formats (`--format`, env TOOL_GUARD_FORMAT, default "generic"):
- generic: {"decision": "block"|"allow", ...} — Devin and simple harnesses.
- claude:  Claude Code PreToolUse shape —
  {"hookSpecificOutput": {"hookEventName": "PreToolUse",
   "permissionDecision": "deny"|"allow", "permissionDecisionReason": ...}}.
"""

from __future__ import annotations

import json
import os
import re
import sys

SECRET_PATTERNS = [
    (r"-----BEGIN [A-Z ]*PRIVATE KEY-----", "private key material"),
    (r"\bAKIA[0-9A-Z]{16}\b", "AWS access key id"),
    (r"\bghp_[0-9A-Za-z]{30,}\b", "GitHub personal access token"),
    (r"\bgho_[0-9A-Za-z]{30,}\b", "GitHub OAuth token"),
    (r"\bxox[baprs]-[0-9A-Za-z-]{10,}\b", "Slack token"),
    (r"\bsk-[0-9A-Za-z]{20,}\b", "API secret key"),
    (r"\beyJ[0-9A-Za-z_-]{10,}\.[0-9A-Za-z_-]{10,}\.[0-9A-Za-z_-]{10,}\b", "JWT"),
    (r"(?i)\b(?:password|passwd|api[_-]?key|secret|token|client[_-]?secret)\s*[:=]\s*['\"]?[0-9A-Za-z/+_\-]{12,}", "credential assignment"),
]

DESTRUCTIVE_PATTERNS = [
    (r"\bmkfs(\.|\s|$)", "filesystem format"),
    (r"\bdd\b[^|;&]*\bof=/dev/(sd|nvme|hd|vd)", "raw disk write"),
    (r"\b(shutdown|reboot|poweroff|halt)\b", "system power command"),
    (r":\(\)\s*\{\s*:\|:&\s*\}\s*;?\s*:", "fork bomb"),
    (r"\bgit\s+push\b[^|;&]*(--force\b|-f\b|\+)", "force push"),
    (r"\bDROP\s+(TABLE|DATABASE|SCHEMA)\b", "SQL DROP"),
    (r"\bTRUNCATE\s+TABLE\b", "SQL TRUNCATE"),
    (r"\bDELETE\s+FROM\b[^|;&]*\bWHERE\b\s*1\s*=\s*1", "unconditional mass DELETE"),
]

# Paths that must never be written by an agent without restricted-storage
# handling (NN-03/NN-09). Matched against file paths in write/edit tools.
RESTRICTED_PATH_RE = re.compile(
    r"(^|/)(RESTRICTED|restricted)(/|$)|\.env($|\.)|/\.ssh/|/\.aws/|credentials$|\.pem$|\.key$|id_rsa",
    re.I,
)


def iter_strings(obj):
    if isinstance(obj, str):
        yield obj
    elif isinstance(obj, dict):
        for v in obj.values():
            yield from iter_strings(v)
    elif isinstance(obj, (list, tuple)):
        for v in obj:
            yield from iter_strings(v)


RM_DANGEROUS_TARGET = re.compile(r"(?:^|\s)(/\*|~/\*|/|~|\$HOME|\$\{HOME\}|~/)(?:\s|$)")
RM_SHORT_FLAGS = re.compile(r"(?<!\w)-([a-zA-Z]+)(?!\w)")
RM_LONG_FLAGS = re.compile(r"--(recursive|force|dir)\b")


def _rm_is_destructive(text: str) -> bool:
    """True when an `rm` invocation combines recursive+force with a root/home target."""
    if not RM_DANGEROUS_TARGET.search(text):
        return False
    recursive = force = False
    for m in RM_LONG_FLAGS.finditer(text):
        if m.group(1) == "recursive":
            recursive = True
        if m.group(1) in {"force", "dir"}:
            force = True
    for m in RM_SHORT_FLAGS.finditer(text):
        flags = m.group(1)
        if "r" in flags or "R" in flags:
            recursive = True
        if "f" in flags or "F" in flags:
            force = True
    return recursive and force


def scan_text(text: str) -> list[str]:
    reasons = []
    for pat, label in SECRET_PATTERNS:
        if re.search(pat, text):
            reasons.append(f"possible secret: {label}")
    for pat, label in DESTRUCTIVE_PATTERNS:
        if re.search(pat, text):
            reasons.append(f"destructive operation: {label}")
    # rm -rf / ~ $HOME and friends: needs recursive+force flags AND a
    # root/home target anywhere in the command (flags may follow the target).
    if re.search(r"\brm\b", text) and _rm_is_destructive(text):
        reasons.append("destructive operation: recursive delete of root/home")
    return reasons


def file_paths(tool_input: dict) -> list[str]:
    paths = []
    for key in ("file_path", "path", "notebook_path", "filename", "target_file"):
        v = tool_input.get(key)
        if isinstance(v, str):
            paths.append(v)
    return paths


def emit(decision: str, reason: str = "", tool: str = "", fmt: str = "generic") -> None:
    if fmt == "claude":
        out = {
            "hookSpecificOutput": {
                "hookEventName": "PreToolUse",
                "permissionDecision": "deny" if decision == "block" else "allow",
            }
        }
        if reason:
            out["hookSpecificOutput"]["permissionDecisionReason"] = reason
    else:
        out = {"decision": decision}
        if reason:
            out["reason"] = reason
        if tool:
            out["tool"] = tool
    print(json.dumps(out))


def main() -> int:
    fmt = "generic"
    args = sys.argv[1:]
    if "--format" in args:
        fmt = args[args.index("--format") + 1]
    elif os.environ.get("TOOL_GUARD_FORMAT"):
        fmt = os.environ["TOOL_GUARD_FORMAT"]
    fmt = fmt.lower()

    raw = sys.stdin.read()
    if not raw.strip():
        emit("allow", fmt=fmt)
        return 0

    try:
        payload = json.loads(raw)
    except json.JSONDecodeError:
        payload = raw  # treat as plain content to scan

    tool_name = ""
    tool_input: dict = {}
    if isinstance(payload, dict):
        tool_name = str(payload.get("tool_name") or payload.get("tool") or "")
        tool_input = payload.get("tool_input") or payload.get("input") or payload.get("arguments") or {}
        if not isinstance(tool_input, dict):
            tool_input = {"value": tool_input}
    else:
        tool_input = {"content": str(payload)}

    reasons: list[str] = []
    for text in iter_strings(tool_input):
        reasons.extend(scan_text(text))

    # Restricted-path writes are flagged for review (block only for obvious
    # secret material already caught above; path hits are warnings that still
    # block because agents should route them through restricted storage).
    for p in file_paths(tool_input):
        if RESTRICTED_PATH_RE.search(p):
            reasons.append(f"write to restricted/credential path: {p}")

    # De-duplicate while preserving order
    seen = set()
    uniq = [r for r in reasons if not (r in seen or seen.add(r))]

    if uniq:
        emit(
            "block",
            "; ".join(uniq) + " — see core/01-non-negotiables.md (NN-03/NN-04)",
            tool_name,
            fmt,
        )
    else:
        emit("allow", fmt=fmt)
    return 0


if __name__ == "__main__":
    sys.exit(main())
