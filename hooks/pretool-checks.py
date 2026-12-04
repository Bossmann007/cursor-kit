#!/usr/bin/env python3
"""PreToolUse (Bash|Write): two checks; each message names the cause and the fix.

- zsh-split (Bash): NAME="a b" is assigned, then $NAME or ${NAME} is expanded unquoted; zsh does not split it (reverts
  2026-10-28). DENY as the command word; WARN in argument position (a list and one value look alike). Silent where no
  shell splits (assignment value, [[ ]], case word, $(( )), heredoc body). No inline exception: the fix is always there.
- new-md (Write, warn only): a new .md under ~/OpenBot/Agents/ or ~/bots/ outside notes/ and skills/ (fewer files).
Stdlib only. Never prints command text or file content. Any error fails open ({}).
"""
from __future__ import annotations

import json
import os
import re
import sys

QUICK = re.compile(r"[A-Za-z_]\w*\+?=[\"']")
ASSIGN = re.compile(r"([A-Za-z_]\w*)(\+?)=")
NAME = re.compile(r"[A-Za-z_]\w*")
BRACED = re.compile(r"\$\{([A-Za-z_]\w*)\}")
ANSI_C = re.compile(r"\$'(?:[^'\\]|\\.)*'", re.S)
HEREDOC = re.compile(r"<<(-?)[ \t]*(?:'([^'\n]*)'|\"([^\"\n]*)\"|\\?([A-Za-z_]\w*))")
WORD = re.compile(r"[^\s;&|()<>]{0,9}")
SPACE = re.compile(r"\s")
DECL = {"export", "local", "declare", "typeset", "readonly"}
KEYWORDS = {"do", "then", "else", "elif", "if", "while", "until", "{", "!", "time"}  # a command may follow
BOUNDARY = " \t\n;&|()<>"

ZSH_FIX = ('Fix: if it is one value, quote it: "${v}"; if it is a list, use an array R=(a b) and "${{R[@]}}"; '
           "for a command, call it directly or use a function.")
ZSH_DENY = ("zsh-split: ${v} holds a value with spaces and is the command word; zsh does not split it, so it runs as one "
            "command name (reverts 2026-10-28). " + ZSH_FIX)
ZSH_WARN = ("zsh-split: ${v} holds a value with spaces and is used unquoted as an argument; zsh passes it as ONE argument, "
            "which is wrong if it is a list (reverts 2026-10-28). " + ZSH_FIX)
MD_WARN = (
    "new-md: {p} is a new Markdown file outside notes/ and skills/. Edit the file that owns the topic instead; if a new file "
    'is unavoidable, put "(apagar depois de <date>)" in its first line and tell Enzo the path.'
)
MD_SKIP_DIRS = {".claude", "skills", "notes", "tests", "evals"}
MD_SKIP_NAMES = {"agents.md", "claude.md", "readme.md", "skill.md"}
MD_ROOTS = ("OpenBot/Agents", "bots")
MARKER = re.compile(r"apagar[ _-]depois[ _-]de[ _-]\d{4}-\d{2}-\d{2}", re.I)


class Frame:
    __slots__ = ("kind", "unq", "depth", "assign", "ws", "dbr", "safe", "start", "prev_case", "args", "decl", "pending",
                 "redir", "cmd_at")

    def __init__(self, kind, unq, depth=0, assign=None, dbr=False, safe=False):
        self.kind, self.unq, self.depth, self.assign = kind, unq, depth, assign
        self.ws, self.dbr, self.safe, self.start, self.prev_case = False, dbr, safe, True, False
        self.args, self.decl, self.pending, self.redir, self.cmd_at = False, False, [], False, -1  # simple-command state

    def new_command(self):
        self.args, self.decl, self.pending = False, False, []


def heredoc_end(cmd, pos, pending):
    """Index after the bodies of the pending heredocs, which start at pos."""
    n = len(cmd)
    for delim, strip in pending:
        while pos < n:
            end = cmd.find("\n", pos)
            line = cmd[pos:n if end < 0 else end]
            pos = n if end < 0 else end + 1
            if (line.lstrip("\t") if strip else line) == delim:
                break
    return pos


