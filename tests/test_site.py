"""Verify public pages and project downloads without executing any example code."""

import json
import unittest
import xml.etree.ElementTree as ET
from html.parser import HTMLParser
from pathlib import Path, PurePosixPath
from tempfile import TemporaryDirectory
from unittest.mock import patch
from urllib.parse import unquote, urljoin, urlsplit
from zipfile import ZipFile

from tools import site


class Page(HTMLParser):
    def __init__(self, path):
        super().__init__()
        self.tags = []
        self.text = []
        self.graph = []
        self.feed(path.read_text(encoding="utf-8"))
        self.close()

    def handle_starttag(self, tag, attrs):
        self.tags.append((tag, dict(attrs)))

    def handle_data(self, data):
        if self.tags and self.tags[-1][1].get("type") == "application/ld+json" and data.strip():
            self.graph.append(json.loads(data))
        else:
            self.text.append(data)

    def values(self, tag, key):
        return [attrs[key] for kind, attrs in self.tags if tag == kind and key in attrs]


class FilmLibrary(unittest.TestCase):
    def test_published_previews(self):
        # The library lists only examples with playable videos.
        names = {p.stem for p in (site.ROOT / "docs").glob("*.mp4")}
        self.assertTrue({"first", "spring"} <= names)
        added = "2026-12-28T10:30:00+08:00"
        with TemporaryDirectory() as tmp, patch.object(site, "date_added", return_value=added):
            self.check_build(Path(tmp), names, added)

    def test_full_catalogue_without_repository_history(self):
        # Use lightweight fixtures to cover both built-in and custom projects.
        with TemporaryDirectory() as tmp, patch.object(site, "ROOT", Path(tmp)):
            docs = Path(tmp) / "docs"
            gallery = docs / "gallery"
            gallery.mkdir(parents=True)
            (Path(tmp) / "LICENSE").write_text("test")
            (docs / "index.html").write_text("<main></main>")
            (docs / "first.jpg").write_bytes(b"hero")
            for name in ["library.css", "library.js", "player.js"]:
                (gallery / name).touch()
            names = {"demo-0", "demo-1", "demo-2"} | set(site.ORIGINAL)
            for name in names:
                self.fixture(name)
            self.check_build(Path(tmp) / "public", names, None)

    def fixture(self, name):
        docs = site.ROOT / "docs"
        directory = site.ROOT / "examples" / name
        (directory / "voice").mkdir(parents=True)
        (directory / "voice/01.wav").write_bytes(b"one")
        (directory / "voice/02.wav").write_bytes(b"two")
        (directory / "sources.md").write_text("reference")
        (docs / f"{name}.mp4").write_bytes(name.encode())
        (docs / f"gallery/{name}.jpg").write_bytes(b"poster")
        film = {
            "title": f"试验 <{name}>", "title_en": f"Study {name}", "description": "A & B",
            "series": "实测", "preview_frames": 90,
            "shots": [{"text": "第一句"}, {"text": "第二句"}],
        }
        if name == "spring":
            (directory / "art").mkdir()
            for stem in ["tree", "fungi", "city", "cicada"]:
                (directory / f"art/{stem}.png").write_bytes(stem.encode())
        if name not in site.ORIGINAL:
            for asset in ["art.py", "lab.py", "test_lab.py"]:
                (directory / asset).write_text("raise AssertionError('do not run downloaded code')")
            (directory / "private.tmp").write_text("exclude this")
            (docs / f"gallery/{name}.en.vtt").write_text(
                "WEBVTT\n\n1\n00:00:00.000 --> 00:00:01.250\nLine one\n\n"
                "2\n00:00:01.250 --> 00:00:03.000\nLine\ntwo\n"
            )
            if name == "demo-2":
                film["chapters"] = [0, 1.25]
                (docs / f"gallery/{name}.en.vtt").unlink()
            if name != "demo-0":
                lesson = {
                    "question": "改变哪个参数？", "choices": ["甲", "乙", "丙"], "answer": 2,
                    "why": "推导过程", "try": "试一次", "command": "--amount 3",
                    "expected": "3 < 4", "remix": "换个颜色",
                }
                (directory / "lesson.json").write_text(json.dumps(lesson))
        (directory / "film.json").write_text(json.dumps(film))

    def check_build(self, output, names, added):
        site.build(output)
        urls = {site.BASE, site.BASE + "watch/"} | {site.BASE + f"watch/{n}/" for n in names}
        sitemap = ET.parse(output / "sitemap.xml")
        self.assertCountEqual([item.text for item in sitemap.findall(".//{*}loc")], urls)
        self.assertIn(site.BASE + "sitemap.xml", (output / "robots.txt").read_text())
        library = Page(output / "watch/index.html")
        self.assertCountEqual(
            [a["href"] for tag, a in library.tags if tag == "a" and "data-group" in a],
            [f"../watch/{name}/index.html" for name in names],
        )
        for path in output.rglob("*.html"):
            with self.subTest(page=path.relative_to(output).as_posix()):
                page = Page(path)
                base = urljoin(site.BASE, path.relative_to(output).as_posix())
                for _, attrs in page.tags:
                    for key in ("href", "src", "poster"):
                        if key not in attrs:
                            continue
                        url = urljoin(base, attrs[key])
                        if urlsplit(url).netloc != urlsplit(site.BASE).netloc:
                            continue
                        self.assertTrue(url.startswith(site.BASE), url)
                        local = output / unquote(urlsplit(url[len(site.BASE):]).path)
                        if local.is_dir():
                            local /= "index.html"
                        self.assertTrue(local.is_file(), url)
        for name in sorted(names):
            with self.subTest(film=name):
                directory = output / "watch" / name
                self.check_film(Page(directory / "index.html"), name, added)
                self.check_download(directory / f"{name}.zip", name)

    def check_film(self, page, name, added):
        folder = site.ROOT / "examples" / name
        film = site.read(folder / "film.json")
        shots = film["shots"]
        self.assertEqual(page.values("video", "src"), [f"../../{name}.mp4"])
        self.assertIn(f"{name}.zip", page.values("a", "href"))
        graph, = page.graph
        self.assertEqual(graph["@type"], "VideoObject")
        self.assertEqual(graph["name"], film["title"])
        self.assertEqual(graph["contentUrl"], site.BASE + f"{name}.mp4")
        self.assertEqual(graph["thumbnailUrl"], site.BASE + f"gallery/{name}.jpg")
        self.assertEqual(graph["transcript"], " ".join(row["text"] for row in shots))
        self.assertEqual(graph.get("uploadDate"), added)
        frames = site.ORIGINAL[name][2] if name in site.ORIGINAL else film["preview_frames"]
        self.assertAlmostEqual(float(graph["duration"][2:-1]), frames / 30, places=3)
        track = site.ROOT / "docs/gallery" / f"{name}.en.vtt"
        times = [float(t) for t in page.values("button", "data-time")]
        if track.exists():
            self.assertEqual(page.values("track", "src"), [f"../../gallery/{track.name}"])
            cues = track.read_text(encoding="utf-8").strip().split("\n\n")[1:]
            self.assertEqual(len(cues), len(shots))
            self.assertEqual(len(times), len(shots))
            for cue, time in zip(cues, times):
                _, interval, *text = cue.splitlines()
                hh, mm, ss = interval.split(" --> ")[0].split(":")
                self.assertAlmostEqual(time, int(hh)*3600 + int(mm)*60 + float(ss))
                self.assertIn(" ".join(text), page.text)
        else:
            self.assertTrue(name in site.ORIGINAL or "chapters" in film)
            self.assertFalse(page.values("track", "src"))
            if "chapters" in film:
                self.assertEqual(times, film["chapters"])
            elif (site.ROOT / "tools/chapters.json").exists():
                self.assertEqual(len(times), len(shots))
        question = folder / "lesson.json"
        answers = page.values("section", "data-answer")
        if question.exists():
            lesson = site.read(question)
            self.assertIn(lesson["answer"], range(3))
            self.assertEqual(answers, [str(lesson["answer"])])
            self.assertEqual(page.values("button", "data-index"), ["0", "1", "2"])
            for text in [lesson["question"], *lesson["choices"], lesson["why"], lesson["expected"],
                         lesson["try"], lesson["remix"], "python lab.py " + lesson["command"]]:
                self.assertIn(text, page.text)
        else:
            self.assertFalse(answers)

    def check_download(self, path, name):
        with ZipFile(path) as archive:
            members = set(archive.namelist())
            for entry in members:
                self.assertTrue(entry.startswith(name + "/"))
                self.assertNotIn("..", PurePosixPath(entry).parts)
                self.assertNotIn("\\", entry)
            film = json.loads(archive.read(name + "/film.json"))
            required = {"LICENSE", "START.txt", "sources.md"}
            for i, shot in enumerate(film["shots"], 1):
                required.add(shot.get("audio", f"voice/{i:02}.wav"))
                required.update(shot[k] for k in ("media", "insert") if k in shot)
            required.update(world["art"] for world in film.get("worlds", {}).values())
            if name == "spring":
                required.update(f"art/{s}.png" for s in ("tree", "fungi", "city", "cicada"))
            folder = site.ROOT / "examples" / name
            for asset in ["art.py", "lab.py", "test_lab.py", "lesson.json", "guide.en.md"]:
                if (folder / asset).is_file():
                    required.add(asset)
            for asset in required:
                self.assertGreater(archive.getinfo(name + "/" + asset).file_size, 0)
            self.assertNotIn(name + "/private.tmp", members)
