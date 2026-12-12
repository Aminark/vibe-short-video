"""A traveling camera across successive illustrated reliefs, with airborne leaves."""

import math
from pathlib import Path

import numpy as np
from PIL import Image

from .design import SIZE
from .timeline import FPS

GLSL = Path(__file__).parent / "glsl"
# Each track is keyed to a continuous group of speech lines, including its overlap.
# Keys are camera x, y and forward distance in the normalized scene, then roll.
TRACKS = {
    "tree": [
        (0, 0, 0.044, 0.005),
        (-0.08, -0.022, 0.24, -0.022),
        (-0.13, 0.022, 0.39, -0.008),
        (0.027, 0.125, 0.41, 0.032),
        (0.07, 0.226, 0.54, 0.045),
    ],
    "fungi": [
        (-0.034, 0.137, 0.41, 0.038),
        (-0.05, 0.04, 0.238, 0.014),
        (0.005, -0.009, 0.082, -0.008),
        (0.083, -0.046, 0.274, -0.028),
        (0.103, -0.176, 0.421, -0.038),
    ],
    "cicada": [
        (-0.063, 0.155, 0.42, -0.04),
        (0.044, 0.022, 0.225, -0.02),
        (0.028, -0.016, 0.10, 0.01),
        (0.103, -0.061, 0.343, 0.031),
        (0.114, -0.14, 0.444, 0.048),
    ],
    "city": [
        (0.016, 0.144, 0.396, 0.042),
        (0.046, 0.058, 0.22, 0.008),
        (-0.015, -0.022, 0.086, -0.013),
        (-0.044, -0.085, 0.272, -0.028),
        (0.012, -0.174, 0.466, -0.023),
    ],
    "crown": [
        (-0.08, 0.131, 0.395, -0.013),
        (-0.112, 0.022, 0.337, -0.02),
        (-0.015, -0.053, 0.245, 0.01),
        (0.012, -0.042, 0.145, 0.002),
        (0.0, 0.0, 0.033, 0.0),
    ],
}
ART = ["tree", "fungi", "cicada", "city"]


def camera(name, progress):
    keys = np.asarray(TRACKS[name])
    f = max(0.0, min(1.0, progress)) * (len(keys) - 1)
    i = min(len(keys) - 2, int(f))
    u = f - i
    a, b, c, d = keys[[max(0, i - 1), i, i + 1, min(i + 2, len(keys) - 1)]]
    return 0.5 * (
        2 * b + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u**2 + (3 * b - a - 3 * c + d) * u**3
    )


def program(ctx, name):
    return ctx.program(
        **{
            kind + "_shader": (GLSL / f"{name}.{ext}").read_text(encoding="utf-8")
            for kind, ext in [("vertex", "vert"), ("fragment", "frag")]
        }
    )