def scan(cmd):
    """Single pass over the command with a context stack; returns the first variable that fires."""
    warn = None  # first variable seen in argument position
    holders = set()  # names assigned a quoted value with literal whitespace
    stack = [Frame("top", True)]
    pending = []  # heredoc delimiters waiting for the next newline
    i, n = 0, len(cmd)
    while i < n:
        c = cmd[i]
        f = stack[-1]
        if f.kind == "sq":
            j = cmd.find("'", i)
            j = n if j < 0 else j
            if f.assign and SPACE.search(cmd, i, j):
                f.ws = True
            i = j + 1
            if j < n:
                end_quote(stack, holders)
            continue
        if f.kind == "dq":
            if c == '"':
                end_quote(stack, holders)
            elif c == "\\":
                i += 1
            elif c == "`":
                stack.append(Frame("bt", True))
            elif c == "$":
                nxt = cmd[i + 1 : i + 2]
                if nxt == "(":
                    arith = cmd.startswith("$((", i)
                    stack.append(Frame("arith" if arith else "cmd", True, 2 if arith else 1))
                    i += 2 if arith else 1
                elif nxt == "{" and not BRACED.match(cmd, i):
                    stack.append(Frame("brace", False))
                    i += 1
            elif f.assign and c in " \t\n":
                f.ws = True
            i += 1
            continue
        # unquoted-looking frames: top, cmd, bt, arith, brace
        if c == "\n" and pending:
            i = heredoc_end(cmd, i + 1, pending)
            pending = []
            f.start, f.safe = True, False
            f.new_command()
            continue
        if f.kind == "brace":
            f.start = False  # ${...} is one word: no comment, assignment or keyword inside
        if f.start and c not in BOUNDARY:
            f.start = False
            if f.redir:  # a redirect target is one word in zsh
                f.safe, f.redir = True, False
            if c == "#":
                j = cmd.find("\n", i)
                i = n if j < 0 else j
                continue
            m = ASSIGN.match(cmd, i) if (f.decl or not f.args) else None  # NAME=v only before the command word
            if m:
                f.safe = True
                name, plus = m.group(1), m.group(2)
                nxt = cmd[m.end() : m.end() + 1]
                if not f.decl:
                    f.pending.append(name)
                if nxt in ("'", '"'):
                    stack.append(Frame("sq" if nxt == "'" else "dq", False, assign=name + plus))
                    i = m.end() + 1
                    continue
                if not plus or nxt == "(":
                    holders.discard(name)
                i = m.end()
                continue
            word = WORD.match(cmd, i).group()
            if not f.args and word not in KEYWORDS:
                f.cmd_at = i  # this word is the command word
                for nm in f.pending:  # G="a b" cmd: the variable lives only for that command
                    holders.discard(nm)
                f.pending, f.args, f.decl = [], True, word in DECL
            if f.prev_case:
                f.safe, f.prev_case = True, False
            if word == "case":
                f.prev_case = True
            elif word == "[[":
                f.dbr = True
            elif word == "]]":
                f.dbr = False
        if c == "\\":
            i += 2
        elif c == "'":
            stack.append(Frame("sq", False))
            i += 1
        elif c == '"':
            stack.append(Frame("dq", False))
            i += 1
        elif c == "`":
            if f.kind == "bt":
                stack.pop()
            else:
                stack.append(Frame("bt", True))
            i += 1
        elif c == "$":
            nxt = cmd[i + 1 : i + 2]
            m = BRACED.match(cmd, i) if nxt == "{" else (NAME.match(cmd, i + 1) if nxt else None)
            if m:
                name = m.group(1) if nxt == "{" else m.group()
                at, i = i, m.end()
                if name in holders and f.unq and not (f.safe or f.dbr or f.kind == "arith") and not (nxt != "{" and cmd[i : i + 1] == "["):
                    if at == f.cmd_at:
                        return name, True
                    warn = warn or name
            elif nxt == "(":
                arith = cmd.startswith("$((", i)
                stack.append(Frame("arith" if arith else "cmd", True, 2 if arith else 1))
                i += 3 if arith else 2
            elif nxt == "{":
                stack.append(Frame("brace", f.unq, safe=f.safe, dbr=f.dbr))
                i += 2
            elif nxt == "'":
                a = ANSI_C.match(cmd, i)
                i = a.end() if a else i + 2
            else:
                i += 2 if nxt else 1
        elif c == "}" and f.kind == "brace":
            stack.pop()
            i += 1
        elif c in BOUNDARY:
            if c == "(" and f.start and f.kind != "arith" and cmd.startswith("((", i):
                stack.append(Frame("arith", True, 2))
                i += 2
                continue
            f.start, f.safe = True, False
            if c in ";&|\n()":
                f.new_command()
            elif c in "<>":
                f.redir = True
            if c == "(" and f.kind in ("cmd", "arith"):
                f.depth += 1
            elif c == ")" and f.kind in ("cmd", "arith"):
                f.depth -= 1
                if f.depth <= 0:
                    stack.pop()
            elif c == "<" and cmd.startswith("<<", i):
                if cmd.startswith("<<<", i):
                    i += 3
                    continue
                m = HEREDOC.match(cmd, i)
                if m and f.kind != "arith":
                    pending.append((m.group(2) or m.group(3) or m.group(4) or "", bool(m.group(1))))
                    f.redir = False
                    i = m.end()
                    continue
            i += 1
        else:
            i += 1
    return (warn, False) if warn else None


