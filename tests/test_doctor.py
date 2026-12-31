"""Environment diagnostics must work even before installing requirements."""

import json
import subprocess
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from engine.preflight import environment, ffmpeg_tools, inspect_film

ROOT = Path(__file__).resolve().parents[1]


class EnvironmentTests(unittest.TestCase):
    def test_cli_runs_without_site_packages(self):
        result = subprocess.run(
            [sys.executable, "-S", "tools/doctor.py"], cwd=ROOT, capture_output=True
        )
        self.assertEqual(result.returncode, 1)
        self.assertIn(b"pip install -r requirements.txt", result.stdout)
        self.assertIn(b"ffprobe", result.stdout)
        self.assertNotIn(b"Traceback", result.stderr)

    @patch("engine.preflight.subprocess.check_output")
    def test_libx264rgb_does_not_count(self, run):
        run.side_effect = [b" V....D libx264rgb  H.264", FileNotFoundError()]
        self.assertEqual([row.level for row in ffmpeg_tools()], ["error", "error"])
        run.side_effect = [b" V....D libx264   H.264", b"ffprobe version"]
        self.assertEqual([row.level for row in ffmpeg_tools()], ["ok", "ok"])

    @patch("engine.preflight.ffmpeg_tools", return_value=[])
    def test_gl_is_optional_and_missing_libraries_are_collected(self, _tools):
        with patch("engine.preflight.importlib.import_module", side_effect=ImportError()):
            errors = [row.field for row in environment() if row.level == "error"]
            self.assertEqual(errors, ["Pillow", "numpy"])
            self.assertIn("moderngl", [row.field for row in environment(silk=True)])


class StoryboardTests(unittest.TestCase):
    def setUp(self):
        self.temp = TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.path = Path(self.temp.name) / "film.json"

    def inspect(self, data):
        self.path.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8-sig")
        return [(row.shot, row.field) for row in inspect_film(self.path) if row.level == "error"]

    def test_collects_independent_errors_with_one_based_shots(self):
        problems = self.inspect({
            "bpm": 500,
            "style": "silkk",
            "shots": [
                {"text": "字幕\n换行", "key": "重点", "fx": "pop", "key_at": -1},
                {"text": "第二镜", "scene": "drive", "insert": "x.jpg", "offset": "nan"},
                None,
            ],
        })
        for issue in [
            (0, "bpm"), (0, "style"), (1, "text"), (1, "key"), (1, "fx"), (1, "key_at"),
            (2, "scene"), (2, "insert"), (2, "offset"), (3, "shots"),
        ]:
            self.assertIn(issue, problems)

    def test_custom_scene_never_imports_project_script(self):
        self.path.with_name("art.py").write_text("raise AssertionError()", encoding="utf-8")
        self.assertEqual(self.inspect({"shots": [{"text": "自定义", "scene": "sun"}]}), [])

    def test_file_and_shape_errors(self):
        self.assertEqual(next(inspect_film(self.path)).field, "film")
        self.path.write_text("{", encoding="utf-8")
        self.assertIn("line 1", next(inspect_film(self.path)).message)
        self.assertEqual(self.inspect([]), [(0, "film")])
        self.assertEqual(self.inspect({"shots": []}), [(0, "shots")])

    def test_bundled_storyboards(self):
        for path in (ROOT / "examples").glob("*/film.json"):
            with self.subTest(example=path.parent.name):
                self.assertEqual([i for i in inspect_film(path) if i.level == "error"], [])
