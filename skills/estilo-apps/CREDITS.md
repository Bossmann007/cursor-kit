# Credits

## Figtree (font)

- Designer: The Figtree Project Authors, <https://github.com/erikdkennedy/figtree>
- Licence: SIL Open Font License 1.1, copied unchanged in `OFL.txt` (no Reserved Font Name is declared).
- Source: <https://github.com/google/fonts/tree/38f49ace70adb7c6cfa5953562eba3fd59a01cb7/ofl/figtree>
- Pinned commit of `github.com/google/fonts`: `38f49ace70adb7c6cfa5953562eba3fd59a01cb7`

Upstream ships one variable TrueType file. `fonts/` holds three static instances of it (weights 300, 400, 600),
converted to woff2. Nothing else was changed.

| File | sha256 |
|---|---|
| `Figtree[wght].ttf` (source, not shipped) | `26ad3db9b31ff7dde67a91ff515d022d2f495cd506590699cf264f0bfe6fb714` |
| `OFL.txt` | `140d37233e7f3ce7313798befa9600893bcceaf41a55fa0fa5ad52f7f657a268` |
| `fonts/Figtree-Light.woff2` | `209cdd96b49cab6e49284cb3fc040e6ea48e1b47bfc5c11835d1d49af8f7468d` |
| `fonts/Figtree-Regular.woff2` | `e6673db55f5061e52b9973571041b0374c07137a6acdfbd7ed0f7f4cd8d539fc` |
| `fonts/Figtree-SemiBold.woff2` | `3865ab72b27c73dff39653f1e6c2dc5ef1e4b58f0b6eb5c20c9f916ba714fd48` |

### Rebuild

Download at the pinned commit (the brackets in the name are URL-encoded), check the hash, then instance:

```bash
B=38f49ace70adb7c6cfa5953562eba3fd59a01cb7
curl -fsSL "https://raw.githubusercontent.com/google/fonts/$B/ofl/figtree/Figtree%5Bwght%5D.ttf" -o "Figtree[wght].ttf"
shasum -a 256 "Figtree[wght].ttf"   # must equal the sha256 above
python3 -m venv venv && venv/bin/pip install fonttools==4.69.1 brotli==1.2.1
```

```python
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer

for weight, name in ((300, "Light"), (400, "Regular"), (600, "SemiBold")):
    font = instancer.instantiateVariableFont(TTFont("Figtree[wght].ttf"), {"wght": weight}, updateFontNames=True)
    font.flavor = "woff2"  # drop this line for the static TTFs that iOS needs
    font.save(f"Figtree-{name}.woff2")
```

The woff2 bytes can differ between fonttools versions (timestamps, table order); the sha256 values above are for the
files in this folder. Compare the glyph data, not the hash, after a rebuild.

## Open fonts verified (Figtree bundled, the rest stand-ins)

The "Choosing the font" table in `SKILL.md` points at these. Verified on 2026-12-02 at the pinned commit
`38f49ace70adb7c6cfa5953562eba3fd59a01cb7`: each directory's `METADATA.pb` says `license: "OFL"` and the directory
ships `OFL.txt`. Download the TTF from `ofl/<dir>` at that commit, convert as in "Rebuild" above (for a font with an
`opsz` axis, also pin it, for example `{"wght": 400, "opsz": 14}`), and add its `OFL.txt` and sha256 here when an app
bundles it.

| Font | Directory | `METADATA.pb` licence |
|---|---|---|
| Figtree (bundled) | `ofl/figtree` | OFL |
| Albert Sans | `ofl/albertsans` | OFL |
| Big Shoulders | `ofl/bigshoulders` | OFL |
| Hanken Grotesk | `ofl/hankengrotesk` | OFL |
| Inter | `ofl/inter` | OFL |
| Inter Tight | `ofl/intertight` | OFL |
| JetBrains Mono | `ofl/jetbrainsmono` | OFL |
| Newsreader | `ofl/newsreader` | OFL |
| Outfit | `ofl/outfit` | OFL |
| Source Sans 3 | `ofl/sourcesans3` | OFL |
| Source Serif 4 | `ofl/sourceserif4` | OFL |

Not verified: which brand uses which proprietary font, and how close each stand-in looks. Those pairings come from the
two posts below, not from the brands or their foundries.

## Specimen sheet format

The format of the per-theme sheets in `exemplo.html` (category label, big "Aa", glyphs, headline, body, designer and
licence rows, four-colour palette, weight chips and a 12-40 size scale, with a "free stand-in" note) is an idea taken
from two public posts: "AI brands' typefaces you cannot download" by @0xKaveh and "6 fonts behind the biggest crypto
brands" by @ftosol. Only the idea is reused; none of their images, text or brand marks are copied.

## Visual reference

The look is inspired by a pastel brand-guidelines sheet and moved toward pink. No logo, mascot or proprietary font
from it is used. The brand's name appears only as a reference label in the font table of `SKILL.md`, never in an app.
