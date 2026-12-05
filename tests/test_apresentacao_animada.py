import os, re, shutil, subprocess, tempfile, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills" / "apresentacao-animada"
DIRECAO = ROOT / "docs" / "video" / "direcao-animacao.md"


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
        self.assertRegex(text, r"`docs/video/direcao-animacao\.md` do repo estack \(leia quando")
        self.assertFalse((SKILL / "direcao.md").exists())
        self.assertTrue(DIRECAO.is_file())
        direcao = DIRECAO.read_text()
        for item in ("objeto atravessando outro", "texto cortado", "letras encostando", "quadro vazio",
                     "tremor", "branco estourado", "cor diferente da marca"):
            self.assertIn(item, direcao)
        for source in ("en.wikipedia.org/wiki/Twelve_basic_principles_of_animation", "modal.com/docs/examples/blender_video",
                       "elevenlabs.io/docs/api-reference/text-to-sound-effects/convert",
                       "docs.blender.org/manual/en/latest/render/cycles/render_settings/motion_blur.html"):
            self.assertIn(source, direcao)

    def test_direcao_lists_every_link_of_the_source_guide_and_marks_unread_ones(self):
        direcao = DIRECAO.read_text()
        links = (
            "github.com/pingdotgg/t3code", "modal.com/docs/examples/blender_video", "elevenlabs.io/sound-effects",
            "epidemicsound.com", "playwright.dev/python", "ffmpeg.org", "github.com/awesomeguy2323/keep-warm",
            "x.com/ChatGPT/status/2128207254822519192", "code.claude.com/docs", "blender.org/download",
            "docs.blender.org/manual/en/latest/render/cycles/index.html", "docs.blender.org/api/current/bpy.types.Curves.html",
            "docs.blender.org/manual/en/latest/modeling/geometry_nodes/index.html", "modal.com/pricing",
            "elevenlabs.io/docs/api-reference/text-to-sound-effects/convert", "pixar.com/pixar-in-a-box",
            "history.siggraph.org/learning/principles-of-traditional-animation-applied-to-3d-computer-animation-by-lasseter/",
            "en.wikipedia.org/wiki/Twelve_basic_principles_of_animation",
            "docs.blender.org/manual/en/latest/render/cycles/render_settings/motion_blur.html",
            "docs.blender.org/manual/en/latest/render/cameras.html", "fonts.google.com/specimen/Funnel+Display", "dougbot.app",
        )
        for link in links:
            self.assertIn(link, direcao, link)
        self.assertGreaterEqual(direcao.count("(não lido)"), 3)
        for number in ("0,55", "50 mm", "2,17 milhões", "750 quadros", "128 a 256", "-14 LUFS", "4 quadros"):
            self.assertIn(number, direcao)

    def test_pointer_reaches_the_doc_through_a_symlinked_skill_install(self):
        tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, tmp, ignore_errors=True)
        (tmp / "repo/skills/apresentacao-animada").mkdir(parents=True)
        (tmp / "repo/docs/video").mkdir(parents=True)
        (tmp / "repo/docs/video/direcao-animacao.md").write_text("marker-ok\n")
        (tmp / "home/.claude/skills").mkdir(parents=True)
        link = tmp / "home/.claude/skills/apresentacao-animada"
        link.symlink_to(tmp / "repo/skills/apresentacao-animada")
        textual = os.path.normpath(f"{link}/../../docs/video/direcao-animacao.md")
        self.assertFalse(os.path.exists(textual), "a textual .. from the link must miss the doc (the case being guarded)")
        line = next(l for l in (SKILL / "SKILL.md").read_text().splitlines() if "docs/video/direcao-animacao.md" in l)
        command = re.search(r'`(cat [^`]*)`', line).group(1)
        self.assertNotIn("..", command)
        out = subprocess.run(["bash", "-c", command.replace("<pasta desta skill>", str(link))], capture_output=True, text=True)
        self.assertEqual(out.stdout.strip(), "marker-ok", out.stderr)

    def test_pedido_has_the_correction_template_once(self):
        pedido = (SKILL / "pedido.md").read_text()
        self.assertEqual(pedido.count("Em [segundo]"), 1)
        self.assertIn("Não mude o resto", pedido)


if __name__ == "__main__":
    unittest.main()
