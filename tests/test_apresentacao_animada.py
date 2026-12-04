import re, unittest
from pathlib import Path

SKILL = Path(__file__).resolve().parents[1] / "skills" / "apresentacao-animada"


class T(unittest.TestCase):
    def test_skill_stays_short_and_files_it_names_exist(self):
        text = (SKILL / "SKILL.md").read_text()
        self.assertLess(len(text.splitlines()), 150)
        for name in ("estilos.md", "pedido.md", "exemplo.html", "terminal.md", "scripts/render.mjs", "scripts/ncs.py"):
            self.assertTrue((SKILL / name).exists(), name)
        desc = re.search(r"^description: (.*)$", text, re.M).group(1)
        for trigger in ("motion graphics", "vídeo para as redes", "prompt de vídeo", "storyboard", "vídeo de terminal"):
            self.assertIn(trigger, desc)
        self.assertLessEqual(len(desc), 600)  # scripts/skill-lint.py warns above this
        for name in ("terminal.md",):  # read only when SKILL.md points to it
            self.assertIn(f"`{name}`", text)


if __name__ == "__main__":
    unittest.main()
