"""Kit Claude settings: deny rules, hook timeouts, merge behaviour, hook guard."""

from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "hooks"))
import cursor_state  # noqa: E402


class ClaudeSettingsTests(unittest.TestCase):
    def test_template_hooks_have_timeouts_and_deny_rules(self) -> None:
        t = json.loads((ROOT / "templates" / "claude-hooks.json.template").read_text())
        for groups in t["hooks"].values():
            for g in groups:
                for h in g["hooks"]:
                    self.assertIn("timeout", h, h["command"])
        self.assertIn("Read(~/.claude/.credentials.json)", t["permissions"]["deny"])

    def test_merge_adds_timeouts_drops_empty_matcher_and_unions_deny(self) -> None:
        existing = {
            "permissions": {"deny": ["Read(~/.ssh/**)"]},
            "hooks": {
                "Stop": [{"matcher": "", "hooks": [{"type": "command", "command": "other-tool stop"}]}],
                "SessionEnd": [{"hooks": [{"type": "command", "command": "other-tool end"}]}],
                "PreToolUse": [{"matcher": "*", "hooks": [{"type": "command", "command": "x", "timeout": 3}]}],
            },
        }
        with tempfile.TemporaryDirectory() as d:
            ex, out = Path(d) / "s.json", Path(d) / "o.json"
            ex.write_text(json.dumps(existing))
            subprocess.run([sys.executable, str(ROOT / "scripts/merge-claude-settings.py"),
                            "--kit", str(ROOT / "templates" / "claude-hooks.json.template"), "--existing", str(ex), "--out", str(out)], check=True)
            m = json.loads(out.read_text())
        other_stop = m["hooks"]["Stop"][0]
        self.assertNotIn("matcher", other_stop)
        self.assertEqual(other_stop["hooks"][0]["timeout"], 10)
        self.assertEqual(m["hooks"]["SessionEnd"][0]["hooks"][0]["timeout"], 2)
        self.assertEqual(m["hooks"]["PreToolUse"][0]["hooks"][0]["timeout"], 3)
        deny = m["permissions"]["deny"]
        self.assertEqual(deny.count("Read(~/.ssh/**)"), 1)
        self.assertIn("Read(**/.env)", deny)

    def test_merge_cleans_legacy_hooks_of_an_old_install(self) -> None:
        # What an earlier kit wrote into settings.json (hooks dir and venv python resolved), plus other owners' hooks.
        h, te = "/home/u/.claude/hooks", "/home/u/Projects/token-engine/.venv/bin/python"
        cmd = lambda c, **k: {"type": "command", "command": c, "timeout": 5, **k}
        old = {"hooks": {
            "SessionStart": [{"hooks": [cmd(f"python3 {h}/token-engine-session.py")]},
                             {"hooks": [cmd("/Applications/ai-memory/ai-memory hook --event SessionStart")]}],
            "PostToolUse": [{"matcher": "Bash", "hooks": [cmd(f"{te} {h}/te-filter-output.py")]},
                            {"matcher": "Bash", "hooks": [cmd("rtk hook claude")]},
                            {"matcher": "Bash", "hooks": [cmd(f"{te} {h}/te-filter-output.py"), cmd("my-linter --post")]},
                            {"hooks": [cmd(r"python3 C:\Users\u\.claude\hooks\te-filter-output.py")]},  # Windows paths
                            {"hooks": [cmd("my-lint --skip te-filter-output.py")]},  # a mention is not the script
                            {"matcher": "Edit|Write|MultiEdit|NotebookEdit", "hooks": [cmd(f"python3 {h}/track-edits.py")]}],
            "Stop": [{"hooks": [cmd(f"python3 {h}/checkpoint-stop.py")]}, {"hooks": [cmd("my-stop")]}],
            "Legacy": [{"hooks": [cmd(f"python3 {h}/compress-tool-output.py")]}],
        }}
        legacy = ("token-engine-session.py", "te-filter-output.py", "compress-tool-output.py")
        with tempfile.TemporaryDirectory() as d:
            kit, cur = Path(d) / "kit.json", Path(d) / "s.json"
            kit.write_text((ROOT / "templates" / "claude-hooks.json.template").read_text().replace("__CLAUDE_HOOKS_DIR__", h))
            cur.write_text(json.dumps(old))
            outs = []
            for _ in range(2):  # the second merge must change nothing
                subprocess.run([sys.executable, str(ROOT / "scripts/merge-claude-settings.py"), "--kit", str(kit),
                                "--existing", str(cur), "--out", str(cur)], check=True)
                outs.append(cur.read_text())
        m = json.loads(outs[0])
        cmds = {ev: [x["command"] for g in gs for x in g["hooks"]] for ev, gs in m["hooks"].items()}
        every = [c for cs in cmds.values() for c in cs]
        for name in legacy:
            self.assertFalse([c for c in every if name in c and not c.startswith("my-lint")], name)
        self.assertIn("my-lint --skip te-filter-output.py", cmds["PostToolUse"])
        self.assertEqual(sum("checkpoint-session.py" in c for c in cmds["SessionStart"]), 1)
        self.assertEqual(sum("checkpoint-stop.py" in c for c in cmds["Stop"]), 1)
        self.assertIn("/Applications/ai-memory/ai-memory hook --event SessionStart", cmds["SessionStart"])
        self.assertIn("rtk hook claude", cmds["PostToolUse"])
        self.assertIn("my-linter --post", cmds["PostToolUse"])  # a user hook sharing a group with a legacy one stays
        self.assertIn("my-stop", cmds["Stop"])
        self.assertNotIn("Legacy", m["hooks"])  # an event left empty is dropped
        self.assertEqual(outs[0], outs[1])

    def test_pretool_checks_is_wired_once_and_merge_is_idempotent(self) -> None:
        # Render like sync-claude.sh does, then merge twice into a settings file that has a foreign PreToolUse hook.
        h = "/home/u/.claude/hooks"
        rendered = (ROOT / "templates" / "claude-hooks.json.template").read_text().replace("__CLAUDE_HOOKS_DIR__", h)
        kit_json = json.loads(rendered)  # valid JSON after rendering
        cmd = f"python3 -I {h}/pretool-checks.py"

        def entries(settings: dict) -> list[tuple[str, str, dict]]:
            return [(ev, g.get("matcher", ""), x) for ev, gs in settings["hooks"].items() for g in gs
                    for x in g["hooks"] if "pretool-checks.py" in x["command"]]

        found = entries(kit_json)
        self.assertEqual(len(found), 1, found)
        ev, matcher, hook = found[0]
        self.assertEqual((ev, matcher, hook["command"]), ("PreToolUse", "Bash|Write", cmd))
        self.assertIn("timeout", hook)
        self.assertNotIn("async", hook)  # it must be able to deny

        foreign = {"type": "command", "command": "other-tool pre", "timeout": 3}
        with tempfile.TemporaryDirectory() as d:
            kit, cur = Path(d) / "kit.json", Path(d) / "s.json"
            kit.write_text(rendered)
            cur.write_text(json.dumps({"hooks": {"PreToolUse": [{"matcher": "Bash", "hooks": [foreign]}]}}))
            outs = []
            for _ in range(2):
                subprocess.run([sys.executable, str(ROOT / "scripts/merge-claude-settings.py"), "--kit", str(kit),
                                "--existing", str(cur), "--out", str(cur)], check=True)
                outs.append(cur.read_text())
        merged = json.loads(outs[1])
        self.assertEqual(len(entries(merged)), 1)
        pre = [x["command"] for g in merged["hooks"]["PreToolUse"] for x in g["hooks"]]
        self.assertEqual(sum("backup-before-edit.py" in c for c in pre), 1)
        self.assertIn("other-tool pre", pre)
        self.assertEqual(outs[0], outs[1])

    def test_should_run_needs_project_and_respects_switches(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            self.assertFalse(cursor_state.should_run("track-edits", root))
            (root / ".git").mkdir()
            self.assertTrue(cursor_state.should_run("track-edits", root))
            os.environ["CLAUDE_DISABLED_HOOKS"] = "track-edits"
            try:
                self.assertFalse(cursor_state.should_run("track-edits", root))
                self.assertTrue(cursor_state.should_run("tool-failure", root))
            finally:
                del os.environ["CLAUDE_DISABLED_HOOKS"]
            os.environ["CLAUDE_HOOKS_PROFILE"] = "minimal"
            try:
                self.assertFalse(cursor_state.should_run("tool-failure", root))
            finally:
                del os.environ["CLAUDE_HOOKS_PROFILE"]


if __name__ == "__main__":
    unittest.main()
