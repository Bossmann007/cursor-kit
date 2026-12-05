from __future__ import annotations

import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
HEADING = re.compile(r"^## \[(\d+\.\d+\.\d+(?:[-+][0-9A-Za-z.-]+)?)\]", re.MULTILINE)


def changelog_versions(text: str) -> set[str]:
    return set(HEADING.findall(text))


def missing_entry(version: str, text: str) -> bool:
    return version not in changelog_versions(text)


class ChangelogGateTests(unittest.TestCase):
    def test_plugin_version_has_changelog_entry(self) -> None:
        version = json.loads((ROOT / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8"))["version"]
        text = (ROOT / "CHANGELOG.md").read_text(encoding="utf-8")
        self.assertFalse(
            missing_entry(version, text),
            f"plugin.json version {version} has no '## [{version}]' heading in CHANGELOG.md",
        )

    def test_changelog_has_unreleased_section(self) -> None:
        text = (ROOT / "CHANGELOG.md").read_text(encoding="utf-8")
        self.assertRegex(text, r"(?m)^## \[Unreleased\]$")

    def test_mismatched_version_is_detected(self) -> None:
        text = "## [Unreleased]\n\n## [0.3.1] - 2026-12-05\n"
        self.assertTrue(missing_entry("0.3.2", text))
        self.assertTrue(missing_entry("1.3.1", text))

    def test_heading_must_be_exact(self) -> None:
        for text in ("## [10.3.1] - x\n", "### [0.3.1]\n", "  ## [0.3.1]\n", "## 0.3.1\n", "- ## [0.3.1]\n"):
            with self.subTest(text=text):
                self.assertTrue(missing_entry("0.3.1", text))
        self.assertFalse(missing_entry("0.3.1", "## [0.3.1]\n"))

    def test_prerelease_version_is_matched(self) -> None:
        self.assertFalse(missing_entry("0.4.0-rc.1", "## [0.4.0-rc.1] - 2026-12-05\n"))
        self.assertTrue(missing_entry("0.4.0", "## [0.4.0-rc.1] - 2026-12-05\n"))


if __name__ == "__main__":
    unittest.main()
