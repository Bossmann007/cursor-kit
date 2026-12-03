"""skills/estilo-apps: contrast checker, tokens, fonts, example page and kit docs. Stdlib only."""

from __future__ import annotations

import hashlib
import importlib.util
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills/estilo-apps"
SCRIPT = SKILL / "scripts/contrast.py"
THEMES = ("rosa", "lavanda", "escuro")

TOKENS_OK = """
:root, [data-theme="rosa"] {
  --bg: #F2B5D4; --ink: #4A2440; --soft: #FCE4F0; --surface: #FFFDF8;
  --accent-fill: #B84D86; --on-accent: #FFFFFF; --accent-deco: #D9649F;
  --positive: #276A4C; --negative: #A8344B;
  --radius-card: 24px;
}
"""

# A complete second theme: all 9 roles, so the only thing it can fail on is having no declared pair.
ESCURO_FULL = (
    '[data-theme="escuro"] { --bg: #2A1424; --ink: #FCE4F0; --soft: #3A1E33; --surface: #47263E; '
    "--accent-fill: #F08CC0; --on-accent: #2A1424; --accent-deco: #D9649F; "
    "--positive: #7DD3A8; --negative: #FF8FA3; }\n"
)


def run(tokens: str, skill_md: str) -> subprocess.CompletedProcess:
    with tempfile.TemporaryDirectory() as d:
        t, s = Path(d, "tokens.css"), Path(d, "SKILL.md")
        t.write_text(tokens)
        s.write_text(skill_md)
        return subprocess.run(
            [sys.executable, "-I", str(SCRIPT), "--tokens", str(t), "--skill", str(s)],
            capture_output=True,
            text=True,
        )


def pairs(*rows: str) -> str:
    return "# Pairs\n\n```contrast\n" + "\n".join(rows) + "\n```\n"


def load():
    spec = importlib.util.spec_from_file_location("contrast", SCRIPT)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _split_top_level(cell: str) -> list[str]:
    """Split a table cell on commas that are not inside parentheses."""
    items, depth, cur = [], 0, ""
    for ch in cell:
        depth += ch == "("
        depth -= ch == ")"
        if ch == "," and depth == 0:
            items.append(cur)
            cur = ""
        else:
            cur += ch
    return [i.strip() for i in items + [cur] if i.strip()]


# Words of a proprietary font name that are ordinary typography, CSS or English words (or a free font's own brand,
# like "Google Fonts"), so they are not brand evidence on their own. The full font name is still banned.
GENERIC = {"sans", "serif", "gothic", "mono", "flex", "custom", "universal", "google", "cursor", "alt"}


def reference_names() -> set[str]:
    """Lower-case brand and proprietary-font names from column 2 of the font table in SKILL.md.

    Each item reads `Font name (Brand)`. An item marked "the real font, open" is a free font: only its brand counts.
    """
    names: set[str] = set()
    lines = (SKILL / "SKILL.md").read_text().splitlines()
    start = next(i for i, line in enumerate(lines) if line.startswith("| Vibe |"))
    table = []
    for line in lines[start + 2 :]:  # skip the header and its separator
        if not line.startswith("|"):
            break
        table.append(line)
    skipped = [row for row in table if "`ofl/" not in row or row.count("|") != 5]
    if skipped:
        raise AssertionError(f"SKILL.md font table rows that reference_names() cannot read: {skipped}")
    for row in table:
        for item in _split_top_level(row.strip().strip("|").split("|")[1]):
            m = re.fullmatch(r"([^()]+?)\s*(?:\((.*)\))?", item)
            if m is None:
                raise AssertionError(f"SKILL.md font table: cannot read reference item {item!r}")
            font, paren = m.group(1).strip(), (m.group(2) or "")
            if paren:
                names.add(paren.split(";")[0].strip().lower())
            if "the real font" in paren:
                continue
            font = re.sub(r"^custom\s+", "", font.lower())
            names.add(font)
            names.update(w for w in re.findall(r"[a-z0-9]+", font) if (len(w) >= 4 or w == "pplx") and w not in GENERIC)
    return names


