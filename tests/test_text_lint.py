"""scripts/text-lint.py: each check blocks its violation and lets the clean case pass; the kit itself is clean.
Also scripts/goal-run.sh, which enforces the /goal rule claude/CLAUDE.md used to spell out."""
import importlib.util, os, shutil, subprocess, sys, tempfile, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("text_lint", ROOT / "scripts/text-lint.py")
tl = importlib.util.module_from_spec(spec)
spec.loader.exec_module(tl)


TEMP = []


def tearDownModule():
    for d in TEMP:
        shutil.rmtree(d, ignore_errors=True)


def tmp():
    d = Path(tempfile.mkdtemp())
    TEMP.append(d)
    return d


def repo(files):
    d = tmp()
    subprocess.run(["git", "init", "-q", str(d)], check=True)
    for name, text in {"skills/emode/SKILL.md": "---\nname: emode\n---\n", **files}.items():
        (d / name).parent.mkdir(parents=True, exist_ok=True)
        (d / name).write_text(text)
    subprocess.run(["git", "-C", str(d), "add", "-A"], check=True)
    return d


def checks(files):
    return [f[0] for f in tl.lint(repo(files))]


class TextLint(unittest.TestCase):
    def test_machine_path_blocks_home_paths_and_passes_tilde(self):
        self.assertEqual(checks({"docs/a.md": "see /Users/someone/x\n"}), ["machine-path"])
        self.assertEqual(checks({"x.template": "C:\\Users\\someone\\x\n"}), ["machine-path"])
        self.assertEqual(checks({"docs/a.md": "see ~/Projects/x and src/users/api.ts\n"}), [])
        self.assertEqual(checks({"tests/t.py": "'/Users/u/x'\n"}), [])
        self.assertEqual(checks({"docs/a.md": "https://example.com/home/docs and /work/home/runner\n"}), [])
        self.assertEqual(checks({"docs/a.md": "C:/Users/someone/x\n"}), ["machine-path"])
        self.assertEqual(checks({"docs/a.md": "file:///Users/someone/x\n"}), ["machine-path"])

    def test_stale_path_blocks_old_state_dir(self):
        self.assertEqual(checks({"PROJECT.md": "See `.cursor/state/checkpoint.json`\n"}), ["stale-path"])
        self.assertEqual(checks({"docs/a.md": "plugin `hooks/hooks.json` (SPEC D6 plans it)\n"}), [])
        self.assertEqual(checks({"docs/a.md": "hooks migrate legacy `.cursor/state` once\n"}), [])
        self.assertEqual(checks({"docs/a.md": "write `.cursor/state/x.json` (legacy installs too)\n"}), ["stale-path"])
        self.assertEqual(checks({"PROJECT.md": "| 2026-08-29 | Checkpoints in `.cursor/state/checkpoint.json` |\n"}), [])
        self.assertEqual(checks({"docs/DECISIONS.md": "| 8 | `.cursor/state/checkpoint.json` |\n"}), [])

    def test_slash_ref_blocks_unknown_commands(self):
        self.assertEqual(checks({"docs/a.md": "run `/dev-workflow`\n"}), ["slash-ref"])
        self.assertEqual(checks({"docs/a.md": "run `/emode`, `/poteto-mode`, pstack `/recall`\n"}), [])

    def test_doc_index_blocks_an_unlisted_doc(self):
        files = {"docs/tools/README.md": "[01](01-a.md)\n", "docs/tools/01-a.md": "a\n", "docs/tools/02-b.md": "b\n"}
        self.assertEqual(checks(files), ["doc-index"])
        files["docs/tools/README.md"] += "[02](./02-b.md)\n"
        self.assertEqual(checks(files), [])

    def test_unstaged_delete_is_skipped_not_a_crash(self):
        d = repo({"docs/a.md": "x\n"})
        (d / "docs/a.md").unlink()
        self.assertEqual(tl.lint(d), [])

    def test_non_utf8_text_is_a_failure_not_a_crash(self):
        d = repo({})
        (d / "docs").mkdir()
        (d / "docs/latin.md").write_bytes("não".encode("latin-1"))
        subprocess.run(["git", "-C", str(d), "add", "-A"], check=True)
        self.assertEqual([f[0] for f in tl.lint(d)], ["encoding"])

    def test_outside_git_every_file_is_checked(self):
        d = tmp()
        (d / "docs").mkdir()
        (d / "docs/a.md").write_text("see /Users/someone/x\n")
        self.assertEqual([f[0] for f in tl.lint(d)], ["machine-path"])

    def test_kit_is_clean(self):
        r = subprocess.run([sys.executable, str(ROOT / "scripts/text-lint.py")], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stdout)


class GoalRun(unittest.TestCase):
    def run_goal(self, d):
        env = {**os.environ, "DRY_RUN": "1"}
        return subprocess.run(["bash", str(ROOT / "scripts/goal-run.sh"), str(d), "5"], capture_output=True, text=True, env=env)

    def test_refuses_a_project_without_executable_verify(self):
        d = tmp()
        self.assertEqual(self.run_goal(d).returncode, 2)

    def test_condition_makes_claude_show_the_verify_exit_code(self):
        d = tmp()
        (d / "scripts").mkdir()
        (d / "scripts/verify").write_text("#!/bin/sh\n")
        (d / "scripts/verify").chmod(0o755)
        r = self.run_goal(d)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("scripts/verify exits 0 (run it and show its exit code)", r.stdout.replace("\\", ""))


if __name__ == "__main__":
    unittest.main()
