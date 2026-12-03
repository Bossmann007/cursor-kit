import os, subprocess, tempfile, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class T(unittest.TestCase):
    def test_install_scaffolds_claude_state(self):
        with tempfile.TemporaryDirectory() as d, tempfile.TemporaryDirectory() as home:
            (Path(home) / "Projects").mkdir()
            os.symlink(ROOT, Path(home) / "Projects" / "estack")
            r = subprocess.run(["bash", str(ROOT / "scripts" / "install.sh"), d], env={**os.environ, "HOME": home}, capture_output=True, text=True)
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertTrue((Path(d) / ".claude/state/checkpoint.json").exists())
            self.assertFalse((Path(d) / ".cursor/state").exists())
            self.assertIn(".claude/state/checkpoint.json", (Path(d) / ".gitignore").read_text())

    def _sync(self, script, home, **env):
        return subprocess.run(["bash", str(ROOT / script)], env={**os.environ, "HOME": home, **env}, capture_output=True, text=True)

    def test_sync_scripts_remove_only_the_legacy_files(self):
        legacy = ("token-engine-session.py", "te-filter-output.py", "compress-tool-output.py")
        with tempfile.TemporaryDirectory() as home:
            hooks_cur, hooks_cl = Path(home) / ".cursor/hooks", Path(home) / ".claude/hooks"
            rules = Path(home) / ".cursor/rules"
            for d in (hooks_cur, hooks_cl, rules):
                d.mkdir(parents=True)
            for d in (hooks_cur, hooks_cl):
                for n in (*legacy, "my-own.py"):
                    (d / n).write_text("# old\n")
            (rules / "token-engine.mdc").write_text("old\n")
            (rules / "mine.mdc").write_text("mine\n")
            for script, env in (("scripts/sync-hooks.sh", {}), ("scripts/sync-claude.sh", {"SKIP_MCP": "1", "SKIP_AI_MEMORY": "1"}),
                                ("scripts/sync-rules.sh", {})):
                r = self._sync(script, home, **env)
                self.assertEqual(r.returncode, 0, f"{script}: {r.stderr}")
            for d in (hooks_cur, hooks_cl):
                self.assertEqual([n for n in legacy if (d / n).exists()], [], d)
                self.assertTrue((d / "my-own.py").exists(), d)  # only the exact legacy names go
                self.assertTrue((d / "checkpoint-session.py").exists(), d)
            self.assertFalse((rules / "token-engine.mdc").exists())
            self.assertTrue((rules / "mine.mdc").exists())
            self.assertTrue((rules / "caveman.mdc").exists())

    def test_failed_merge_keeps_the_legacy_scripts(self):
        # The scripts go only after the settings no longer point at them: a broken settings.json must leave both alone.
        with tempfile.TemporaryDirectory() as home:
            hooks = Path(home) / ".claude/hooks"
            hooks.mkdir(parents=True)
            (hooks / "te-filter-output.py").write_text("# old\n")
            (Path(home) / ".claude/settings.json").write_text("{not json")
            r = self._sync("scripts/sync-claude.sh", home, SKIP_MCP="1", SKIP_AI_MEMORY="1")
            self.assertNotEqual(r.returncode, 0)
            self.assertTrue((hooks / "te-filter-output.py").exists())

    def test_mcp_template_is_pinned(self):
        t = (ROOT / "templates" / "mcp.json.template").read_text()
        self.assertNotIn("@latest", t)


if __name__ == "__main__":
    unittest.main()
