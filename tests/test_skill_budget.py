"""Text budgets as a ratchet (SPEC D4 / section 8, first slice): each measured size must stay at or under
tests/budgets.json, and a PR may lower a budget but never raise it above the base branch's value.
Only skill text and root instructions are budgeted; new docs (SPEC, guide, CHANGELOG) are not.
A key that the base branch does not have yet starts at whatever value its PR sets."""
import importlib.util, json, os, subprocess, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BUDGETS = ROOT / "tests/budgets.json"
spec = importlib.util.spec_from_file_location("text_lint", ROOT / "scripts/text-lint.py")
tl = importlib.util.module_from_spec(spec)
spec.loader.exec_module(tl)
ROOT_INSTRUCTIONS = ("AGENTS.md", "PROJECT.md", "claude/CLAUDE.md")


def measure(root=ROOT):
    return {
        "skill_md_lines": sum(len((root / p).read_text(encoding="utf-8").splitlines())
                              for p in tl.tracked(root, "skills/*/SKILL.md") if (root / p).is_file()),
        "skills_md_lines": sum(len((root / p).read_text(encoding="utf-8").splitlines())
                               for p in tl.tracked(root, "skills/**/*.md") if (root / p).is_file()),
        # A missing file counts 0 (SPEC PR 7b moves claude/ to the overlay).
        "root_instruction_bytes": sum((root / p).stat().st_size for p in ROOT_INSTRUCTIONS if (root / p).is_file()),
    }


def over(measured, budgets):
    return {k: (measured[k], budgets[k]) for k in budgets if measured[k] > budgets[k]}


def raised(budgets, base):
    return {k: (budgets[k], base[k]) for k in budgets if k in base and budgets[k] > base[k]}


def base_budgets(ref="origin/master"):
    r = subprocess.run(["git", "-C", str(ROOT), "show", f"{ref}:tests/budgets.json"], capture_output=True, text=True)
    return json.loads(r.stdout) if r.returncode == 0 else None


class T(unittest.TestCase):
    def test_over_budget_fails_and_at_budget_passes(self):
        self.assertEqual(over({"a": 11}, {"a": 10}), {"a": (11, 10)})
        self.assertEqual(over({"a": 10}, {"a": 10}), {})

    def test_raising_a_budget_fails_and_lowering_passes(self):
        self.assertEqual(raised({"a": 11}, {"a": 10}), {"a": (11, 10)})
        self.assertEqual(raised({"a": 9}, {"a": 10}), {})

    def test_new_doc_outside_skills_is_not_budgeted(self):
        import shutil, tempfile
        d = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, d, ignore_errors=True)
        subprocess.run(["git", "init", "-q", str(d)], check=True)
        for p, text in {"skills/x/SKILL.md": "a\nb\n", "AGENTS.md": "a", "PROJECT.md": "", "claude/CLAUDE.md": ""}.items():
            (d / p).parent.mkdir(parents=True, exist_ok=True)
            (d / p).write_text(text)
        subprocess.run(["git", "-C", str(d), "add", "-A"], check=True)
        before = measure(d)
        (d / "docs").mkdir()
        (d / "docs/SPEC.md").write_text("x" * 80000)
        subprocess.run(["git", "-C", str(d), "add", "-A"], check=True)
        self.assertEqual(measure(d), before)

    def test_kit_is_within_budget(self):
        budgets = json.loads(BUDGETS.read_text())
        measured = measure()
        self.assertEqual(set(budgets), set(measured))
        self.assertEqual(over(measured, budgets), {}, f"measured {measured}")

    def test_budgets_never_raised_against_base(self):
        base = base_budgets()
        if base is None:
            if os.environ.get("GITHUB_ACTIONS") and subprocess.run(
                ["git", "-C", str(ROOT), "rev-parse", "-q", "--verify", "origin/master"], capture_output=True
            ).returncode != 0:
                self.fail("origin/master is missing: check out with fetch-depth 0")
            self.skipTest("origin/master has no tests/budgets.json yet")
        self.assertEqual(raised(json.loads(BUDGETS.read_text()), base), {})


if __name__ == "__main__":
    unittest.main()
