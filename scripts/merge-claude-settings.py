#!/usr/bin/env python3
"""Merge kit Claude hooks and deny rules into ~/.claude/settings.json without dropping other entries.

Kit-owned entries = commands whose path ends in one of the kit hook basenames.
Every command hook without a timeout (kit or not, e.g. ai-memory) gets DEFAULT_TIMEOUT seconds
(SESSION_END_TIMEOUT on SessionEnd, which shares a short exit budget). Empty matchers are dropped:
"" matches everything anyway and is ignored on events without matcher support.
usage: merge-claude-settings.py --kit KIT.json --existing SETTINGS.json --out OUT.json
"""
import argparse, json, pathlib, re

KIT = ("checkpoint-session.py", "track-edits.py", "tool-failure.py", "checkpoint-stop.py",
       "backup-before-edit.py", "recommend-needs-source.py", "pretool-checks.py")  # tests check every template hook is listed
# Hook scripts earlier kit versions installed and this one dropped or renamed. Kept only so a merge cleans old
# installs: matched by script basename, removed from every event, never re-added.
LEGACY = ("token-engine-session.py", "te-filter-output.py", "compress-tool-output.py")
DEFAULT_TIMEOUT = 10
SESSION_END_TIMEOUT = 2

def is_kit(group):
    return any(h.get("command", "").strip().endswith(KIT) or any(k in h.get("command", "") for k in KIT)
               for h in group.get("hooks", []))

def script_name(command):
    """Basename of the script a hook command runs: the first token if it is a .py file, else the first
    non-flag token after a python interpreter. Arguments and the interpreter path never count."""
    tokens = [t.strip("\"'") for t in command.split()]
    base = lambda t: re.split(r"[\\/]", t)[-1]
    if tokens and base(tokens[0]).endswith(".py"):
        return base(tokens[0])
    if tokens and re.fullmatch(r"python[0-9.]*(\.exe)?", base(tokens[0])):
        rest = [t for t in tokens[1:] if not t.startswith("-")]
        return base(rest[0]) if rest else ""
    return ""

def drop_legacy(hooks):
    """Remove LEGACY hooks from every event; drop groups and events that end up empty."""
    for event in list(hooks):
        groups = []
        for g in hooks[event]:
            kept = [h for h in g.get("hooks", []) if script_name(h.get("command", "")) not in LEGACY]
            if len(kept) == len(g.get("hooks", [])):
                groups.append(g)
            elif kept:
                groups.append({**g, "hooks": kept})
        if groups or not hooks[event]:
            hooks[event] = groups
        else:
            del hooks[event]

ap = argparse.ArgumentParser()
ap.add_argument("--kit", required=True); ap.add_argument("--existing", required=True); ap.add_argument("--out", required=True)
a = ap.parse_args()
kit = json.loads(pathlib.Path(a.kit).read_text())
ex_path = pathlib.Path(a.existing)
cur = json.loads(ex_path.read_text()) if ex_path.is_file() and ex_path.read_text().strip() else {}
hooks = cur.setdefault("hooks", {})
drop_legacy(hooks)
for event, groups in kit["hooks"].items():
    keep = [g for g in hooks.get(event, []) if not is_kit(g)]
    hooks[event] = keep + groups
for event, groups in hooks.items():
    for g in groups:
        if g.get("matcher") == "":
            del g["matcher"]
        for h in g.get("hooks", []):
            if h.get("type") == "command" and "timeout" not in h:
                h["timeout"] = SESSION_END_TIMEOUT if event == "SessionEnd" else DEFAULT_TIMEOUT
deny = cur.setdefault("permissions", {}).setdefault("deny", [])
deny += [r for r in kit.get("permissions", {}).get("deny", []) if r not in deny]
pathlib.Path(a.out).write_text(json.dumps(cur, indent=2, ensure_ascii=False) + "\n")
