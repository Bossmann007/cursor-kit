"""scripts/no-new-comments.py: fails on added comment lines, passes on clean diffs."""

from __future__ import annotations

import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "no-new-comments.py"
GIT = ["git", "-c", "user.name=t", "-c", "user.email=t@example.com", "-c", "commit.gpgsign=false"]


class NoNewCommentsTests(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.repo = Path(self._tmp.name)
        self.git("init", "-q")
        self.write("a.py", "#!/usr/bin/env python3\nx = 1\n")
        self.write("run.sh", "#!/bin/sh\necho hi\n")
        self.write("old.py", "# existing comment\ny = 2\n")
        self.git("add", "-A")
        self.git("commit", "-q", "-m", "base")

    def git(self, *args: str) -> None:
        subprocess.run([*GIT, "-C", str(self.repo), *args], check=True, capture_output=True)

    def write(self, name: str, text: str) -> None:
        (self.repo / name).write_text(text)

    def check(self) -> subprocess.CompletedProcess:
        return subprocess.run([sys.executable, str(SCRIPT), "--root", str(self.repo), "--base", "HEAD"],
                              capture_output=True, text=True)

    def test_clean_diff_passes(self) -> None:
        self.write("a.py", "#!/usr/bin/env python3\nx = 1\ny = 2  # trailing is out of scope\n")
        self.git("add", "-A")
        r = self.check()
        self.assertEqual(r.returncode, 0, r.stdout)

    def test_existing_comment_is_not_blamed(self) -> None:
        self.write("old.py", "# existing comment\ny = 3\n")
        self.assertEqual(self.check().returncode, 0)

    def test_added_python_comment_fails_with_file_line_and_fix(self) -> None:
        self.write("a.py", "#!/usr/bin/env python3\nx = 1\n# why\ny = 2\n")
        r = self.check()
        self.assertEqual(r.returncode, 1)
        self.assertIn("a.py:3:", r.stdout)
        self.assertIn("delete the comment; encode the constraint as a test, assert or name", r.stdout)

    def test_hash_inside_a_python_string_is_not_a_comment(self) -> None:
        self.write("a.py", '#!/usr/bin/env python3\nx = """\n# not a comment\n"""\n')
        self.assertEqual(self.check().returncode, 0)

    def test_shebang_is_allowed_in_a_new_file_but_a_second_hash_line_is_not(self) -> None:
        self.write("new.sh", "#!/bin/sh\necho hi\n")
        self.assertEqual(self.check().returncode, 0)
        self.write("new.sh", "#!/bin/sh\n# note\necho hi\n")
        r = self.check()
        self.assertEqual(r.returncode, 1)
        self.assertIn("new.sh:2:", r.stdout)

    def test_js_slash_and_block_comments_fail(self) -> None:
        self.write("m.mjs", "const a = 1;\n// why\n/* more */\nconst b = 2;\n")
        r = self.check()
        self.assertEqual(r.returncode, 1)
        self.assertIn("m.mjs:2:", r.stdout)
        self.assertIn("m.mjs:3:", r.stdout)

    def test_other_extensions_are_ignored(self) -> None:
        self.write("notes.md", "# heading\n")
        self.write("cfg.yml", "# comment\nk: v\n")
        self.assertEqual(self.check().returncode, 0)

    def test_path_with_space_and_non_ascii_is_checked(self) -> None:
        self.write("notas é.py", "x = 1\n")
        self.git("add", "-A")
        self.git("commit", "-q", "-m", "named")
        self.write("notas é.py", "x = 1\n# why\n")
        r = self.check()
        self.assertEqual(r.returncode, 1, r.stdout)
        self.assertIn(":2:", r.stdout)

    def test_root_below_the_repo_top_checks_its_own_files(self) -> None:
        (self.repo / "sub").mkdir()
        self.write("sub/s.py", "x = 1\n")
        self.git("add", "-A")
        self.git("commit", "-q", "-m", "sub")
        self.write("sub/s.py", "x = 1\n# why\n")
        r = subprocess.run([sys.executable, str(SCRIPT), "--root", str(self.repo / "sub"), "--base", "HEAD"],
                           capture_output=True, text=True)
        self.assertEqual(r.returncode, 1, r.stdout)
        self.assertIn("s.py:2:", r.stdout)

    def commented_module(self) -> str:
        return "# one\nx = 1\n# two\ny = 2\n# three\nz = 3\nw = 4\nv = 5\nu = 6\nt = 7\n"

    def test_pure_rename_with_comments_passes(self) -> None:
        self.write("big.py", self.commented_module())
        self.git("add", "-A")
        self.git("commit", "-q", "-m", "big")
        self.git("mv", "big.py", "big2.py")
        r = self.check()
        self.assertEqual(r.returncode, 0, r.stdout)

    def test_rename_plus_one_new_comment_fails_with_exactly_one(self) -> None:
        self.write("big.py", self.commented_module())
        self.git("add", "-A")
        self.git("commit", "-q", "-m", "big")
        self.git("mv", "big.py", "big2.py")
        self.write("big2.py", self.commented_module() + "# four\n")
        r = self.check()
        self.assertEqual(r.returncode, 1, r.stdout)
        self.assertIn("big2.py:11:", r.stdout)
        self.assertIn("FAIL: 1 comment line(s)", r.stdout)

    def test_extensionless_python_shebang_new_comment_fails(self) -> None:
        self.write("tool", "#!/usr/bin/env python3\nx = 1\n")
        self.git("add", "-A")
        self.git("commit", "-q", "-m", "tool")
        self.write("tool", "#!/usr/bin/env python3\nx = 1\n# why\n")
        r = self.check()
        self.assertEqual(r.returncode, 1, r.stdout)
        self.assertIn("tool:3:", r.stdout)

    def test_extensionless_bash_shebang_new_comment_fails(self) -> None:
        self.write("deploy", "#!/usr/bin/env bash\nset -e\n")
        self.git("add", "-A")
        self.git("commit", "-q", "-m", "deploy")
        self.write("deploy", "#!/usr/bin/env bash\nset -e\n# why\n")
        r = self.check()
        self.assertEqual(r.returncode, 1, r.stdout)
        self.assertIn("deploy:3:", r.stdout)

    def test_extensionless_node_shebang_slash_comment_fails(self) -> None:
        self.write("cli", "#!/usr/bin/env -S node\nconst a = 1;\n// why\n")
        r = self.check()
        self.assertEqual(r.returncode, 1, r.stdout)
        self.assertIn("cli:3:", r.stdout)

    def test_extensionless_without_a_known_shebang_is_ignored(self) -> None:
        self.write("Makefile", "# build\nall:\n\ttrue\n")
        self.write("fishy", "#!/usr/bin/env fish\n# note\necho hi\n")
        self.assertEqual(self.check().returncode, 0)

    def test_extensionless_shebang_alone_is_not_a_comment(self) -> None:
        self.write("fresh", "#!/bin/sh\necho hi\n")
        self.assertEqual(self.check().returncode, 0)

    def config(self, key: str, value: str) -> None:
        self.git("config", key, value)

    def test_external_diff_driver_cannot_hide_a_new_comment(self) -> None:
        self.config("diff.external", "true")
        self.write("a.py", "#!/usr/bin/env python3\nx = 1\n# why\n")
        r = self.check()
        self.assertEqual(r.returncode, 1, r.stdout)
        self.assertIn("a.py:3:", r.stdout)

    def test_textconv_driver_cannot_hide_a_new_comment(self) -> None:
        self.write(".gitattributes", "*.py diff=blank\n")
        self.config("diff.blank.textconv", "true")
        self.git("add", "-A")
        self.git("commit", "-q", "-m", "attrs")
        self.write("a.py", "#!/usr/bin/env python3\nx = 1\n# why\n")
        r = self.check()
        self.assertEqual(r.returncode, 1, r.stdout)
        self.assertIn("a.py:3:", r.stdout)

    def test_diff_attribute_cannot_hide_a_new_comment(self) -> None:
        for attrs in ("*.py -diff\n", "*.py binary\n"):
            with self.subTest(attrs=attrs):
                self.write(".gitattributes", attrs)
                self.write("a.py", "#!/usr/bin/env python3\nx = 1\n# why\n")
                r = self.check()
                self.assertEqual(r.returncode, 1, r.stdout)
                self.assertIn("a.py:3:", r.stdout)

    def outside_commented_file(self) -> Path:
        outside = tempfile.TemporaryDirectory()
        self.addCleanup(outside.cleanup)
        target = Path(outside.name) / "target.py"
        target.write_text("# outside\nx = 1\n")
        return target

    def test_untracked_symlink_is_not_read(self) -> None:
        os.symlink(self.outside_commented_file(), self.repo / "link.py")
        r = self.check()
        self.assertEqual(r.returncode, 0, r.stdout)

    def test_staged_symlink_is_not_read(self) -> None:
        os.symlink(self.outside_commented_file(), self.repo / "link.py")
        self.git("add", "link.py")
        r = self.check()
        self.assertEqual(r.returncode, 0, r.stdout)

    def test_missing_base_fails_when_ci_is_set(self) -> None:
        env = {"PATH": "/usr/bin:/bin:/usr/local/bin:/opt/homebrew/bin", "CI": "1"}
        r = subprocess.run([sys.executable, str(SCRIPT), "--root", str(self.repo), "--base", "no-such-ref"],
                           capture_output=True, text=True, env=env)
        self.assertEqual(r.returncode, 1)
        self.assertIn("SKIPPED", r.stdout)

    def test_unknown_base_is_skipped(self) -> None:
        env = {k: v for k, v in os.environ.items() if k != "CI"}
        r = subprocess.run([sys.executable, str(SCRIPT), "--root", str(self.repo), "--base", "no-such-ref"],
                           capture_output=True, text=True, env=env)
        self.assertEqual(r.returncode, 0)
        self.assertIn("SKIPPED", r.stdout)


if __name__ == "__main__":
    unittest.main()
