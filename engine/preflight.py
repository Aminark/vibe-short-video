"""Read-only checks. Keep imports at module scope standard-library only."""

import importlib
import json
import math
import re
import subprocess
import sys
from dataclasses import dataclass
from importlib.metadata import version


@dataclass(frozen=True)
class Finding:
    level: str
    field: str
    message: str
    shot: int = 0


def ffmpeg_tools():
    for tool, option in (("ffmpeg", "-encoders"), ("ffprobe", "-version")):
        try:
            data = subprocess.check_output(
                [tool, "-hide_banner", option], stderr=subprocess.STDOUT, timeout=10
            )
        except (OSError, subprocess.SubprocessError) as exc:
            yield Finding("error", tool, f"请安装 FFmpeg 并把 bin 目录加入 PATH（{exc}）")
            continue
        if tool == "ffmpeg" and not re.search(rb"(?m)^\s*V\S*\s+libx264\s", data):
            yield Finding("error", tool, "请换用包含 libx264 编码器的 FFmpeg 构建")
        else:
            yield Finding("ok", tool, "支持 libx264" if tool == "ffmpeg" else "可执行")


def check_fonts():
    from engine.design import font
    from engine.lettering import song

    for field, factory in (("font", font), ("song", song)):
        try:
            face = factory(36)
            # A Latin-only font can load successfully but draw the same box twice.
            if bytes(face.getmask("日")) == bytes(face.getmask("月")):
                raise ValueError("日、月两个字显示为相同字形")
            yield Finding("ok", field, str(face.path))
        except (OSError, ValueError, TypeError) as exc:
            yield Finding("error", field, f"{exc}。运行 python tools/font.py 或检查 SNAPCUT_FONT")


def check_gl():
    import moderngl

    try:
        try:
            ctx = moderngl.create_standalone_context()
        except Exception:  # glcontext backends can raise plain Exception.
            ctx = moderngl.create_standalone_context(backend="egl")
    except Exception as exc:
        return Finding("error", "OpenGL", f"{exc}。更新显卡驱动或安装 Mesa/EGL，可先用 examples/first")
    try:
        return Finding("ok", "OpenGL", str(ctx.info.get("GL_RENDERER", ctx.version_code)))
    finally:
        ctx.release()


def environment(silk=False):
    level = "ok" if sys.version_info >= (3, 10) else "error"
    yield Finding(level, "Python", f"{sys.version.split()[0]}（需 3.10+）")
    modules = {"Pillow": "PIL.ImageFont", "numpy": "numpy"}
    if silk:
        modules["moderngl"] = "moderngl"
    for package, module in modules.items():
        try:
            importlib.import_module(module)
            yield Finding("ok", package, version(package))
        except (ImportError, OSError, RuntimeError, ValueError) as exc:
            hint = "python -m pip install -r requirements.txt"
            yield Finding("error", package, f"{exc}。在当前 Python 环境运行 {hint}")
            continue
        if package == "Pillow":
            yield from check_fonts()
        if package == "moderngl":
            yield check_gl()
    yield from ffmpeg_tools()


def valid_number(value, low=0, high=math.inf):
    try:
        n = float(value)
    except (ValueError, TypeError, OverflowError):
        return False
    return not isinstance(value, bool) and math.isfinite(n) and low <= n <= high


def shot_fields(row, index, *, custom_art, silk):
    text, key = row.get("text"), row.get("key", "")
    if (not isinstance(text, str) or not text.strip()
            or len(text) > 18 or text.splitlines() != [text]):
        yield Finding("error", "text", "字幕需为 1 至 18 字的单行文本，含标点和空格", index)
    if not isinstance(key, str) or (key and (not isinstance(text, str) or key not in text)):
        yield Finding("error", "key", "重点词需原样出现在 text 中", index)
    if "insert" in row and not key:
        yield Finding("error", "insert", "插入素材需要设置 key", index)
    if row.get("fx") not in (None, "rev", "whoosh", "hit", "click"):
        yield Finding("error", "fx", "可选 rev、whoosh、hit 或 click", index)
    for field in ("key_at", "offset", "insert_offset"):
        if field in row and not valid_number(row[field]):
            yield Finding("error", field, "需要非负、有限的秒数", index)
    for field in ("say", "spoken_key", "headline", "media", "insert", "audio"):
        if field in row and (not isinstance(row[field], str) or not row[field].strip()):
            yield Finding("error", field, "需要非空字符串", index)
    if not silk and "media" not in row:
        scene = row.get("scene", "card")
        if not isinstance(scene, str) or not scene.strip():
            yield Finding("error", "scene", "需要非空的场景名", index)
        elif scene != "card" and not custom_art:
            yield Finding("error", "scene", f"未知场景 {scene}，请用 card 或提供 art.py", index)


def inspect_film(path):
    try:
        project = json.loads(path.read_text(encoding="utf-8-sig"))
    except (ValueError, OSError) as exc:
        yield Finding("error", "film", f"无法读取 UTF-8 JSON 文件 {path}（{exc}）")
        return
    if not isinstance(project, dict):
        yield Finding("error", "film", "顶层需要一个 JSON 对象")
        return
    if not valid_number(project.get("bpm", 120), 60, 200):
        yield Finding("error", "bpm", "每分钟拍数需在 60 至 200 之间")
    style = project.get("style", "drive")
    if style not in ("drive", "silk"):
        yield Finding("error", "style", "可选 drive 或 silk")
    shots = project.get("shots")
    if not isinstance(shots, list) or not shots:
        yield Finding("error", "shots", "至少需要一个镜头，格式为数组")
        return
    custom_art = (path.parent / "art.py").is_file()
    for index, row in enumerate(shots, 1):
        if not isinstance(row, dict):
            yield Finding("error", "shots", "镜头应为一个 JSON 对象", index)
            continue
        yield from shot_fields(row, index, custom_art=custom_art, silk=style == "silk")