class ContrastCli(unittest.TestCase):
    def test_script_exists(self) -> None:
        self.assertTrue(SCRIPT.is_file(), SCRIPT)

    def test_white_on_accent_deco_as_text_fails(self) -> None:
        r = run(TOKENS_OK, pairs("rosa | on-accent | accent-deco | text"))
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("FAIL", r.stdout)
        self.assertIn("on-accent", r.stdout)
        self.assertIn("accent-deco", r.stdout)
        self.assertIn("3.35", r.stdout)

    def test_same_pair_passes_as_large_or_ui(self) -> None:
        for kind in ("large", "ui"):
            with self.subTest(kind=kind):
                r = run(TOKENS_OK, pairs(f"rosa | on-accent | accent-deco | {kind}"))
                self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def test_passing_pairs_exit_0(self) -> None:
        r = run(
            TOKENS_OK,
            pairs(
                "rosa | ink | bg | text",
                "rosa | on-accent | accent-fill | text",
                "rosa | positive | soft | text",
                "rosa | negative | surface | text",
            ),
        )
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("4.73", r.stdout)

    def test_one_failure_among_passes_still_exits_1(self) -> None:
        r = run(TOKENS_OK, pairs("rosa | ink | bg | text", "rosa | accent-fill | bg | text"))
        self.assertEqual(r.returncode, 1, r.stdout)
        self.assertIn("PASS", r.stdout)
        self.assertIn("FAIL", r.stdout)

    def test_just_under_threshold_fails(self) -> None:
        # positive #2E7A58 on soft is 4.33 (< 4.5): the brief's reason to use #276A4C.
        tokens = TOKENS_OK.replace("--positive: #276A4C", "--positive: #2E7A58")
        r = run(tokens, pairs("rosa | positive | soft | text"))
        self.assertEqual(r.returncode, 1, r.stdout)
        self.assertIn("4.33", r.stdout)

    def test_fails_closed(self) -> None:
        # (SKILL.md, tokens.css, the error that case must produce): a case that exits 1 for another reason does not count.
        cases = {
            "no pairs block": ("# nothing declared\n", TOKENS_OK, "no ```contrast block"),
            "empty block": (pairs(), TOKENS_OK, "no ```contrast block"),
            "unknown token": (pairs("rosa | ink | nope | text"), TOKENS_OK, "has no token --nope"),
            "unknown theme": (pairs("verde | ink | bg | text"), TOKENS_OK, "unknown theme 'verde'"),
            "unknown kind": (pairs("rosa | ink | bg | huge"), TOKENS_OK, "unknown kind 'huge'"),
            "malformed row": (pairs("rosa | ink | bg"), TOKENS_OK, "expected 'theme | fg | bg | kind'"),
            "non-hex colour": (
                pairs("rosa | ink | bg | text"),
                TOKENS_OK.replace("#4A2440", "rebeccapurple"),
                "not a hex colour",
            ),
            "theme without pairs": (pairs("rosa | ink | bg | text"), TOKENS_OK + ESCURO_FULL, "has no declared pair"),
            "no themes in tokens": (pairs("rosa | ink | bg | text"), "/* empty */", "no [data-theme"),
        }
        for name, (skill_md, tokens, expected) in cases.items():
            with self.subTest(case=name):
                r = run(tokens, skill_md)
                self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
                self.assertIn(expected, r.stdout)

    def test_token_defined_twice_fails(self) -> None:
        later = '[data-theme="rosa"] { --accent-fill: #FF0000; }\n'
        r = run(TOKENS_OK + later, pairs("rosa | ink | bg | text"))
        self.assertEqual(r.returncode, 1, r.stdout)
        self.assertIn("--accent-fill is defined twice", r.stdout)

    def test_redefinition_inside_media_query_fails(self) -> None:
        later = '@media (prefers-color-scheme: dark) { [data-theme="rosa"] { --bg: #000000; } }\n'
        r = run(TOKENS_OK + later, pairs("rosa | ink | bg | text"))
        self.assertEqual(r.returncode, 1, r.stdout)

    def test_descendant_selector_does_not_change_theme_colours(self) -> None:
        later = '[data-theme="rosa"] .card { --bg: #000000; }\n'
        r = run(TOKENS_OK + later, pairs("rosa | ink | bg | text"))
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertIn("7.63", r.stdout)

    def test_theme_without_pairs_fails_for_that_reason_only(self) -> None:
        # The fixture is a complete theme: with a pair declared it passes, without one only the no-pairs error fires.
        tokens = TOKENS_OK + ESCURO_FULL
        ok = run(tokens, pairs("rosa | ink | bg | text", "escuro | ink | bg | text"))
        self.assertEqual(ok.returncode, 0, ok.stdout)
        r = run(tokens, pairs("rosa | ink | bg | text"))
        self.assertEqual(r.returncode, 1, r.stdout)
        errors = [line for line in r.stdout.splitlines() if line.startswith("ERROR")]
        self.assertEqual(len(errors), 1, errors)  # no missing-role error, nothing else
        self.assertIn("'escuro' has no declared pair", errors[0])

    def test_missing_role_fails_even_when_no_pair_uses_it(self) -> None:
        tokens = TOKENS_OK.replace("--negative: #A8344B;", "")
        r = run(tokens, pairs("rosa | ink | bg | text"))
        self.assertEqual(r.returncode, 1, r.stdout)
        self.assertIn("has no --negative", r.stdout)

    def test_non_colour_tokens_are_ignored(self) -> None:
        r = run(TOKENS_OK, pairs("rosa | ink | bg | text"))
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)