def end_quote(stack, holders):
    f = stack.pop()
    if f.assign:
        name = f.assign.rstrip("+")
        if f.ws:
            holders.add(name)
        elif not f.assign.endswith("+"):
            holders.discard(name)


def zsh_split(cmd):
    """(name, is_command_word) of a variable that holds a value with spaces and is expanded unquoted, else None."""
    try:
        if isinstance(cmd, str) and "$" in cmd and QUICK.search(cmd):
            return scan(cmd)
    except Exception:
        pass
    return None


def new_md(tool_input, cwd=None):
    """The path of a new, unmarked .md under the guarded roots, else None."""
    path = tool_input.get("file_path")
    if not isinstance(path, str) or not path.lower().endswith(".md"):
        return None
    home = os.environ.get("HOME") or os.path.expanduser("~")
    full = home + path[1:] if path.startswith("~/") else path
    if not os.path.isabs(full):
        if not isinstance(cwd, str) or not cwd:
            return None
        full = os.path.join(cwd, full)
    real = os.path.realpath(full)
    for sub in MD_ROOTS:
        root = os.path.realpath(os.path.join(home, sub)) + os.sep
        if real.startswith(root):
            parts = real[len(root) :].split(os.sep)
            break
    else:
        return None
    name = parts[-1]
    if MD_SKIP_DIRS.intersection(parts[:-1]) or name.lower() in MD_SKIP_NAMES or os.path.exists(real):
        return None
    content = tool_input.get("content")
    first = content.split("\n", 1)[0] if isinstance(content, str) else ""
    if MARKER.search(name) or MARKER.search(first):
        return None
    return path


def verdict(payload):
    try:
        ti = payload.get("tool_input")
        tool = payload.get("tool_name")
        if not isinstance(ti, dict):
            return {}
        if tool == "Bash":
            hit = zsh_split(ti.get("command"))
            if hit and hit[1]:
                return {"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "deny",
                                               "permissionDecisionReason": ZSH_DENY.format(v=hit[0])}}
            if hit:
                return {"hookSpecificOutput": {"hookEventName": "PreToolUse", "additionalContext": ZSH_WARN.format(v=hit[0])}}
        elif tool == "Write":
            p = new_md(ti, payload.get("cwd"))
            if p:
                return {"hookSpecificOutput": {"hookEventName": "PreToolUse", "additionalContext": MD_WARN.format(p=p)}}
    except Exception:
        pass
    return {}


def main():
    try:
        out = verdict(json.load(sys.stdin))
    except Exception:
        out = {}
    print(json.dumps(out))


if __name__ == "__main__":
    main()
