"""Read-only checks. Keep imports at module scope standard-library only."""

import importlib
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
