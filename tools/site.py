"""Build the public film library from checked-in previews. No network or tracking."""

import argparse
import json
import re
import shutil
import subprocess
from html import escape as h
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

ROOT = Path(__file__).resolve().parents[1]
REPO = "https://github.com/Aminark/vibe-short-video"
BASE = "https://aminark.github.io/vibe-short-video/"
ORIGINAL = {
    "first": ("剪辑入门", "Cut on a spoken keyword", 164),
    "spring": ("国风文学", "An 8,000-year spring", 1014),
    "abyss": ("地球与太空", "A dive into the Mariana Trench", 1104),
    "photon": ("地球与太空", "From the Sun to your window", 1254),
}


def read(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def put(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(data + "\n", encoding="utf-8", newline="\n")


def date_added(path):
    # Local archives lack history. Omit dates there instead of inventing an upload.
    if not (ROOT / ".git").exists():
        return ""
    return subprocess.check_output([
        "git", "log", "-1", "--diff-filter=A", "--format=%cI", "--", str(path.relative_to(ROOT))
    ], cwd=ROOT, text=True).strip()


def project_pack(name, film, output):
    """Put a single complete project in the archive, without caches or other films."""
    folder = ROOT / "examples" / name
    source = folder if name != "first" else folder.with_name("spring")
    data = json.loads(json.dumps(film))
    files = {"sources.md"}
    for filename in ("art.py", "art/prompts.md", "lab.py", "test_lab.py", "lesson.json",
                     "README.md", "workshop.md", "experiment.py", "guide.en.md"):
        if (source / filename).is_file():
            files.add(filename)
    if name == "spring":
        files.update(f"art/{stem}.png" for stem in ("tree", "fungi", "city", "cicada"))
    for world in data.get("worlds", {}).values():
        files.add(world["art"])
    for i, shot in enumerate(data["shots"], 1):
        for key in ("media", "insert", "audio"):
            if key in shot:
                path = (folder / shot[key]).resolve().relative_to(source.resolve())
                shot[key] = path.as_posix()
                files.add(shot[key])
        files.add(shot.get("audio", f"voice/{i:02}.wav"))
    with ZipFile(output, "w", ZIP_DEFLATED, compresslevel=3) as archive:
        for filename in sorted(files):
            path = (source / filename).resolve()
            entry = path.relative_to(source.resolve()).as_posix()
            archive.write(path, name + "/" + entry)
        archive.write(ROOT / "LICENSE", name + "/LICENSE")
        archive.writestr(name + "/film.json", json.dumps(data, ensure_ascii=False, indent=2) + "\n")
        archive.writestr(name + "/START.txt", f"""Extract this project under work/ in Vibe Short Video.
From the repository root run
python snapcut.py work/{name}/film.json --kit

Source and renderer
{REPO}
Read any custom art.py before running. Use only trusted projects.
""")


def get_film(path):
    name = path.stem
    if not re.fullmatch("[a-z0-9-]+", name):
        raise ValueError(f"Invalid film id {name}")
    folder = ROOT / "examples" / name
    data = read(folder / "film.json")
    gallery = ROOT / "docs/gallery"
    if name in ORIGINAL:
        series, english, frames = ORIGINAL[name]
    else:
        series, english, frames = data["series"], data["title_en"], data["preview_frames"]
    if not (gallery / (name + ".jpg")).is_file() or not path.stat().st_size:
        raise ValueError(f"Missing preview or poster for {name}")
    starts = []
    has_track = (gallery / f"{name}.en.vtt").is_file()
    if has_track:
        cues = (gallery / f"{name}.en.vtt").read_text(encoding="utf-8").strip().split("\n\n")[1:]
        for cue in cues:
            _, line, *text = cue.splitlines()
            hour, minute, second = line.split(" --> ")[0].split(":")
            starts.append((3600 * int(hour) + 60 * int(minute) + float(second), " ".join(text)))
        if len(starts) != len(data["shots"]):
            raise ValueError(f"Caption count differs from storyboard for {name}")
    elif "chapters" in data:
        starts = [(float(t), "") for t in data["chapters"]]
        if len(starts) != len(data["shots"]):
            raise ValueError(f"Chapter count differs from storyboard for {name}")
    elif name in ORIGINAL and (ROOT / "tools/chapters.json").exists():
        starts = [(t, "") for t in read(ROOT / "tools/chapters.json")[name]]
    return dict(name=name, data=data, category=series, english=english, frames=frames, track=has_track,
                starts=starts, added=date_added(path), folder=folder)


def shell(title, summary, url, content, *, prefix, poster="first.jpg", schema=None):
    graph = ""
    if schema:
        graph = '<script type="application/ld+json">' + json.dumps(
            schema, ensure_ascii=False).replace("<", "\\u003c") + "</script>"
    return f"""<!doctype html>
<html lang="zh-CN"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{h(title)} · Vibe Short Video</title>
<link rel="canonical" href="{BASE}{url}">
<meta name="description" content="{h(summary)}">
<meta property="og:title" content="{h(title)}">
<meta property="og:description" content="{h(summary)}">
<meta property="og:url" content="{BASE}{url}">
<meta property="og:image" content="{BASE}{poster}">
<link rel="stylesheet" href="{prefix}gallery/library.css">
<script defer src="{prefix}gallery/library.js"></script>{graph}
</head><body><header><a class="brand" href="{prefix}index.html">Vibe Short Video</a>
<nav><a href="{prefix}watch/index.html">全部短片</a><a href="{REPO}">GitHub ↗</a></nav></header>
<main>{content}</main>
<footer>普通话合成旁白 · 部分插画由 AI 生成 · <a href="{REPO}/blob/main/docs/credits.md">素材说明</a>
 · <a href="{REPO}/issues/new?template=topic.md">建议下一期</a></footer></body></html>"""


def tile(film, prefix):
    name, data = film["name"], film["data"]
    return f"""<a class="film" data-group="{h(film['category'])}" href="{prefix}watch/{name}/index.html">
<img loading="lazy" src="{prefix}gallery/{name}.jpg" alt="">
<small>{h(film['category'])}　{round(film['frames']/30)} 秒</small>
<strong>{h(data['title'])}</strong><span lang="en">{h(film['english'])}</span></a>"""


def library(films):
    filters = "".join(f'<option>{h(x)}</option>' for x in sorted({f["category"] for f in films}))
    lead = f"""<div class="intro"><h1>知识短片放映室</h1>
<p>从一句旁白找到画面。挑一部短片，读分镜，下载工程试剪。</p>
<div class="filter"><input id="search" type="search" aria-label="搜索中英文片名" placeholder="搜索片名或主题">
<select id="group" aria-label="筛选主题"><option value="">全部主题</option>{filters}</select>
<output id="total" aria-live="polite">{len(films)} 部</output></div></div>"""
    content = lead + '<div class="grid">' + "".join(tile(f, "../") for f in films) + "</div>"
    return shell("知识短片放映室", "按主题查找带中文旁白、字幕和可编辑 Python 工程的知识短片。",
                 "watch/", content, prefix="../")


def lesson_html(lesson):
    options = "".join(f'<button data-index="{i}">{h(c)}</button>' for i,c in enumerate(lesson["choices"]))
    return f"""<section id="question" data-answer="{lesson['answer']}"><h2>{h(lesson["question"])}</h2>
<div class="choices">{options}</div><output id="result" aria-live="polite"></output>
<details id="why"><summary>核对推导</summary><p>{h(lesson["why"])}</p></details>
<h3>改变一个条件</h3><p>{h(lesson["try"])}</p>
<pre>python lab.py {h(lesson["command"])}</pre>
<details><summary>查看实验结果</summary><pre>{h(lesson["expected"])}</pre></details>
<h3>把它改成自己的版本</h3><p>{h(lesson["remix"])}</p></section>"""


def watch(f, related):
    name, data = f["name"], f["data"]
    folder = f["folder"]
    title, summary = data["title"], data["description"]
    poster = f"gallery/{name}.jpg"
    repo = f"{REPO}/blob/main/examples/"
    source = "spring" if name == "first" else name
    track = ""
    rows = []
    for i, shot in enumerate(data["shots"]):
        text = h(shot["text"])
        if f["starts"]:
            t, english = f["starts"][i]
            rows.append(f'<button data-time="{t}"><time>{int(t)//60:02}:{int(t)%60:02}</time>'
                        f'<span>{text}<small lang="en">{h(english)}</small></span></button>')
        else:
            rows.append(f'<p>{i+1:02}　{text}</p>')
    if f["track"]:
        track = f'<track kind="subtitles" srclang="en" label="English" src="../../gallery/{name}.en.vtt">'
    guide = ""
    if (ROOT / "docs/gallery" / f"try-{name}.js").is_file():
        guide = (f'<section id="experiment"></section>'
                 f'<script defer src="../../gallery/try-{name}.js"></script>')
    if (folder / "lesson.json").is_file():
        guide += lesson_html(read(folder / "lesson.json"))
    if (folder / "guide.en.md").exists():
        guide += f'<a class="manual" lang="en" href="{repo}{name}/guide.en.md">English lab notes ↗</a>'
    cards = "".join(tile(item, "../../") for item in related)
    html = f"""<article class="viewer">
<div class="player"><video controls playsinline preload="metadata" poster="../../{poster}" aria-label="{h(title)}"
src="../../{name}.mp4">{track}</video></div>
<div class="notes"><small>{h(f['category'])}　/　{round(f['frames']/30)} 秒</small>
<h1>{h(title)}</h1><span lang="en">{h(f['english'])}</span>
<p>{h(summary)}</p>
<div class="actions"><a class="download" href="{name}.zip" download>下载这部工程</a>
<a href="{repo}{name}/film.json">分镜 JSON ↗</a><a href="{repo}{source}/sources.md">出处 ↗</a></div>
<h2>{'点击台词跳到这一镜' if f['starts'] else '逐镜台词'}</h2><div class="lines">{''.join(rows)}</div>
<details><summary>怎样在本机渲染？</summary><p>按 <a href="{REPO}#readme">安装指南</a> 准备渲染器。将 ZIP 解压到仓库的 work 目录，检查自定义 art.py 后在仓库根目录运行</p>
<pre>python snapcut.py work/{name}/film.json --kit</pre><p>示例已附录音。成片将写入 build/{name}/film.mp4。</p></details>
{guide}</div></article><section><h2>接着看</h2><div class="grid">{cards}</div></section>"""
    schema = {"@context":"https://schema.org","@type":"VideoObject","name":title,
              "description":summary,"contentUrl":f"{BASE}{name}.mp4","thumbnailUrl":BASE+poster,
              "duration":f"PT{f['frames']/30:.3f}S","inLanguage":"zh-CN",
              "transcript":" ".join(shot["text"] for shot in data["shots"])}
    if f["added"]:
        schema["uploadDate"] = f["added"]
    return shell(title+" | "+f["english"], summary, f"watch/{name}/", html,
                 prefix="../../", poster=poster, schema=schema)


def build(output):
    docs = ROOT / "docs"
    output.mkdir(parents=True, exist_ok=True)
    if any(output.iterdir()):
        raise ValueError("Choose an empty directory so retired films cannot be redeployed.")
    shutil.copytree(docs / "gallery", output / "gallery")
    shutil.copyfile(docs / "first.jpg", output / "first.jpg")
    films = sorted((get_film(p) for p in sorted(docs.glob("*.mp4"))),
                   key=lambda f: f["added"], reverse=True)
    put(output / "watch/index.html", library(films))
    urls = ["", "watch/"]
    for i, f in enumerate(films):
        name = f["name"]
        shutil.copyfile(docs / f"{name}.mp4", output / f"{name}.mp4")
        other = films[i+1:] + films[:i]
        other.sort(key=lambda g: g["category"] != f["category"])
        directory = output / "watch" / name
        put(directory / "index.html", watch(f, other[:3]))
        project_pack(name, f["data"], directory / (name + ".zip"))
        urls.append(f"watch/{name}/")
    entries = "".join(f"<url><loc>{BASE}{url}</loc></url>" for url in urls)
    put(output / "sitemap.xml", '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
        + entries + "</urlset>")
    put(output / "robots.txt", "User-agent: *\nAllow: /\nSitemap: " + BASE + "sitemap.xml")
    home = (docs / "index.html").read_text(encoding="utf-8")
    featured = re.findall(r'\{id: "([a-z]+)"', (docs / "gallery/player.js").read_text(encoding="utf-8"))
    if not set(featured) <= {f["name"] for f in films}:
        raise ValueError("Missing featured film")
    newest = [f for f in films if f["name"] not in featured][:4]
    content = '<section class="archive"><a href="watch/index.html">浏览全部 ' + str(len(films)) + ' 部短片与工程 ↗</a>'
    for film in newest:
        content += f'<a href="watch/{film["name"]}/index.html">{h(film["data"]["title"])}</a>'
    home = home.replace('href="watch/"', 'href="watch/index.html"')
    home = home.replace("</main>", content + "</section></main>")
    put(output / "index.html", home)
    print(f"Built {len(films)} watch pages and individual project downloads.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    build(parser.parse_args().out)
