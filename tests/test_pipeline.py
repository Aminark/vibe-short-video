"""Local pipeline checks with generated audio and pictures. Requires FFmpeg."""

import itertools
import math
import unittest
import wave
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from unittest.mock import patch

import numpy as np
from PIL import Image

from engine.scroll import resolve_worlds
from engine.timeline import FPS, RATE, SAMPLES, soundtrack, subtitles, timeline
from snapcut import load_art, pictures
from tools.align import keyword_time
from tools.new import scaffold


class Pipeline(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        (self.root / "voice").mkdir()
        self.samples = round(0.58 * RATE)
        tone = 8000 * np.cos(2 * np.pi * 300 * np.arange(self.samples) / RATE)
        for name in ("01.wav", "02.wav"):
            with wave.open(str(self.root / "voice" / name), "wb") as audio:
                audio.setparams((1, 2, RATE, 0, "NONE", ""))
                audio.writeframes(tone.astype("<i2").tobytes())
        self.shots = [{"text": "看月亮", "key": "月亮"}, {"text": "它升起"}]

    def test_absolute_half_beat_grid(self):
        shots = [dict(self.shots[0], audio="voice/01.wav") for _ in range(6)]
        cuts = timeline({"bpm": 137, "shots": shots}, self.root)
        self.assertEqual(len(cuts), len(shots))
        self.assertEqual(cuts[0].start, 0)
        for cut, following in itertools.pairwise(cuts):
            self.assertEqual(cut.stop, following.start)
            self.assertGreaterEqual(cut.length * SAMPLES, len(cut.voice))
            self.assertLessEqual(abs(math.remainder(cut.stop, FPS * 30 / 137)), 0.500001)

    def test_pilot_keeps_whole_line_and_skips_unneeded_audio(self):
        self.shots.append({"text": "没录第三句"})
        cuts = timeline({"shots": self.shots}, self.root, pilot=1)
        self.assertEqual(len(cuts), 2)
        self.assertLess(cuts[1].start, FPS)
        self.assertEqual(len(cuts[1].voice), self.samples)
        self.assertGreaterEqual(cuts[1].length * SAMPLES, self.samples)

    def test_missing_audio_and_invalid_keyword_time(self):
        with self.assertRaisesRegex(ValueError, "missing.wav"):
            timeline({"shots": [dict(self.shots[0], audio="missing.wav")]}, self.root)
        for at in (-0.01, 0.58):
            with self.subTest(at=at), self.assertRaisesRegex(ValueError, "key_at"):
                timeline({"shots": [dict(self.shots[0], key_at=at)]}, self.root)

    def test_srt_uses_shared_boundary_and_includes_tail(self):
        cuts = timeline({"shots": self.shots}, self.root)
        self.assertEqual(
            subtitles(cuts),
            "1\n00:00:00,000 --> 00:00:00,733\n看月亮\n\n"
            "2\n00:00:00,733 --> 00:00:01,967\n它升起\n\n",
        )

    @patch("snapcut.design.SIZE", (36, 64))
    def test_insert_replaces_picture_on_keyword_frame(self):
        red, blue = (255, 0, 0), (0, 0, 255)
        Image.new("RGB", (64, 36), red).save(self.root / "a.png")
        Image.new("RGB", (36, 64), blue).save(self.root / "b.png")
        shot = dict(self.shots[0], media="a.png", insert="b.png", key_at=0.3)
        (cut,) = timeline({"shots": [shot]}, self.root)
        pixels = [img.getpixel((18, 32)) for img in pictures(cut, self.root, clean=True)]
        self.assertEqual(pixels, [red] * 9 + [blue] * (cut.length - 9))
        preview = next(pictures(cut, self.root, sample=True, clean=True))
        self.assertEqual(preview.getpixel((18, 32)), blue)

    def test_mix_duration_with_and_without_music(self):
        cuts = timeline({"shots": self.shots}, self.root)
        target = self.root / "mix.wav"
        for music in (True, False):
            soundtrack(cuts, 120, target, music=music)
            with wave.open(str(target), "rb") as audio:
                self.assertEqual(audio.getnframes(), cuts[-1].stop * SAMPLES)
                pcm = np.frombuffer(audio.readframes(audio.getnframes()), dtype="<i2")
                self.assertTrue(pcm[: self.samples].any())
                tail = pcm[cuts[-1].start * SAMPLES + self.samples :]
                self.assertEqual(bool(tail.any()), music)

    def test_alignment_uses_first_match_across_tokens(self):
        result = SimpleNamespace(
            tokens=["看", "这月", "亮", "月亮"], timestamps=[0, 0.1342, 0.24, 0.46]
        )
        self.assertEqual(keyword_time(result, "月亮", 0.58), 0.134)
        self.assertIsNone(keyword_time(result, "月亮", 0.1))
        self.assertIsNone(keyword_time(result, "速度", 0.58))
        result.timestamps.pop()
        self.assertIsNone(keyword_time(result, "月亮", 0.58))

    def test_custom_worlds_resolve_and_validate(self):
        worlds = resolve_worlds(
            {
                "worlds": {
                    "core": {"art": "art/core.jpg", "track": "tree", "relief": "canopy"},
                    "space": {
                        "art": "art/space.jpg",
                        "track": "city",
                        "relief": "panorama",
                        "label": "深空",
                        "label_side": "right",
                        "weather": "rain",
                    },
                }
            }
        )
        self.assertEqual(worlds["core"]["relief"], 0)
        self.assertEqual(worlds["space"]["relief"], 3)
        self.assertEqual(worlds["space"]["label_side"], "right")
        self.assertEqual(worlds["space"]["weather"], "rain")
        with self.assertRaisesRegex(ValueError, "未知运镜预设"):
            resolve_worlds({"worlds": {"bad": {"track": "missing"}}})
        with self.assertRaisesRegex(ValueError, "weather"):
            resolve_worlds({"worlds": {"bad": {"weather": "snow"}}})

    def test_missing_custom_art_names_the_required_script(self):
        with self.assertRaisesRegex(ValueError, r"art\.py"):
            load_art(self.root)

    def test_scaffold_and_dynamic_art_loader(self):
        dest = self.root / "new_silk"
        film = scaffold(dest, "测试选题", "silk", force=False)
        self.assertTrue(film.is_file())
        self.assertTrue((dest / "art").is_dir())
        self.assertTrue((dest / "voice").is_dir())
        with self.assertRaises(FileExistsError):
            scaffold(dest, "重复", "silk", force=False)

        custom = self.root / "custom_drive"
        custom.mkdir()
        (custom / "art.py").write_text(
            "def frame(cut, k):\n    return (cut, k)\n", encoding="utf-8"
        )
        fn = load_art(custom)
        self.assertEqual(fn("ok", 3), ("ok", 3))
