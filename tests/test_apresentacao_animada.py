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
        self.assertRegex(text, r"`terminal\.md` \(leia quando")  # the pointer says when to read it

    def test_direcao_reference_is_wired_and_names_the_self_review_items(self):
        text = (SKILL / "SKILL.md").read_text()
        self.assertRegex(text, r"`direcao\.md` \(leia quando")
        direcao = (SKILL / "direcao.md").read_text()
        self.assertLessEqual(len(direcao.splitlines()), 120)
        for item in ("objeto atravessando outro", "texto cortado", "letras encostando", "quadro vazio",
                     "tremor", "branco estourado", "cor diferente da marca"):
            self.assertIn(item, direcao)
        for source in ("en.wikipedia.org/wiki/Twelve_basic_principles_of_animation", "modal.com/docs/examples/blender_video",
                       "elevenlabs.io/docs/api-reference/text-to-sound-effects/convert",
                       "docs.blender.org/manual/en/latest/render/cycles/render_settings/motion_blur.html"):
            self.assertIn(source, direcao)

    def test_pedido_has_the_correction_template_once(self):
        pedido = (SKILL / "pedido.md").read_text()
        self.assertEqual(pedido.count("Em [segundo]"), 1)
        self.assertIn("Não mude o resto", pedido)


if __name__ == "__main__":
    unittest.main()
