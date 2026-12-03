import shutil, subprocess, sys, tempfile, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts/validate-docs.py"


def run(root=None):
    return subprocess.run([sys.executable, str(SCRIPT), *([str(root)] if root else [])], capture_output=True, text=True)


class T(unittest.TestCase):
    def test_local_links_resolve(self):
        r = run()
        self.assertEqual(r.returncode, 0, r.stdout)

    def test_broken_link_in_any_tracked_doc_fails_and_fixed_passes(self):
        d = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, d, ignore_errors=True)
        subprocess.run(["git", "init", "-q", str(d)], check=True)
        (d / "rules").mkdir()
        (d / "rules/r.mdc").write_text("see [x](missing.md)\n")
        (d / "rules/introdução.md").write_text("see [y](nada.md)\n")
        subprocess.run(["git", "-C", str(d), "add", "-A"], check=True)
        r = run(d)
        self.assertEqual(r.returncode, 1, r.stdout)
        self.assertIn("rules/r.mdc: missing.md", r.stdout)
        self.assertIn("rules/introdução.md: nada.md", r.stdout)
        (d / "rules/missing.md").write_text("x\n")
        (d / "rules/nada.md").write_text("x\n")
        subprocess.run(["git", "-C", str(d), "add", "-A"], check=True)
        self.assertEqual(run(d).returncode, 0)


if __name__ == "__main__":
    unittest.main()
