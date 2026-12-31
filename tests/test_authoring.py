"""Authoring commands must work before the user has recorded any narration."""

import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from tools.new import EXAMPLES, ROOT, copy_example, scaffold


class Authoring(unittest.TestCase):
    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.project = self.root / "剪辑 A"

    def test_titles_are_data_not_template_syntax(self):
        title = r'看 "A\B" 的 {finale} 与 {title}'
        for style in ("silk", "drive"):
            film = scaffold(self.root / style, title, style, force=False)
            data = json.loads(film.read_text(encoding="utf-8"))
            self.assertEqual(data["title"], title)
            if style == "silk":
                self.assertEqual(data["finale"]["source"], f"《 {title} 》")
                self.assertEqual(data["finale"]["line"], title[:6])
            else:
                self.assertEqual(data["shots"][0]["headline"], title)

    def test_force_replaces_only_film(self):
        film = scaffold(self.project, "初稿", "silk", force=False)
        notes = self.project / "sources.md"
        notes.write_text("已核对", encoding="utf-8")
        audio = self.project / "voice/01.wav"
        audio.write_bytes(b"recording")
        with self.assertRaises(FileExistsError):
            scaffold(self.project, "误操作", "drive", force=False)
        self.assertIn("初稿", film.read_text(encoding="utf-8"))
        scaffold(self.project, "改稿", "drive", force=True)
        self.assertIn("改稿", film.read_text(encoding="utf-8"))
        self.assertEqual(notes.read_text(encoding="utf-8"), "已核对")
        self.assertEqual(audio.read_bytes(), b"recording")

    def test_reject_invalid_title_before_creating_files(self):
        for title in ("  ", "跨\n行", "末尾换行\r"):
            with self.subTest(title=title), self.assertRaisesRegex(ValueError, "标题"):
                scaffold(self.project, title, "drive", force=False)
        self.assertFalse(self.project.exists())

    def test_bundled_copies_have_local_media_and_narration(self):
        self.assertTrue({"first", "spring", "photon", "abyss"} <= set(EXAMPLES))
        for name in EXAMPLES:
            with self.subTest(example=name):
                film = copy_example(self.project / name, name)
                data = json.loads(film.read_text(encoding="utf-8"))
                paths = ["sources.md", "LICENSE"]
                for i, shot in enumerate(data["shots"], 1):
                    paths.append(shot.get("audio", f"voice/{i:02}.wav"))
                    paths.extend(shot[k] for k in ("media", "insert") if k in shot)
                for key, world in data.get("worlds", {}).items():
                    paths.append(world.get("art", f"art/{key}.png"))
                if name == "spring":
                    paths.extend(f"art/{stem}.png" for stem in ("tree", "city", "fungi", "cicada"))
                if (ROOT / "examples" / name / "art.py").is_file():
                    paths.append("art.py")
                for relative in paths:
                    path = (film.parent / relative).resolve()
                    self.assertTrue(path.is_relative_to(film.parent.resolve()), path)
                    self.assertGreater(path.stat().st_size, 0)
                self.assertFalse((film.parent / "__pycache__").exists())

    def test_example_copy_refuses_to_merge_or_follow_arbitrary_paths(self):
        self.project.mkdir()
        with self.assertRaises(FileExistsError):
            copy_example(self.project, "first")
        with self.assertRaises(ValueError):
            copy_example(self.project / "invalid", "../private")
        self.assertEqual(list(self.project.iterdir()), [])

    def test_edits_to_example_copy_do_not_affect_the_original(self):
        source = ROOT / "examples/spring/voice/01.wav"
        film = copy_example(self.project, "first")
        audio = film.parent / "voice/01.wav"
        self.assertFalse(source.samefile(audio))
        self.assertEqual(source.read_bytes(), audio.read_bytes())
        self.assertEqual(len(list((film.parent / "voice").glob("*.wav"))), 2)
