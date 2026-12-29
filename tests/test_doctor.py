"""Environment diagnostics must work even before installing requirements."""

import subprocess
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

from engine.preflight import environment, ffmpeg_tools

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
