#!/usr/bin/env python3
"""Fail when the diff against a base ref adds a comment line to code.

Checked: .py and .sh files (a line whose first non-blank character is #, except the shebang on line 1) and
.js/.ts/.mjs files (a line starting with // or /*). Symlinks are skipped. A file with no extension is checked by its shebang
(python*, bash, sh, zsh, node). Python uses tokenize, so # inside strings never counts.
A tracked rename (git mv, staged or committed) is diffed against its old path, so only new comment lines count; an unstaged
move is an untracked file and counts whole.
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
SHEBANG_KIND = {"python": "py", "bash": "hash", "sh": "hash", "zsh": "hash", "node": "slash"}
NO_DRIVERS = ("--no-ext-diff", "--no-textconv", "--text")
HUNK = re.compile(r"^@@ -\S+ \+(\d+)(?:,(\d+))? @@")


def git(root, *args):
    r = subprocess.run(["git", "-C", str(root), *args], capture_output=True, text=True)
    return r.stdout if r.returncode == 0 else None


def shebang_kind(first_line):
    words = first_line.removeprefix("#!").split()
    if not words:
        return None
    name = Path(words[0]).name
    if name == "env":
        rest = [w for w in words[1:] if not w.startswith("-") and "=" not in w]
        name = Path(rest[0]).name if rest else ""
    return SHEBANG_KIND.get(re.sub(r"^python[\d.]*$", "python", name))


def language(root, path):
    if (Path(root) / path).is_symlink():
        return None
    ext = Path(path).suffix
    if ext == ".py":
        return "py"
    if ext in HASH_EXT:
        return "hash"
    if ext in SLASH_EXT:
        return "slash"
    if ext:
        return None
    try:
        with open(Path(root) / path, "rb") as f:
            head = f.readline(256).decode("utf-8", "replace")
    except OSError:
        return None
    return shebang_kind(head) if head.startswith("#!") else None


def name_status(output):
    fields = [f for f in output.split("\0") if f]
    i = 0
    while i < len(fields):
        width = 3 if fields[i][0] in "RC" else 2
        yield fields[i + 1 : i + width]
        i += width


def added_lines(root, base):
    mb = git(root, "merge-base", base, "HEAD")
    if not mb:
        return None
    mb = mb.strip()
    status = git(root, "diff", *NO_DRIVERS, "-z", "--relative", "-M", "--name-status", "--diff-filter=d", mb)
    if status is None:
        return None
    added = {}
    for paths in name_status(status):
        path = paths[-1]
        if not language(root, path):
            continue
        diff = git(root, "diff", *NO_DRIVERS, "-U0", "-M", "--no-color", "--relative", mb, "--", *paths)
        if diff is None:
            return None
        for line in diff.splitlines():
            m = HUNK.match(line)
            if m:
                start, count = int(m.group(1)), int(m.group(2) or 1)
                added.setdefault(path, set()).update(range(start, start + count))
    others = git(root, "ls-files", "-z", "--others", "--exclude-standard")
    for p in filter(None, (others or "").split("\0")):
        if language(root, p):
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


def comment_lines(kind, text):
    if kind == "py":
        found = python_comments(text)
    elif kind == "hash":
        found = {n for n, s in enumerate(text.split("\n"), 1) if s.strip().startswith("#")}
    else:
        found = {n for n, s in enumerate(text.split("\n"), 1) if s.strip().startswith(("//", "/*"))}
    if kind in {"py", "hash"} and text.startswith("#!"):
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
        if f.is_symlink() or not f.is_file():
            continue
        found = comment_lines(language(args.root, path), f.read_text(errors="replace"))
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