class ContrastMath(unittest.TestCase):
    def test_measured_ratios_from_the_brief(self) -> None:
        c = load()
        cases = [
            ("#4A2440", "#F2B5D4", 7.63),  # ink on rosa
            ("#FFFFFF", "#B84D86", 4.73),  # white on accent-fill
            ("#FFFFFF", "#D9649F", 3.35),  # white on accent-deco: fails as text
            ("#2E7A58", "#FCE4F0", 4.33),  # old positive on soft: fails
            ("#276A4C", "#FCE4F0", 5.38),  # positive on soft
        ]
        for fg, bg, want in cases:
            with self.subTest(fg=fg, bg=bg):
                self.assertAlmostEqual(c.ratio(fg, bg), want, delta=0.005)
                self.assertAlmostEqual(c.ratio(bg, fg), want, delta=0.005)

    def test_black_on_white_is_21(self) -> None:
        self.assertAlmostEqual(load().ratio("#000", "#FFF"), 21.0, places=6)


class RealFiles(unittest.TestCase):
    def test_real_tokens_and_skill_pass(self) -> None:
        r = subprocess.run([sys.executable, "-I", str(SCRIPT)], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        for theme in THEMES:
            self.assertIn(theme, r.stdout)

    def test_token_values_from_the_brief(self) -> None:
        css = (SKILL / "tokens.css").read_text().upper()
        for value in (
            "#F2B5D4", "#4A2440", "#FCE4F0", "#FFFDF8", "#B84D86", "#D9649F", "#276A4C", "#A8344B",  # rosa
            "#AB9FF2", "#3C315B", "#E2DFFE",  # lavanda
            "#2A1424",  # escuro bg (text is #FCE4F0, shared with rosa soft)
        ):
            self.assertIn(value, css)
        for theme in THEMES:
            self.assertRegex(css, rf'DATA-THEME="{theme.upper()}"')

    def test_decoration_colour_is_never_declared_behind_text(self) -> None:
        text = (SKILL / "SKILL.md").read_text()
        block = re.search(r"```contrast\n(.*?)```", text, re.S).group(1)
        for row in block.splitlines():
            cells = [x.strip() for x in row.split("|")]
            if len(cells) == 4 and cells[2] == "accent-deco":
                self.assertNotIn(cells[3], ("text", "large"), row)

    def test_every_theme_declares_pairs_for_its_money_colours(self) -> None:
        text = (SKILL / "SKILL.md").read_text()
        block = re.search(r"```contrast\n(.*?)```", text, re.S).group(1)
        for theme in THEMES:
            for token in ("positive", "negative"):
                self.assertRegex(block, rf"(?m)^{theme}\s*\|\s*{token}\s*\|", (theme, token))


class SkillFiles(unittest.TestCase):
    def test_frontmatter(self) -> None:
        text = (SKILL / "SKILL.md").read_text()
        m = re.match(r"---\n(.*?)\n---\n", text, re.S)
        self.assertIsNotNone(m)
        self.assertRegex(m.group(1), r"(?m)^name: estilo-apps$")
        self.assertIn("frontend-design", text)
        self.assertIn("SwiftUI", text)

    def test_fonts_are_woff2_and_credited(self) -> None:
        credits = (SKILL / "CREDITS.md").read_text()
        self.assertIn("github.com/google/fonts", credits)
        self.assertRegex(credits, r"\b[0-9a-f]{40}\b")  # pinned commit
        self.assertTrue((SKILL / "OFL.txt").is_file())
        self.assertIn("SIL OPEN FONT LICENSE Version 1.1", (SKILL / "OFL.txt").read_text())
        files = sorted((SKILL / "fonts").glob("*.woff2"))
        self.assertEqual(len(files), 3, files)
        for f in files:
            with self.subTest(font=f.name):
                data = f.read_bytes()
                self.assertEqual(data[:4], b"wOF2")
                self.assertIn(hashlib.sha256(data).hexdigest(), credits)
                self.assertIn(f.name, credits)

    def test_tokens_declare_font_faces_for_the_bundled_files(self) -> None:
        css = (SKILL / "tokens.css").read_text()
        for f in (SKILL / "fonts").glob("*.woff2"):
            self.assertIn(f"fonts/{f.name}", css)
        self.assertEqual(css.count("@font-face"), 3)

    def test_reference_names_come_from_the_table_and_cover_the_known_brands(self) -> None:
        names = reference_names()
        for must in (
            "zagma", "gemini", "grok", "perplexity", "solana", "hyperliquid", "elevenlabs", "polymarket",
            "fomo", "pump.fun", "hugging face", "midjourney", "openai", "anthropic", "pplx", "mistral",
            "waldenburg", "aeonik", "diatype", "teodor", "phan" + "tom",
        ):
            self.assertIn(must, names)
        # Open fonts that the table also lists as "the real font" may be used freely; only their brands are banned.
        for free in ("big shoulders", "inter", "source sans pro", "jetbrains mono", "google", "cursor"):
            self.assertNotIn(free, names)

    def test_reference_brands_are_labels_only_never_in_shipped_ui_files(self) -> None:
        # Names may appear in SKILL.md's reference table (and CREDITS.md); no other file an app copies may use them.
        shipped = [
            f
            for f in sorted(SKILL.rglob("*"))
            if f.is_file() and f.suffix in {".css", ".html", ".js", ".py", ".txt", ".md"} and f.name not in {"SKILL.md", "CREDITS.md"}
        ]
        self.assertIn(SKILL / "tokens.css", shipped)
        self.assertIn(SKILL / "exemplo.html", shipped)
        for f in shipped:
            text = f.read_text().lower()
            for name in reference_names():
                with self.subTest(file=f.name, name=name):
                    self.assertIsNone(re.search(rf"(?<![a-z0-9]){re.escape(name)}(?![a-z0-9])", text), name)


class FontChoice(unittest.TestCase):
    # (reference label, free font) pairs asked for; each must share one row of the table.
    PAIRS = [
        ("Zagma", "Figtree"),
        ("Anthropic Serif", "Source Serif 4"),
        ("Cursor Gothic", "Inter Tight"),
        ("Waldenburg", "Inter Tight"),
        ("PPLX Sans", "Inter"),
        ("Universal Sans", "Inter"),
        ("Google Sans Flex", "Outfit"),
        ("ALT Mistral", "Outfit"),
        ("Aeonik", "Outfit"),
        ("JetBrains Mono", "JetBrains Mono"),
        ("Source Sans Pro", "Source Sans 3"),
        ("Big Shoulders", "Big Shoulders"),
        ("Polymarket", "Inter"),
        ("OpenAI Sans", "Albert Sans"),
        ("Teodor", "Newsreader"),
        ("Diatype", "Hanken Grotesk"),
    ]

    def setUp(self) -> None:
        self.text = (SKILL / "SKILL.md").read_text()
        self.rows = [
            [c.strip() for c in r.strip().strip("|").split("|")]
            for r in self.text.splitlines()
            if r.startswith("|") and "`ofl/" in r
        ]

    def test_every_requested_pair_is_a_table_row(self) -> None:
        for ref, font in self.PAIRS:
            with self.subTest(ref=ref):
                hits = [r for r in self.rows if ref in r[1] and r[2].startswith(font)]
                self.assertTrue(hits, (ref, font))

    def test_every_listed_directory_is_verified_ofl_in_credits(self) -> None:
        credits = (SKILL / "CREDITS.md").read_text()
        dirs = {re.search(r"`(ofl/[a-z0-9]+)`", r[3]).group(1) for r in self.rows}
        self.assertGreaterEqual(len(dirs), 10)
        for d in dirs:
            with self.subTest(dir=d):
                self.assertRegex(credits, rf"\| `{re.escape(d)}` \| OFL \|")

    def test_rule_and_how_to_choose(self) -> None:
        self.assertIn("never ship a brand's proprietary font or its name in the UI", self.text)
        self.assertIn("One family per app", self.text)
        self.assertIn("the second is the mono for labels", self.text)
        for part in ("finance and personal", "docs, legal", "dev tools", "always the Rosa roles"):
            self.assertIn(part, self.text)

    def test_unverified_parts_are_marked(self) -> None:
        self.assertIn("Not checked:", self.text)

    def test_posts_credited_as_idea_only(self) -> None:
        credits = (SKILL / "CREDITS.md").read_text()
        for handle in ("@0xKaveh", "@ftosol"):
            self.assertIn(handle, credits)
        self.assertIn("Only the idea is reused", credits)


class ExamplePage(unittest.TestCase):
    def setUp(self) -> None:
        self.html = (SKILL / "exemplo.html").read_text()

    def test_no_external_requests(self) -> None:
        self.assertNotRegex(self.html, r"(?i)(https?:)?//[a-z0-9-]+\.[a-z]")
        self.assertNotRegex(self.html, r"(?i)@import|<iframe|<form[^>]+action")

    def test_uses_the_shared_tokens_and_all_themes(self) -> None:
        self.assertIn('href="tokens.css"', self.html)
        for theme in THEMES:
            self.assertIn(f'data-tema="{theme}"', self.html)
        self.assertIn("tema", self.html)  # ?tema= selects the theme

    def test_shows_every_component(self) -> None:
        for part in ("btn", "card", "label", "number", "input", "chart", "headline"):
            self.assertRegex(self.html, rf'class="[^"]*\b{part}\b', part)

    def test_specimen_sheet_has_every_part(self) -> None:
        tpl = re.search(r'<template id="sheet-tpl">(.*?)</template>', self.html, re.S)
        self.assertIsNotNone(tpl)
        body = tpl.group(1)
        for part in ("Geometric", "Aa", "Glifos", "Título", "Corpo", "Designer", "Fundição", "Estilos", "Licença", "Paleta"):
            self.assertIn(part, body)
        self.assertEqual(len(re.findall(r'data-hex="(?:bg|ink|soft|surface)"', body)), 4)
        self.assertIn('chip-w light" data-theme="rosa"', body)  # fixed light chip, whatever the card theme
        self.assertIn('chip-w reg" data-theme="escuro"', body)  # fixed dark chip
        self.assertIn("300 · Light", body)
        self.assertIn("400 · Reg", body)
        sizes = [int(s) for s in re.findall(r'<div class="size-row[^"]*" style="[^"]*--size:(\d+)px', body)]
        self.assertEqual(sizes, [12, 14, 16, 18, 20, 24, 28, 32, 36, 40])
        self.assertIn("themes.forEach", self.html)  # script builds one sheet per theme

    def test_placeholder_is_readable_in_every_theme(self) -> None:
        c = load()
        themes, _ = c.parse_tokens((SKILL / "tokens.css").read_text())
        m = re.search(r"\.input::placeholder \{ color: var\(--ink\); opacity: ([0-9.]+);", self.html)
        self.assertIsNotNone(m)
        alpha = float(m.group(1))
        for theme, tok in themes.items():
            for field in ("soft", "surface"):
                a, b = tok["ink"], tok[field]
                mixed = "#" + "".join(
                    f"{round(int(a[i:i+2], 16) * alpha + int(b[i:i+2], 16) * (1 - alpha)):02x}" for i in (1, 3, 5)
                )
                with self.subTest(theme=theme, field=field):
                    self.assertGreaterEqual(c.ratio(mixed, b), 4.5)

    def test_size_scale_text_is_readable_in_every_theme(self) -> None:
        c = load()
        themes, errors = c.parse_tokens((SKILL / "tokens.css").read_text())
        self.assertEqual(errors, [])

        def mix(a: str, b: str, p: int) -> str:
            ch = lambda h, i: int(h[i : i + 2], 16)
            return "#" + "".join(
                f"{round(ch(a, i) * (100 - p) / 100 + ch(b, i) * p / 100):02x}" for i in (1, 3, 5)
            )

        rows = re.findall(r'<div class="size-row( inv)?" style="--p:(\d+)%;--size:(\d+)px', self.html)
        self.assertEqual(len(rows), 10)
        for theme, tok in themes.items():
            for inv, p, size in rows:
                bg = mix(tok["surface"], tok["ink"], int(p))
                fg = tok["surface"] if inv else tok["ink"]
                need = 4.5  # every row also carries an 11 px size number, so no large-text allowance
                with self.subTest(theme=theme, size=size):
                    self.assertGreaterEqual(c.ratio(fg, bg), need)

    def test_chart_labels_stay_at_least_11px(self) -> None:
        font = re.search(r"\.chart text \{ font: 400 (\d+)px", self.html)
        self.assertIsNotNone(font)
        self.assertGreaterEqual(int(font.group(1)), 11)
        self.assertRegex(self.html, r"\.chart \{ width: 560px; max-width: none")  # 1:1 scale, so 11 stays 11

    def test_theme_colour_meta_follows_the_theme(self) -> None:
        self.assertIn('meta[name="theme-color"]', self.html)

    def test_does_not_redefine_tokens(self) -> None:
        for token in ("bg", "ink", "soft", "surface", "accent-fill", "accent-deco", "positive", "negative"):
            self.assertNotRegex(self.html, rf"--{token}\s*:", token)


class KitDocs(unittest.TestCase):
    def test_listed_in_readme_and_curated(self) -> None:
        for doc in ("README.md", "docs/SKILLS-CURATED.md"):
            with self.subTest(doc=doc):
                self.assertRegex((ROOT / doc).read_text(), r"`/?estilo-apps`")

    def test_font_attribution_in_curated(self) -> None:
        t = (ROOT / "docs" / "SKILLS-CURATED.md").read_text()
        self.assertIn("Figtree", t)
        self.assertIn("OFL", t)


if __name__ == "__main__":
    unittest.main()
