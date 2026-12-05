#!/usr/bin/env python3
"""Lint agent-facing text (tracked .md, .mdc, *.template, *.mdc.example) for rules that used to live as prose.

Checks (each prints `FAIL <check> <file>:<line> <detail>`; exit 1 on any):
  machine-path  no absolute home path (/Users/<x>, /home/<x>, C:\\Users\\<x>) outside tests/
  stale-path    no `.cursor/state` (the hooks use `.claude/state`; "legacy `.cursor/state`" may name it)
  slash-ref     every `/name` in backticks is a kit skill (skills/<name>/SKILL.md) or listed in EXTERNAL below
  encoding      every agent-facing text file is UTF-8
  doc-index     docs/prompts/README.md and docs/tools/README.md link every NN-*.md next to them
"""
import fnmatch
import re
import subprocess
import sys
from pathlib import Path

# Slash names that are not kit skills: where each one comes from.
EXTERNAL = {
    "poteto-mode": "pstack", "simplify": "Claude Code", "setup-pstack": "pstack", "how": "pstack", "why": "pstack",
    "plan-ceo-review": "gstack", "document-release": "gstack", "write-skill": "gstack",
    "clear": "Claude Code", "goal": "Claude Code", "security-review": "Claude Code", "mcp": "Claude Code",
    "plugin": "Claude Code", "add-plugin": "Cursor", "tmp": "a path, not a command",
    "settings": "a URL route in an example", "create-learning-path": "optional teaching plugin",
    "wait-what": "mattpocock/skills, not shipped", "triage": "mattpocock/skills, not shipped", "improve-codebase-architecture": "mattpocock/skills, not shipped",
}
# Append-only decision logs keep old names on purpose: this file, and dated table rows ("| 2026-08-29 | ...") anywhere.
HISTORY = {"docs/DECISIONS.md"}
DATED_ROW = re.compile(r"^\|\s*\d{4}-\d{2}")
# A path start: not inside a URL path or another path segment (".../home/x", "example.com/home").
HOME_PATH = re.compile(r"(?<![\w.-])(?:/Users/[A-Za-z]|/home/[a-z])|\b[A-Za-z]:[\\/]+Users[\\/]+[A-Za-z]")
SLASH_REF = re.compile(r"`/([a-z][a-z0-9-]*)`")
INDEXES = ("docs/prompts", "docs/tools")


def tracked(root, *patterns):
    """git-tracked paths; outside a git checkout (e.g. a release tarball), every file under root."""
    out = subprocess.run(["git", "-C", str(root), "ls-files", "-z", "--", *patterns], capture_output=True, text=True)
    if out.returncode == 0:
        return [p for p in out.stdout.split("\0") if p]
    files = [p.relative_to(root).as_posix() for p in Path(root).rglob("*") if p.is_file() and ".git" not in p.parts]
    return sorted(f for f in files if not patterns or any(fnmatch.fnmatch(f, pat) for pat in patterns))


def text_files(root):
    """Tracked agent-facing text that exists in the working tree (an unstaged delete is skipped)."""
    return [p for p in tracked(root, "*.md", "*.mdc", "*.template", "*.mdc.example") if (Path(root) / p).is_file()]


def lint(root):
    root = Path(root)
    skills = {p.parent.name for p in root.glob("skills/*/SKILL.md")}
    fails = []
    for rel in tracked(root):
        if rel.startswith("tests/") or not (root / rel).is_file():
            continue
        try:
            lines = (root / rel).read_text(encoding="utf-8").splitlines()
        except UnicodeDecodeError:
            continue
        for n, line in enumerate(lines, 1):
            if HOME_PATH.search(line):
                fails.append(("machine-path", rel, n, line.strip()[:80]))
    for rel in text_files(root):
        if rel in HISTORY:
            continue
        try:
            lines = (root / rel).read_text(encoding="utf-8").splitlines()
        except UnicodeDecodeError:
            fails.append(("encoding", rel, 0, "not UTF-8"))
            continue
        for n, line in enumerate(lines, 1):
            if ".cursor/state" in line and not DATED_ROW.match(line) and not re.search(r"legacy\W+`?\.cursor/state", line, re.I):
                fails.append(("stale-path", rel, n, "`.cursor/state` -> `.claude/state`"))
            for name in SLASH_REF.findall(re.sub(r"pstack\s+`[^`]+`", "", line)):
                if name not in skills and name not in EXTERNAL:
                    fails.append(("slash-ref", rel, n, f"`/{name}` is not a kit skill nor in EXTERNAL"))
    for d in INDEXES:
        index = root / d / "README.md"
        if not index.exists():
            continue
        linked = {Path(t).name for t in re.findall(r"\]\(([^)#\s]+)", index.read_text(encoding="utf-8"))}
        for doc in sorted((root / d).glob("[0-9][0-9]-*.md")):
            if doc.name not in linked:
                fails.append(("doc-index", f"{d}/README.md", 0, f"does not link {doc.name}"))
    return fails


def main():
    root = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parents[1]
    fails = lint(root)
    for check, rel, n, detail in fails:
        print(f"FAIL {check} {rel}:{n} {detail}")
    print(f"text-lint: {len(text_files(root))} text files, {len(fails)} failure(s)")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
