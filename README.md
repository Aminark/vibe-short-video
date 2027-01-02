# Vibe Short Video · 用 Python 把中文旁白剪成短片

用 Python 和 FFmpeg 把中文旁白、图片与本地视频剪成 **9:16 有声知识短片**。可以直接运行，也可以交给 Claude Code 或 Codex。内置样片附带录音，试剪无需 API Key、语音模型或浏览器。

**[▶ 先看《雨夜追车》](https://aminark.github.io/vibe-short-video/watch/shutter/) · [片库与工程下载](https://aminark.github.io/vibe-short-video/watch/) · [下载 5 秒试片](https://raw.githubusercontent.com/Aminark/vibe-short-video/main/docs/first.mp4) · [打开两镜工程](examples/first/film.json) · [English](README.en.md)**

[![同一辆车，两种快门。拖动滑杆观察雨夜的尾灯光轨](docs/night.jpg)](https://aminark.github.io/vibe-short-video/watch/shutter/#experiment)

**光轨长十倍，车就快十倍吗？** [自己调一次快门](https://aminark.github.io/vibe-short-video/watch/shutter/#experiment)，再看[雨街的绘制代码](examples/shutter/art.py)和[七镜脚本](examples/shutter/README.md)。画面由 Python 生成，预览附中英字幕。想快速跑通渲染器，可以从下面的两镜试剪开始。

[![从「80 年」字卡到江城，听到「百分之一」的瞬间切换到大椿](docs/first.jpg)](https://aminark.github.io/vibe-short-video/#first)

**听到「百分之一」的瞬间，江城切到古树。** 中图和右图只差一帧。第二句从第 52 帧开始，`key_at` 是裁掉首尾静音后的 2.28 秒。按 30 fps 计算，`52 + round(2.28 × 30) = 120`。第 120 帧（从零计数）换图，字幕同步变黄。

[环境自检](docs/doctor.md) · [新建与改编](docs/authoring.md)

## 先剪出第一条

准备 Python 3.10+、带 libx264 的 FFmpeg 5.1+、ffprobe 和中文字体。建议在虚拟环境里运行。

```sh
git clone https://github.com/Aminark/vibe-short-video.git
cd vibe-short-video
python -m pip install -r requirements.txt
python snapcut.py examples/first/film.json --kit
python tools/check.py build/first
```

打开 `build/first/film.mp4`。这个例子只用 CPU。缺少中文字体时先运行 `python tools/font.py`，或将 `SNAPCUT_FONT` 设为本机中文字体文件的路径。

**试着改一处。** 把 [两镜工程](examples/first/film.json) 复制到 `work/first/film.json`，将第二镜的 `key_at` 从 `2.28` 改成 `1.28`。运行 `python snapcut.py work/first/film.json --out build/early`，听一遍提前一秒的版本。用 [分镜教程](docs/storyboard.md) 换成自己的图片和录音。

## 挑一条片子拆开看

| 题目 | 可以学到什么 | 工程与依据 |
| --- | --- | --- |
| [八千岁为春](https://aminark.github.io/vibe-short-video/#spring) | 如何用一百盏灯把古文里的八千年变成可见的比例 | [分镜](examples/spring/film.json) · [原典](examples/spring/sources.md) |
| [潜入马里亚纳海沟](https://aminark.github.io/vibe-short-video/#abyss) | 蓝绿粒子、分层下潜与深度对比 | [分镜](examples/abyss/film.json) · [依据](examples/abyss/sources.md) |
| [一粒光子的十万年](https://aminark.github.io/vibe-short-video/#photon) | 用连续运镜串起太阳内部的能量输运和窗前的晨光 | [分镜](examples/photon/film.json) · [依据](examples/photon/sources.md) |

```sh
python snapcut.py examples/first/film.json --sheet
python snapcut.py examples/spring/film.json --pilot 6
python snapcut.py examples/photon/film.json --kit
python tools/check.py build/photon --bpm 90
```

- `--sheet` 输出分镜拼图、字幕和切点表。`--pilot 6` 保留整句，片长可能略超 6 秒。
- `--kit` 额外生成无配乐版（保留旁白和音效）、两种比例的封面和发布文案。默认成片是 1080 × 1920、30 fps、H.264 + AAC。
- `silk` 场景需要可用的 OpenGL 上下文。用 `worlds` 指定插画与运镜，用 `motes`、`counter`、`finale` 控制粒子、计数和题字。自定义 `art.py` 会在本机执行，只运行可信工程。
- `key_at` 可手填，也可用 [Kokoro 配音与 SenseVoice 对齐](docs/voice.md)。省略时按文字比例估算。`tools/check.py` 解码检查帧数、黑帧、音轨与计划切点，重音是否听起来自然仍需试听。

## 给 Agent 的起步任务

```sh
npx skills add Aminark/vibe-short-video
```

也可以把仓库克隆到 `~/.codex/skills/vibe-short-video` 或 `~/.claude/skills/vibe-short-video`。将下面的任务发给 Agent。

> 阅读 SKILL.md，用 examples/first 的两句配音剪一个 A/B 对照。A 在「百分之一」换图，B 提前一秒。分别导出到 build/on-time 和 build/early，告诉我切点相差多少帧。保留原始工程。

从空白选题开始可以用 `python tools/new.py work/my-film --style drive --title "为什么月亮跟着我走"`，再填入自己的台词与录音。选用插画运镜时改成 `--style silk` 并准备插画。

[制作规范](SKILL.md) · [素材与许可](docs/credits.md) · [提交选题](https://github.com/Aminark/vibe-short-video/issues/new?template=topic.md) · [MIT](LICENSE)

提交改动前请运行 `python -m unittest discover -s tests`。
