"""Authoring commands must work before the user has recorded any narration."""

import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from tools.new import scaffold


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
