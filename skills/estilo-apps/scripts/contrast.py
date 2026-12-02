#!/usr/bin/env python3
"""Check every colour pair that SKILL.md declares against tokens.css (WCAG 2.x contrast ratio).

SKILL.md declares pairs in one fenced block, one row per pair: `theme | foreground | background | kind`
(token names without the leading `--`).

  text   4.5  normal-size text
  large  3.0  large text (>= 24 px, or >= 18.66 px bold)
  ui     3.0  borders, icons, chart marks and other UI parts

Exit 0 only when every pair passes. Exit 1 on any failure and on anything it cannot check: no pairs, an unknown
theme, token or kind, a non-hex colour, a malformed row, or a theme in tokens.css with no declared pair
or with a missing role (bg, ink, soft, surface, accent-fill, on-accent, accent-deco, positive, negative).
"""
import argparse
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
MIN_RATIO = {"text": 4.5, "large": 3.0, "ui": 3.0}
ROLES = ("bg", "ink", "soft", "surface", "accent-fill", "on-accent", "accent-deco", "positive", "negative")
HEX = re.compile(r"#([0-9A-Fa-f]{3}|[0-9A-Fa-f]{6})")
THEME_ROOT = r'\[data-theme="([a-z0-9-]+)"\]'


def to_rgb(value):
    m = HEX.fullmatch(value.strip())
    if not m:
        raise ValueError(f"not a hex colour: {value!r}")
    h = m.group(1)
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    return tuple(int(h[i : i + 2], 16) / 255 for i in (0, 2, 4))


def luminance(value):
    r, g, b = (c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4 for c in to_rgb(value))
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def ratio(fg, bg):
    """WCAG 2.x contrast ratio, unrounded."""
    hi, lo = sorted((luminance(fg), luminance(bg)), reverse=True)
    return (hi + 0.05) / (lo + 0.05)


def parse_tokens(css):
    """(themes, errors): themes is {theme: {token: raw value}}.

    Only a rule whose selector list names a theme root exactly (`[data-theme="x"]`, optionally with `:root`) counts.
    Descendant selectors are ignored; a token defined twice for one theme is an error, because the browser would show
    the later value while a first-wins or last-wins parser checks only one of them.
    """
    css = re.sub(r"/\*.*?\*/", "", css, flags=re.S)
    themes, errors = {}, []
    for selector, body in re.findall(r"([^{}]+)\{([^{}]*)\}", css):
        parts = [p.strip() for p in selector.split(",")]
        roots = [m.group(1) for p in parts if (m := re.fullmatch(THEME_ROOT, p))]
        for theme in roots:
            seen = themes.setdefault(theme, {})
            for name, value in re.findall(r"--([a-z0-9-]+)\s*:\s*([^;]+);", body + ";"):
                if name in seen:
                    errors.append(f"tokens.css: --{name} is defined twice in theme {theme!r}")
                seen[name] = value.strip()
    return themes, errors


def parse_pairs(markdown):
    """([(theme, fg, bg, kind, line_no)], errors) from the ```contrast block(s)."""
    pairs, errors = [], []
    for block in re.finditer(r"^```contrast[ \t]*\n(.*?)^```", markdown, re.S | re.M):
        first = markdown.count("\n", 0, block.start()) + 2
        for i, row in enumerate(block.group(1).splitlines()):
            if not row.strip() or row.lstrip().startswith("#"):
                continue
            cells = [c.strip() for c in row.split("|")]
            if len(cells) != 4 or not all(cells):
                errors.append(f"SKILL.md:{first + i}: expected 'theme | fg | bg | kind', got {row!r}")
                continue
            pairs.append((*cells, first + i))
    return pairs, errors


def check(css, markdown):
    """Return (report lines, ok)."""
    themes, errors = parse_tokens(css)
    pairs, pair_errors = parse_pairs(markdown)
    errors += pair_errors
    lines = []
    if not themes:
        errors.append('tokens.css: no [data-theme="..."] rule found')
    if not pairs and not errors:
        errors.append("SKILL.md: no ```contrast block with pairs")
    failed = 0
    for theme, fg, bg, kind, line_no in pairs:
        where = f"SKILL.md:{line_no}"
        if kind not in MIN_RATIO:
            errors.append(f"{where}: unknown kind {kind!r} (use text, large or ui)")
            continue
        if theme not in themes:
            errors.append(f"{where}: unknown theme {theme!r}")
            continue
        try:
            values = [themes[theme][name] for name in (fg, bg)]
        except KeyError as e:
            errors.append(f"{where}: theme {theme} has no token --{e.args[0]}")
            continue
        try:
            r = ratio(*values)
        except ValueError as e:
            errors.append(f"{where}: theme {theme}: {e}")
            continue
        need = MIN_RATIO[kind]
        ok = r >= need
        failed += not ok
        # Two decimals, except a miss that would round up to the threshold: it shows four so the FAIL is not a puzzle.
        shown = f"{r:.4f}" if not ok and round(r, 2) >= need else f"{r:.2f}"
        lines.append(f"{'PASS' if ok else 'FAIL'} {theme:8} {fg} on {bg} ({kind}, need {need}) = {shown}")
    for theme in sorted(themes):
        for role in ROLES:
            if role not in themes[theme]:
                errors.append(f"tokens.css: theme {theme!r} has no --{role}")
    declared = {p[0] for p in pairs}
    for theme in sorted(set(themes) - declared):
        errors.append(f"tokens.css: theme {theme!r} has no declared pair in SKILL.md")
    lines += [f"ERROR {e}" for e in errors]
    lines.append(f"{len(pairs) - failed}/{len(pairs)} pairs pass, {len(errors)} errors")
    return lines, not failed and not errors


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--tokens", type=Path, default=HERE.parent / "tokens.css")
    ap.add_argument("--skill", type=Path, default=HERE.parent / "SKILL.md")
    args = ap.parse_args(argv)
    try:
        css, markdown = args.tokens.read_text(encoding="utf-8"), args.skill.read_text(encoding="utf-8")
    except OSError as e:
        print(f"ERROR cannot read input: {e}")
        return 1
    lines, ok = check(css, markdown)
    print("\n".join(lines))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
