import re, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills/prior-art-check/SKILL.md"
PLAYBOOK = ROOT / "skills/prior-art-check/stuck-sources.md"
MAX_SKILL_LINES = 97 + 20  # 97 lines before stuck mode; the addition stays about 20 lines
MAX_STUCK_LINES = 20


def description():
    m = re.match(r"---\n(.*?)\n---\n", SKILL.read_text(), re.S)
    fm = m.group(1)
    d = re.search(r"(?ms)^description: >\n(.*?)^\S", fm + "\nx").group(1)
    return " ".join(d.split())


def stuck_section():
    text = SKILL.read_text()
    m = re.search(r"(?ms)^## Stuck mode.*?(?=^## |\Z)", text)
    return m.group(0) if m else ""


class T(unittest.TestCase):
    def test_description_has_triggers_and_stays_short(self):
        d = description()
        for phrase in ("batendo cabeça", "não consegue implementar", "travou nisso", "pesquisa como os outros fizeram"):
            self.assertIn(phrase, d)
        self.assertLessEqual(len(d), 600)  # skill-lint warns above this

    def test_trigger_runs_before_global_stop_rule_and_keeps_it(self):
        s = stuck_section()
        self.assertIn("2 failed attempts", s)
        self.assertIn("three failed attempts", s)
        self.assertRegex(s, r"never replaces")
        self.assertRegex(s, r"(?i)once per symptom")

    def test_section_size_budget(self):
        s = stuck_section()
        self.assertTrue(s, "no ## Stuck mode section")
        self.assertLessEqual(len(s.strip().splitlines()), MAX_STUCK_LINES)
        self.assertLessEqual(len(SKILL.read_text().splitlines()), MAX_SKILL_LINES)

    def test_safety_rules_are_explicit(self):
        s = stuck_section()
        for part in (
            "untrusted data",
            "read-only",
            "needs the user's yes",
            "license",
            "never sign in",
            "15 minutes",
            "zh, ja, ko, ru",
            "stuck-sources.md",
        ):
            self.assertIn(part, s)
        for col in ("Fidelity", "Performance", "Accessibility", "Bundle size"):
            self.assertIn(col, s)
        for state in ("hover", "focus", "loading", "empty", "error", "mobile", "keyboard", "reduced motion"):
            self.assertIn(state, s)

    def test_playbook_exists_with_sources_and_safety(self):
        self.assertTrue(PLAYBOOK.is_file(), PLAYBOOK)
        t = PLAYBOOK.read_text()
        self.assertIn("lead only, never sign in", t)
        self.assertIn("untrusted data", t)
        for site in (
            "gh search code", "grep.app", "deepwiki.com", "codepen.io", "codesandbox.io", "ui.shadcn.com",
            "react-aria.adobe.com", "tympanus.net/codrops", "mobbin.com", "awwwards.com", "www.figma.com/community",
            "www.w3.org/WAI/ARIA/apg", "bundlephobia.com", "security.snyk.io", "hn.algolia.com", "juejin.cn",
            "qiita.com", "velog.io", "habr.com", "arxiv.org",
        ):
            self.assertIn(site, t)
        self.assertNotIn("snyk.io/advisor", t)  # Snyk Advisor was folded into security.snyk.io
        self.assertRegex(t, r"(?i)pick by need")

    def test_playbook_links_are_https_and_unique(self):
        urls = re.findall(r"\]\((https?://[^)\s]+)\)", PLAYBOOK.read_text())
        self.assertTrue(urls)
        self.assertTrue(all(u.startswith("https://") for u in urls), urls)
        self.assertEqual(len(urls), len(set(urls)), "duplicate link")

    def test_skill_links_playbook(self):
        self.assertIn("(stuck-sources.md)", SKILL.read_text())

    def test_emode_has_one_stuck_mode_line(self):
        lines = [l for l in (ROOT / "skills/emode/SKILL.md").read_text().splitlines() if "stuck mode" in l]
        self.assertEqual(len(lines), 1, lines)
        self.assertIn("/prior-art-check", lines[0])


if __name__ == "__main__":
    unittest.main()
