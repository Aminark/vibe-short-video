<div align="center">

# 🎬 Vibe Short Video · Narrated Explainer & Short-Video Agent Skill

**Let speech direct every cut.** Turn any topic, script, or local B-roll into beat-synced 9:16 vertical explainer videos with Claude Code or Codex.

**No Headless Browser · No Cloud API · Offline Mandarin TTS · Syllable-Aligned Captions · 3D Parallax Relief Engine · Dual-Ratio Covers & No-Music Stem**

<p>
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-MIT-2ea043?style=flat-square" alt="MIT License"></a>
  <img src="https://img.shields.io/badge/Python-3.10%2B-3776AB?style=flat-square" alt="Python 3.10+">
  <img src="https://img.shields.io/badge/Agents-Claude%20Code%20%C2%B7%20Codex%20%C2%B7%20Cursor-1f2937?style=flat-square" alt="AI Agents">
  <img src="https://img.shields.io/badge/Demos-4%20Built--in%20Films-d97706?style=flat-square" alt="4 Built-in Demos">
  <a href="README.md"><img src="https://img.shields.io/badge/文档-简体中文-d93829?style=flat-square" alt="简体中文"></a>
</p>

<p>
  <a href="#four-built-in-visual-worlds">4 Live Previews</a> ·
  <a href="#install-as-an-ai-agent-skill">Install Skill</a> ·
  <a href="#30-second-quickstart">30s Quickstart</a> ·
  <a href="#create-your-own-film-with-zero-python-code">Zero-Code JSON Worlds</a> ·
  <a href="README.md">简体中文</a>
</p>

</div>

---

## Four Built-in Visual Worlds

All **4 full-length demos** include pre-generated voice tracks and render straight out of the box — **no API keys, no model downloads, and no Chrome/Playwright needed**:

| Classical Silk · [8,000-Year Spring](examples/spring) | Cosmic Chiaroscuro · [100,000-Year Photon](examples/photon) | Abyssal Bioluminescence · [Mariana Trench](examples/abyss) | Cut-Paper Vector · [Wagon-Wheel Illusion](examples/wheel) |
| :---: | :---: | :---: | :---: |
| ![Spring demo GIF](docs/spring.gif) | ![Photon demo GIF](docs/photon.gif) | ![Abyss demo GIF](docs/abyss.gif) | ![Wheel demo GIF](docs/wheel.gif) |
| 3D parallax relief · rain & lanterns · pentatonic score | **100% JSON-driven** · solar embers · rainy window | **100% JSON-driven** · cyan marine snow · 10,984m | **Pure CPU vector rendering** · zero GPU needed |
| [▶ Watch MP4](https://raw.githubusercontent.com/Aminark/vibe-short-video/main/docs/spring.mp4) · [JSON](examples/spring/film.json) | [Physics Notes](examples/photon/sources.md) · [JSON](examples/photon/film.json) | [Oceanography Notes](examples/abyss/sources.md) · [JSON](examples/abyss/film.json) | [Sampling Notes](examples/wheel/sources.md) · [JSON](examples/wheel/film.json) |

---

## Why Vibe Short Video?

- **Local-First & Browserless**: Renders directly to BT.709 H.264 / AAC 1080×1920 30fps via Python + ModernGL/GLSL (with a pure-CPU Pillow/aggdraw mode for vector explainers and B-roll cuts).
- **100% JSON-Driven 3D Worlds**: Define custom `worlds`, camera presets (`tree`/`fungi`/`cicada`/`city`/`crown`), relief shapes, particle colors (`gold`/`amber`/`cyan`/`white`), animated 100-dot counters, and calligraphed finales directly in `film.json` — zero Python edits required.
- **Speech-Driven Beat Sync**: Automatically trims leading/trailing silence while preserving natural pauses, snaps shot boundaries to a half-beat grid, highlights keywords at exact SenseVoice ASR timestamps, triggers B-roll `insert` cuts on the spoken word, and ducks procedural BGM under narration.
- **Complete Creator Delivery Kit (`--kit`)**: Outputs `film.mp4`, `no-music.mp4` (narration + SFX only, ready for platform trending audio), `cover-9x16.jpg` (Douyin/TikTok/Reels/Shorts), `cover-3x4.jpg` (Xiaohongshu), `captions.srt`, `cuts.json`, `sheet.jpg`, and `publish.txt`.
- **Automated Quality Audit (`tools/check.py`)**: Full-stream decode verification checking exact frame count, A/V duration alignment, black frames, unintended freezes, audio peak headroom, and beat-grid drift.

---

## Install as an AI Agent Skill

Works with **Claude Code, Codex, Cursor, OpenClaw**, and any agent supporting `SKILL.md`:

```shell
# Option 1: One-line install via skills CLI
npx skills add Aminark/vibe-short-video

# Option 2: Clone into your local skills directory
git clone https://github.com/Aminark/vibe-short-video.git ~/.claude/skills/vibe-short-video
# For Codex: clone into ~/.codex/skills/vibe-short-video
```

---

## 30-Second Quickstart

Requirements: **Python 3.10+** and **FFmpeg / ffprobe** with `libx264`.

```shell
git clone https://github.com/Aminark/vibe-short-video.git
cd vibe-short-video
python -m pip install -r requirements.txt

# Render any of the 4 built-in examples
python snapcut.py --kit                            # Classical Silk (Zhuangzi)
python snapcut.py examples/photon/film.json --kit  # Cosmic Astronomy (JSON-driven)
python snapcut.py examples/abyss/film.json --kit   # Deep-Sea Descent (JSON-driven)
python snapcut.py examples/wheel/film.json --kit   # Pure CPU Vector Explainer

# Audit your rendered output
python tools/check.py build/photon --bpm 90
```

Download the exact open-source Noto Serif SC / Noto Sans SC fonts used in previews (one-time):

```shell
python tools/font.py
```

---

## Create Your Own Film with Zero Python Code

Scaffold a new project in one command:

```shell
python tools/new.py work/my-topic --title "Why the Moon Follows You" --style silk
# Or pure CPU B-roll / typography cards:
python tools/new.py work/my-clip --title "Quick Explainer" --style drive
```

Drop your 9:16 illustrations into `work/my-topic/art/`, record or synthesize offline Mandarin narration with `tools/speak.py` (Kokoro v1.1 zh), align keyword timestamps with `tools/align.py` (SenseVoice INT8), and render with `python snapcut.py work/my-topic/film.json --kit`.

- Storyboard & local B-roll guide: [docs/storyboard.md](docs/storyboard.md)
- Offline TTS & ASR keyword alignment: [docs/voice.md](docs/voice.md)
- Asset credits & third-party licenses: [docs/credits.md](docs/credits.md)

---

## Contributing & Support

If you find this project useful, please give it a **Star ⭐**!

- Suggest a new explainer topic via [Topic Issue Template](https://github.com/Aminark/vibe-short-video/issues/new?template=topic.md).
- Run `python -m unittest discover -s tests` before opening a Pull Request.

Released under the [MIT License](LICENSE).