class Journey:
    def __init__(self, cuts, root):
        try:
            import moderngl as gl
        except ImportError as exc:
            raise RuntimeError("国风场景需要 moderngl，请安装 requirements.txt") from exc
        self.gl = gl
        self.count = None
        if any(c.shot.get("count") for c in cuts):
            self.count = (
                min(c.start for c in cuts if c.shot.get("count")),
                max(c.stop for c in cuts if c.shot.get("count")),
            )
        self.sections = []
        for cut in cuts:
            name = cut.shot.get("world")
            name = {"roots": "tree", "end": "crown"}.get(name, name)
            if name not in TRACKS:
                raise ValueError(f"未定义镜头轨迹 {name}")
            if not self.sections or self.sections[-1][0] != name:
                self.sections.append([name, cut.start, cut.stop])
            else:
                self.sections[-1][2] = cut.stop
        try:
            ctx = gl.create_standalone_context()
        except Exception:  # noqa: BLE001 - glcontext native backends raise plain Exception
            ctx = gl.create_standalone_context(backend="egl")
        self.ctx = ctx
        self.p = program(ctx, "landscape")
        self.sky = program(ctx, "sky")
        self.air = program(ctx, "air")
        self.weather = program(ctx, "weather")
        self.images = {}
        for name in ART:
            with Image.open(root / "art" / f"{name}.png") as im:
                tex = ctx.texture(im.size, 3, im.convert("RGB").tobytes())
                tex.build_mipmaps()
                tex.repeat_x = tex.repeat_y = False
                self.images[name] = tex
        u, v = np.meshgrid(np.linspace(0, 1, 151), np.linspace(0, 1, 251))
        grid = np.stack((u, v), -1).astype("f4")
        ix = np.arange(u.size, dtype="i4").reshape(u.shape)
        ids = ix[:-1, :-1, None] + np.array([0, 1, 151, 1, 152, 151], dtype="i4")
        self.terrain = ctx.simple_vertex_array(
            self.p, ctx.buffer(grid), "uv", index_buffer=ctx.buffer(ids)
        )
        quad = np.array([[0, 0], [0, 1], [1, 0], [1, 1]], dtype="f4")
        self.quad = ctx.simple_vertex_array(self.sky, ctx.buffer(quad), "uv")
        rng = np.random.default_rng(192)
        self.grain = ctx.texture((512, 512), 1, rng.integers(0, 256, (512, 512), dtype="u1"))
        self.motes = ctx.simple_vertex_array(
            self.air, ctx.buffer(rng.random((696, 3), dtype="f4")), "seed"
        )
        self.drops = ctx.simple_vertex_array(
            self.weather, ctx.buffer(rng.random((1740, 3), dtype="f4")), "seed"
        )
        self.views = []
        for _ in range(3):
            color = ctx.texture(SIZE, 4)
            color.repeat_x = color.repeat_y = False
            self.views.append(ctx.framebuffer([color]))
        self.sky["first"], self.sky["second"], self.sky["grain"] = 0, 1, 2
        self.grain.use(2)
        ctx.enable(gl.PROGRAM_POINT_SIZE)

    def landscape(self, slot, index, f):
        name, start, end = self.sections[index]
        pad = 0.67 * FPS
        lo = start - (pad if index else 0)
        hi = end + (pad if index < len(self.sections) - 1 else 0)
        x, y, z, roll = camera(name, (f - lo) / (hi - lo))
        if name == "crown":
            name = "tree"
        tex = self.images[name]
        self.views[slot].use()
        self.ctx.clear(0.014, 0.036, 0.04)
        tex.use(0)
        self.p["art"] = 0
        self.p["t"] = f / FPS
        self.p["aspect"] = (SIZE[0] / SIZE[1]) / (tex.width / tex.height)
        self.p["eye"] = (x, y, z)
        self.p["scene"] = ART.index(name)
        self.terrain.render()
        return roll

    def frame(self, f):
        gl = self.gl
        pad = 0.67 * FPS
        i = next(
            (j for j, section in enumerate(self.sections) if f < section[2] + pad),
            len(self.sections) - 1,
        )
        roll = self.landscape(0, i, f)
        mix = 0.0
        if i < len(self.sections) - 1 and f > self.sections[i][2] - pad:
            mix = (f - self.sections[i][2] + pad) / (pad * 2)
            roll += (self.landscape(1, i + 1, f) - roll) * mix
        self.views[2].use()
        for slot in range(2):
            self.views[slot].color_attachments[0].use(slot)
        self.sky["blend"] = mix
        self.sky["roll"] = roll
        self.sky["direction"] = -1 if i == 0 else 1
        self.sky["t"] = f / FPS
        self.quad.render(gl.TRIANGLE_STRIP)
        self.ctx.enable(gl.BLEND)
        self.ctx.blend_func = gl.SRC_ALPHA, gl.ONE_MINUS_SRC_ALPHA
        self.air["t"] = f / FPS
        self.air["flight"] = i + (0.5 - 0.5 * math.cos(math.pi * mix))
        self.air["season"] = 0.6 + 0.32 * math.cos(f / FPS)
        self.motes.render(gl.POINTS)
        name, start, end = self.sections[i]
        if name in ("city", "cicada"):
            rain = name == "cicada"
            progress = (f - start) / (end - start)
            power = max(0, min(1, (progress - (0.37 if rain else 0.04)) * 8, (0.95 - progress) * 8))
            self.weather["t"] = f / FPS
            self.weather["rain"] = float(rain)
            self.weather["power"] = power
            self.drops.render(gl.POINTS, vertices=1740 if rain else 62)
        self.ctx.disable(gl.BLEND)
        return Image.frombytes("RGB", SIZE, self.views[2].read(components=3))
