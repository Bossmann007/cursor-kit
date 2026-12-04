#!/usr/bin/env python3
"""Fail when the diff against a base ref adds a comment line to code.

Checked: .py and .sh files (a line whose first non-blank character is #, except the shebang on line 1) and
.js/.ts/.mjs files (a line starting with // or /*). Python uses tokenize, so # inside strings never counts.
Shell and JS are line based: a line inside a heredoc or a multi-line string can be a false positive.
Trailing comments after code are not checked. The diff is taken from merge-base(--base, HEAD) and includes
uncommitted and untracked files. Only the opening line of a block comment is
checked. With CI set, a missing base fails instead of skipping.
"""
import argparse
import io
import os
import re
import subprocess
import sys
import tokenize
from pathlib import Path

FIX = "delete the comment; encode the constraint as a test, assert or name"
HASH_EXT = {".sh"}
SLASH_EXT = {".js", ".ts", ".mjs"}
HUNK = re.compile(r"^@@ -\S+ \+(\d+)(?:,(\d+))? @@")


def git(root, *args):
    r = subprocess.run(["git", "-C", str(root), *args], capture_output=True, text=True)
    return r.stdout if r.returncode == 0 else None


def checked(path):
    return Path(path).suffix in HASH_EXT | SLASH_EXT | {".py"}


def added_lines(root, base):
    mb = git(root, "merge-base", base, "HEAD")
    if not mb:
        return None
    names = git(root, "diff", "-z", "--relative", "--name-only", "--diff-filter=d", mb.strip())
    if names is None:
        return None
    added = {}
    for path in filter(None, names.split("\0")):
        if not checked(path):
            continue
        diff = git(root, "diff", "-U0", "--no-color", "--relative", mb.strip(), "--", path)
        if diff is None:
            return None
        for line in diff.splitlines():
            m = HUNK.match(line)
            if m:
                start, count = int(m.group(1)), int(m.group(2) or 1)
                added.setdefault(path, set()).update(range(start, start + count))
    others = git(root, "ls-files", "-z", "--others", "--exclude-standard")
    for p in filter(None, (others or "").split("\0")):
        if checked(p):
            added[p] = None
    return added


def python_comments(text):
    lines = set()
    try:
        for tok in tokenize.generate_tokens(io.StringIO(text).readline):
            if tok.type == tokenize.COMMENT and tok.line.strip().startswith("#"):
                lines.add(tok.start[0])
    except (tokenize.TokenError, IndentationError, SyntaxError):
        lines = {n for n, s in enumerate(text.split("\n"), 1) if s.strip().startswith("#")}
    return lines


def comment_lines(path, text):
    ext = Path(path).suffix
    if ext == ".py":
        found = python_comments(text)
    elif ext in HASH_EXT:
        found = {n for n, s in enumerate(text.split("\n"), 1) if s.strip().startswith("#")}
    else:
        found = {n for n, s in enumerate(text.split("\n"), 1) if s.strip().startswith(("//", "/*"))}
    if ext in {".py"} | HASH_EXT and text.startswith("#!"):
        found.discard(1)
    return found


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--root", default=Path(__file__).resolve().parents[1], type=Path)
    ap.add_argument("--base", default="origin/master", help="git ref; lines added since its merge-base are checked")
    args = ap.parse_args(argv)

    added = added_lines(args.root, args.base)
    if added is None:
        print(f"no-new-comments SKIPPED: no git merge-base with {args.base} (run `git fetch origin`)")
        return 1 if os.environ.get("CI") else 0
    bad = []
    for path, only in sorted(added.items()):
        f = args.root / path
        if not f.is_file():
            continue
        found = comment_lines(path, f.read_text(errors="replace"))
        bad += [(path, n) for n in sorted(found if only is None else found & only)]
    for path, n in bad:
        print(f"{path}:{n}: comment line added; {FIX}")
    if bad:
        print(f"no-new-comments FAIL: {len(bad)} comment line(s) added since merge-base with {args.base}")
        return 1
    print(f"no-new-comments ok: no comment lines added since merge-base with {args.base}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
