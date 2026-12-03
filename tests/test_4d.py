"""skills/4d: contract of the guided 4D questions (8 cards, one per AskUserQuestion call, card at the end)."""

import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills/4d/SKILL.md"
D_ORDER = ["Delegation", "Description", "Discernment", "Diligence"]


def text():
    return SKILL.read_text()


def frontmatter():
    m = re.match(r"---\n(.*?)\n---\n", text(), re.S)
    return m.group(1) if m else ""


def question_rows():
    """Rows of the question table: (id, header, rest of the row)."""
    rows = re.findall(r"(?m)^\|\s*(D[1-8])\s*\|\s*`([^`]*)`\s*\|(.*)\|\s*$", text())
    return rows


class T(unittest.TestCase):
    def test_frontmatter(self):
        self.assertTrue(SKILL.is_file(), SKILL)
        fm = frontmatter()
        self.assertRegex(fm, r"(?m)^name: 4d$")
        for trigger in ("project start", "grilling", "/4d", "4D", "AI fluency"):
            self.assertIn(trigger, fm)
        self.assertRegex(fm, r"(?i)not for every task")

    def test_eight_questions_two_per_d_in_order(self):
        rows = question_rows()
        self.assertEqual([r[0] for r in rows], [f"D{i}" for i in range(1, 9)])
        body = text()
        positions = [body.index(f"## {d}") for d in D_ORDER]
        self.assertEqual(positions, sorted(positions), "Ds out of order")
        for i, d in enumerate(D_ORDER):
            start = positions[i]
            end = positions[i + 1] if i + 1 < len(D_ORDER) else len(body)
            ids = re.findall(r"(?m)^\|\s*(D[1-8])\s*\|", body[start:end])
            self.assertEqual(ids, [f"D{2 * i + 1}", f"D{2 * i + 2}"], d)

    def test_headers_fit_twelve_chars(self):
        for qid, header, _ in question_rows():
            self.assertLessEqual(len(header), 12, header)
            self.assertTrue(header.startswith(qid + " "), header)

    def test_one_question_per_call_and_other_option(self):
        t = text()
        self.assertRegex(t, r"(?i)exactly 8 questions")
        self.assertRegex(t, r"(?i)one question per `?AskUserQuestion`? call")
        self.assertRegex(t, r"(?i)questions array of length 1")
        self.assertRegex(t, r"(?i)never show the list")
        self.assertRegex(t, r"(?i)never ask the next")
        self.assertIn("(Recommended)", t)
        self.assertRegex(t, r"(?i)\"Other\".*(voice|free text)|(voice|free text).*\"Other\"")
        for label in ("A)", "B)", "C)", "D)"):
            self.assertIn(label, t)

    def test_d5_points_to_verification_planning(self):
        t = text()
        row = next(r for r in question_rows() if r[0] == "D5")
        self.assertIn("verification-planning", row[2])
        self.assertTrue((ROOT / "skills/verification-planning/SKILL.md").is_file())
        self.assertIn("`verification-planning`", t)

    def test_fallback_without_ask_user_question(self):
        self.assertRegex(text(), r"(?is)`?AskUserQuestion`? is not available.*plain\s+text")

    def test_card_and_training_line_and_no_file(self):
        t = text()
        self.assertIn("4D card", t)
        self.assertRegex(t, r"(?i)training line")
        self.assertRegex(t, r"(?i)weakest D")
        self.assertRegex(t, r"(?i)do not write any file")
        card = re.search(r"(?s)```\n(4D card.*?)```", t)
        self.assertIsNotNone(card, "card template missing")
        self.assertEqual(len(re.findall(r"(?m)^D[1-8] ", card.group(1))), 8)

    def test_weak_answer_rule_is_one_line(self):
        self.assertRegex(text(), r"(?i)weak or vague.*ONE line")

    def test_source_credit_no_copied_url(self):
        t = text()
        self.assertIn("Anthropic", t)
        self.assertRegex(t, r"(?i)AI Fluency")
        self.assertNotIn("ai-fluency-check", t.replace("not copied from", ""))

    def test_emode_brief_line_names_role_and_does_not_wire_4d(self):
        emode = (ROOT / "skills/emode/SKILL.md").read_text()
        lines = [l for l in emode.splitlines() if l.startswith("- Brief stands alone:")]
        self.assertEqual(len(lines), 1, lines)
        self.assertRegex(lines[0], r"(?i)\brole\b")
        self.assertRegex(lines[0], r"critical reviewer")
        self.assertRegex(lines[0], r"supportive helper")
        self.assertNotRegex(emode, r"\b4d\b|4D")

    def test_grilling_untouched_by_4d(self):
        self.assertNotRegex((ROOT / "skills/grilling/SKILL.md").read_text(), r"\b4d\b|4D")

    def test_listed_in_readme_and_curated(self):
        for doc in ("README.md", "SKILLS-CURATED.md"):
            self.assertRegex((ROOT / doc).read_text(), r"`/?4d`", doc)

    def test_no_personal_data(self):
        self.assertNotRegex(text(), r"(?i)bossmann|enzo|@[a-z0-9-]+\.(com|br)|/Users/")


if __name__ == "__main__":
    unittest.main()
