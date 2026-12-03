import re, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class T(unittest.TestCase):
    def test_skill_vendored_with_frontmatter(self):
        p = ROOT / "skills/be-delusional/SKILL.md"
        self.assertTrue(p.is_file(), p)
        m = re.match(r"---\n(.*?)\n---\n", p.read_text(), re.S)
        self.assertIsNotNone(m, "no frontmatter")
        self.assertRegex(m.group(1), r"(?m)^name: be-delusional$")
        self.assertIn("Adapted from DannyMac180/skills @ab09f6a (MIT)", p.read_text())

    def test_license_is_mit(self):
        p = ROOT / "skills/be-delusional/LICENSE"
        self.assertTrue(p.is_file(), p)
        self.assertIn("MIT License", p.read_text())

    def test_emode_offers_it_as_opt_in(self):
        lines = [l for l in (ROOT / "skills/emode/SKILL.md").read_text().splitlines() if "be-delusional" in l]
        self.assertEqual(len(lines), 1, lines)
        line = lines[0]
        for part in (
            "only when Enzo asks for ambition",
            "or the goal is a measurable metric",
            "never on the Small route",
            "stops for approval",
        ):
            self.assertIn(part, line)
        self.assertNotRegex(line, r"(?i)\b(always|default step)\b")

    def test_source_recorded(self):
        t = (ROOT / "docs" / "SKILLS-CURATED.md").read_text()
        self.assertIn("DannyMac180/skills @ab09f6a (MIT)", t)
        self.assertIn("vendored and adapted as skills/be-delusional", t)


if __name__ == "__main__":
    unittest.main()
