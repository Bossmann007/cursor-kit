"""Tests for merge-safe hooks.json companion preservation."""
from __future__ import annotations

import importlib.util
import json
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MERGE_PATH = ROOT / "scripts" / "merge-hooks-json.py"


def _load_merge():
    spec = importlib.util.spec_from_file_location("merge_hooks_json", MERGE_PATH)
    mod = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(mod)
    return mod


class MergeHooksJsonTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.merge = _load_merge()

    def test_fresh_install_writes_kit(self):
        kit = {
            "version": 1,
            "hooks": {
                "sessionStart": [{"command": "python3 /tmp/hooks/checkpoint-session.py"}],
            },
        }
        out = self.merge.merge_hooks(None, kit)
        self.assertEqual(out, kit)

    def test_preserves_ai_memory_and_rtk(self):
        kit = {
            "version": 1,
            "hooks": {
                "sessionStart": [
                    {"command": "python3 /new/hooks/checkpoint-session.py"}
                ],
                "stop": [{"command": "python3 /new/hooks/checkpoint-stop.py"}],
            },
        }
        existing = {
            "version": 1,
            "hooks": {
                "sessionStart": [
                    {"command": "python3 /old/hooks/checkpoint-session.py"},
                    {
                        "command": "/Applications/ai-memory/ai-memory hook --event sessionStart"
                    },
                ],
                "stop": [{"command": "python3 /old/hooks/checkpoint-stop.py"}],
                "preToolUse": [{"command": "rtk hook cursor", "matcher": "Shell"}],
            },
        }
        out = self.merge.merge_hooks(existing, kit)
        session = out["hooks"]["sessionStart"]
        self.assertEqual(session[0]["command"], "python3 /new/hooks/checkpoint-session.py")
        self.assertTrue(any("ai-memory" in e.get("command", "") for e in session))
        self.assertEqual(out["hooks"]["preToolUse"][0]["command"], "rtk hook cursor")
        self.assertEqual(out["hooks"]["stop"][0]["command"], "python3 /new/hooks/checkpoint-stop.py")

    def test_cleans_legacy_hooks_of_an_old_install(self):
        h = "/home/u/.cursor/hooks"
        kit = json.loads((ROOT / "templates" / "hooks.json.template").read_text().replace("__CURSOR_HOOKS_DIR__", h))
        old = {
            "version": 1,
            "hooks": {
                "sessionStart": [
                    {"command": f"python3 {h}/token-engine-session.py"},
                    {"command": "/Applications/ai-memory/ai-memory hook --event sessionStart"},
                ],
                "postToolUse": [
                    {"command": f"python3 {h}/compress-tool-output.py", "matcher": "Shell|Read"},
                    {"command": "rtk hook cursor", "matcher": "Shell"},
                ],
                "afterFileEdit": [{"command": f"python3 {h}/te-filter-output.py"}, {"command": "my-formatter"},
                                  {"command": r"python3 C:\Users\u\.cursor\hooks\te-filter-output.py"},  # Windows paths
                                  {"command": "my-lint --skip te-filter-output.py"}],  # a mention is not the script
                "legacyOnly": [{"command": f"python3 {h}/compress-tool-output.py"}],
            },
        }
        out = self.merge.merge_hooks(old, kit)
        cmds = {ev: [e["command"] for e in es] for ev, es in out["hooks"].items()}
        every = [c for cs in cmds.values() for c in cs]
        for name in ("token-engine-session.py", "te-filter-output.py", "compress-tool-output.py"):
            self.assertFalse([c for c in every if name in c and not c.startswith("my-lint")], name)
        self.assertIn("my-lint --skip te-filter-output.py", cmds["afterFileEdit"])
        self.assertEqual(sum("checkpoint-session.py" in c for c in cmds["sessionStart"]), 1)
        self.assertIn("/Applications/ai-memory/ai-memory hook --event sessionStart", cmds["sessionStart"])
        self.assertEqual(cmds["postToolUse"], ["rtk hook cursor"])  # no longer a kit event: companions stay
        self.assertIn("my-formatter", cmds["afterFileEdit"])
        self.assertNotIn("legacyOnly", out["hooks"])  # an event left empty is dropped
        self.assertEqual(self.merge.merge_hooks(out, kit), out)  # a second merge changes nothing

    def test_cli_roundtrip(self):
        kit = {
            "version": 1,
            "hooks": {
                "afterFileEdit": [
                    {"command": "python3 /h/track-edits.py"}
                ]
            },
        }
        existing = {
            "version": 1,
            "hooks": {
                "afterFileEdit": [
                    {"command": "python3 /old/track-edits.py"},
                    {"command": "ai-memory hook --event afterFileEdit"},
                ]
            },
        }
        with tempfile.TemporaryDirectory() as td:
            td_path = Path(td)
            kit_path = td_path / "kit.json"
            existing_path = td_path / "existing.json"
            out_path = td_path / "out.json"
            kit_path.write_text(json.dumps(kit), encoding="utf-8")
            existing_path.write_text(json.dumps(existing), encoding="utf-8")
            import subprocess

            proc = subprocess.run(
                [
                    "python3",
                    str(MERGE_PATH),
                    "--kit",
                    str(kit_path),
                    "--existing",
                    str(existing_path),
                    "--out",
                    str(out_path),
                ],
                check=True,
                capture_output=True,
                text=True,
            )
            self.assertEqual(proc.returncode, 0)
            merged = json.loads(out_path.read_text(encoding="utf-8"))
            cmds = [e["command"] for e in merged["hooks"]["afterFileEdit"]]
            self.assertEqual(cmds[0], "python3 /h/track-edits.py")
            self.assertIn("ai-memory hook --event afterFileEdit", cmds)


if __name__ == "__main__":
    unittest.main()
