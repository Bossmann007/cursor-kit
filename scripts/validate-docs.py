#!/usr/bin/env python3
"""Fail if any tracked .md or .mdc file links to a local file that does not exist."""
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else Path(__file__).resolve().parents[1]
ls = subprocess.run(["git", "-C", str(ROOT), "ls-files", "-z", "--", "*.md", "*.mdc"], capture_output=True, text=True)
if ls.returncode == 0 and ls.stdout.strip():
    files = [ROOT / p for p in ls.stdout.split("\0") if p]
else:  # not a git checkout (e.g. a release tarball): every markdown file under ROOT
    files = sorted(p for p in ROOT.rglob("*.md*") if p.suffix in (".md", ".mdc") and ".git" not in p.parts)
bad = []
for f in files:
    if not f.exists():
        continue
    text = re.sub(r"```.*?```", "", f.read_text(encoding="utf-8"), flags=re.S)
    for target in re.findall(r"\]\(([^)\s]+)\)", text):
        if target.startswith(("http://", "https://", "mailto:", "#")):
            continue
        path = target.split("#")[0]
        if path and not (f.parent / path).exists():
            bad.append(f"{f.relative_to(ROOT)}: {target}")
print("\n".join(bad) or f"docs ok ({len(files)} files)")
sys.exit(1 if bad else 0)
