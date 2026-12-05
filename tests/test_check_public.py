"""scripts/check-public.sh (SPEC section 8, G5): counts personal-term lines after the O1 allowlist.
The terms and the owner handle are decoded at runtime so this file holds none of them in clear."""
import base64, re, subprocess, tempfile, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts/check-public.sh"
decode = lambda s: base64.b64decode(s).decode()
TERMS = decode("ZW56b3xib3NzbWFubnxvcGVuYm90fHB1Y3ByfGNsaW5pY3xtYXJpYQ==").split("|")
HANDLE = decode("Qm9zc21hbm4wMDc=")
URL = f"https://github.com/{HANDLE}/estack"
LICENSE_OK = f"MIT License\n\nCopyright (c) 2026 {HANDLE}\n"


def run_raw(files):
    with tempfile.TemporaryDirectory() as d:
        subprocess.run(["git", "init", "-q", d], check=True)
        for rel, text in files.items():
            (Path(d) / rel).parent.mkdir(parents=True, exist_ok=True)
            (Path(d) / rel).write_bytes(text) if isinstance(text, bytes) else (Path(d) / rel).write_text(text)
        subprocess.run(["git", "-C", d, "add", "-A"], check=True)
        return subprocess.run(["bash", str(SCRIPT)], cwd=d, capture_output=True, text=True, errors="replace")


def run(files):
    r = run_raw(files)
    m = re.search(r"^count: (\d+)$", r.stdout, re.M)
    assert m, f"no count line: rc={r.returncode} out={r.stdout!r} err={r.stderr!r}"
    return r.returncode, int(m.group(1)), r.stderr


class T(unittest.TestCase):
    def test_allowed_spans_and_exclusion_pass(self):
        ok = {
            "clean": {"README.md": "nothing personal here\n"},
            "url, license holder": {"README.md": f"See {URL} now.\n", "LICENSE": LICENSE_OK},
            "backticks": {"README.md": f"`{URL}`\n"},
            "ref pin": {"README.md": f"{URL}#v0.4.0\n"},
            ".git": {"README.md": f"{URL}.git\n"},
            "before comma": {"README.md": f"{URL}, then more\n"},
            "sentence-final dot": {"README.md": f"Clone {URL}.\n"},
            "path without a term": {"README.md": f"{URL}/blob/main/README.md\n"},
            "path holds a term, content is only the URL": {f"docs/{TERMS[3]}/README.md": f"{URL}\n"},
            "colon in the path, content only the URL": {"a:b.md": f"{URL}\n"},
            "spec dir excluded": {"docs/estack/SPEC.md": f"{TERMS[0]} {HANDLE} {TERMS[2]}\n"},
        }
        for name, files in ok.items():
            with self.subTest(name):
                code, count, err = run(files)
                self.assertEqual((code, count), (0, 0))
                self.assertIn("excluded docs/estack/", err)

    def test_other_references_fail_with_their_line_count(self):
        bad = {
            "handle outside the URL": ({"plugin.json": f'{{"author": "{HANDLE}"}}\n'}, 1),
            "second term in a docs file": ({"docs/guide.md": f"ask {TERMS[2]}\n"}, 1),
            "other repo": ({"README.md": f"{URL}-personal\n"}, 1),
            "name continues": ({"README.md": f"{URL}X\n"}, 1),
            "dot continues": ({"README.md": f"{URL}.personal\n"}, 1),
            "term in the URL path": ({"README.md": f"{URL}/tree/main/{TERMS[3]}-notes\n"}, 1),
            "uppercase": ({"README.md": f"{TERMS[4].upper()}\n"}, 1),
            "license beyond line 3": ({"LICENSE": LICENSE_OK + f"{HANDLE}\n"}, 1),
            "any term on license line 3 is skipped whole": ({"LICENSE": f"MIT\n\nby {TERMS[1]}\n"}, 0),
            "colon in the path": ({"a:b.md": f"{TERMS[0]}\n", "d:e/f g.md": f"{TERMS[1]}\n"}, 2),
            "binary file": ({"x.bin": f"\0{TERMS[0]}\0"}, 1),
            "non-utf8 bytes": ({"x.bin": b"\xff\xfe " + TERMS[0].encode() + b"\n", "a.md": f"{TERMS[1]}\n"}, 2),
            "two lines in two files": ({"a.md": f"{TERMS[0]}\n{TERMS[5]} {TERMS[1]}\n", "b.md": f"{TERMS[2]}\n"}, 3),
        }
        for name, (files, count) in bad.items():
            with self.subTest(name):
                self.assertEqual(run(files)[:2], (0 if count == 0 else 1, count))

    def test_unparsable_path_is_an_error_not_a_miss(self):
        r = run_raw({"a\nb.md": f"{TERMS[0]}\n"})
        self.assertEqual(r.returncode, 2)
        self.assertNotIn("count: 0", r.stdout)

    def test_git_failure_is_an_error_not_zero(self):
        with tempfile.TemporaryDirectory() as d:
            r = subprocess.run(["bash", str(SCRIPT)], cwd=d, capture_output=True, text=True, errors="replace")
        self.assertEqual(r.returncode, 2)
        self.assertNotIn("count: 0", r.stdout)

    def test_count_is_the_ratchet_number(self):
        base = {"a.md": f"{TERMS[0]}\n{TERMS[1]}\n"}
        self.assertEqual(run(base)[1], 2)
        self.assertEqual(run({"a.md": f"{TERMS[0]}\n"})[1], 1)
        self.assertEqual(run({**base, "b.md": f"{TERMS[2]}\n"})[1], 3)


if __name__ == "__main__":
    unittest.main()
