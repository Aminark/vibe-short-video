"""Subtitles and fine gold chapter marks over the moving painting."""

import math
from functools import lru_cache
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

from .design import ROOT, ease, font, paste

GOLD = "#ffda83"
WHITE = "#fff7df"


@lru_cache(maxsize=8)
def song(size):
    path = ROOT / ".cache/serif.ttf"
    if path.exists():
        f = ImageFont.truetype(str(path), size)
        f.set_variation_by_axes([750])
        return f
    for path in (
        "C:/Windows/Fonts/simsun.ttc",
        "/System/Library/Fonts/Supplemental/Songti.ttc",
        "/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc",
    ):
        if Path(path).exists():
            return ImageFont.truetype(path, size)
    return font(size)


@lru_cache(maxsize=64)
def line(text, accent, size, width, color=WHITE):
    face = song(size)
    pad = size // 2
    w = math.ceil(face.getlength(text)) + 2 * pad
    art = Image.new("RGBA", (w, 2 * size))
    d = ImageDraw.Draw(art)
    d.text((pad, size), text, font=face, fill="#030b0f", anchor="lm", stroke_width=4)
    art = art.filter(ImageFilter.GaussianBlur(7))
    d = ImageDraw.Draw(art)
    x = pad
    parts = text.partition(accent) if accent else [text]
    for i, p in enumerate(parts):
        d.text(
            (x, size - 3),
            p,
            font=face,
            fill=GOLD if i == 1 else color,
            anchor="lm",
            stroke_width=2,
            stroke_fill=(4, 17, 19, 194),
        )
        x += face.getlength(p)
    if w > width:
        art = art.resize((width, round(art.height * width / w)), Image.Resampling.LANCZOS)
    return art


def lantern_count(img, frac):
    # 100 distinct lights, each representing eighty years. They gradually form a ring.
    edge = min(1, frac * 1.36)
    opacity = min(1, frac * 12, (1 - frac) * 9)
    if opacity <= 0:
        return
    plate = Image.new("RGBA", (980, 440))
    d = ImageDraw.Draw(plate)
    d.ellipse((116, 65, 864, 375), fill=(1, 14, 20, 139))
    plate = plate.filter(ImageFilter.GaussianBlur(52))
    d = ImageDraw.Draw(plate)
    for i in range(100):
        a = 2 * math.pi * i / 100
        x, y = 490 + 392 * math.sin(a), 220 - 163 * math.cos(a)
        active = i < 100 * edge
        r = 4 if i % 10 else 7
        d.ellipse(
            (x - r, y - r, x + r, y + r),
            fill=(255, 218, 135, 240) if active else (246, 229, 192, 92),
        )
    # Count labels are cached at the two meaningful plateaus only.
    if edge >= 1:
        paste(plate, line("八十年 × 一百", "一百", 65, 680), 490, 220)
    else:
        paste(plate, line("八十年", "", 65, 680), 490, 220)
    plate.putalpha(plate.getchannel("A").point(lambda a: round(a * opacity)))
    paste(img, plate, 526, 1090)


def typeset(img, cut, k, journey):
    shot = cut.shot
    f = cut.start + k
    name = shot["world"]
    if journey.count:
        a, b = journey.count
        if a <= f < b:
            lantern_count(img, (f - a) / (b - a))
    if name == "end":
        for j, ch in enumerate("以八千岁为春"):
            u = ease((k - 3 * j) / 11)
            if u:
                word = line(ch, "", 129, 280, GOLD).copy()
                word.putalpha(word.getchannel("A").point(lambda a, gain=u: round(a * gain)))
                paste(img, word, 200 + 136 * j, 1412 + 32 * (1 - u))
        if k > 24:
            paste(img, line("《 庄 子 · 逍 遥 游 》", "", 41, 730), 540, 1557)
        return
    if name in ("fungi", "cicada", "city", "crown"):
        title = {"fungi": "朝菌", "cicada": "夏蝉", "city": "人间", "crown": "大椿"}[name]
        _, start, end = next(s for s in journey.sections if s[1] <= f < s[2])
        power = min(ease((f - start - 9) / 17), ease((end - f - 14) / 21))
        if power > 0:
            x = 140 if name != "fungi" else 878
            chapter = Image.new("RGBA", (196, 410))
            for j, ch in enumerate(title):
                paste(chapter, line(ch, "", 99, 196, GOLD), 98, 107 + 108 * j)
            d = ImageDraw.Draw(chapter)
            d.line((98, 288, 98, 359), fill=GOLD, width=2)
            d.polygon([(98, 368), (104, 376), (98, 384), (92, 376)], GOLD)
            chapter.putalpha(chapter.getchannel("A").point(lambda a: round(a * power)))
            paste(img, chapter, x, 456 - 33 * power)
    caption = line(shot["text"], shot.get("key", "") if k >= cut.accent else "", 68, 961)
    paste(img, caption, 515, 1471 + 17 * (1 - ease(k / 6)))


def cover(img, project, path):
    for ratio, box in [("9x16", (0, 0, 1080, 1920)), ("3x4", (0, 28, 1080, 1468))]:
        paper = img.crop(box)
        y = round(paper.height * 0.78)
        shade = Image.new("RGBA", (1080, 482))
        ImageDraw.Draw(shade).rectangle((0, 73, 1080, 426), fill=(3, 13, 20, 181))
        paste(paper, shade.filter(ImageFilter.GaussianBlur(62)), 540, y + 64)
        paste(paper, line(project["title"], "", 163, 975, GOLD), 540, y)
        paste(paper, line(project["cover_line"], "", 57, 920), 540, y + 164)
        paper.save(path / f"cover-{ratio}.jpg", quality=95, subsampling=0)
