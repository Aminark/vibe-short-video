# Vibe Short Video

Turn Mandarin narration, local footage and illustrations into vertical explainers with Python and FFmpeg. Run the CLI directly or install the [agent skill](SKILL.md) with `npx skills add Aminark/vibe-short-video`.

**[Night chase · interactive shutter demo](https://aminark.github.io/vibe-short-video/watch/shutter/) · [Films and project downloads](https://aminark.github.io/vibe-short-video/watch/) · [5-second MP4](https://raw.githubusercontent.com/Aminark/vibe-short-video/main/docs/first.mp4) · [Two-shot project](examples/first/film.json) · [中文](README.md)**

[![A title card, a city at night and a cut to a tree on the spoken keyword](docs/first.jpg)](https://aminark.github.io/vibe-short-video/#first)

The last two frames are consecutive. When the narrator says “one percent”, the city gives way to the tree. The second shot starts on frame 52. Its keyword starts 2.28 seconds into the trimmed recording, so the cut lands on frame `52 + round(2.28 × 30) = 120`, counting from zero.

## Render a short clip on CPU

Install Python 3.10+, FFmpeg 5.1+ with libx264, ffprobe and a Chinese font. The examples include narration. You can render them without TTS models, a browser or an API key.

```sh
git clone https://github.com/Aminark/vibe-short-video.git
cd vibe-short-video
python -m pip install -r requirements.txt
python snapcut.py examples/first/film.json --kit
python tools/check.py build/first
```

Open `build/first/film.mp4`. Missing glyphs? Run `python tools/font.py` to fetch Noto fonts or point `SNAPCUT_FONT` to a local CJK font. Copy the JSON file to `work/first/film.json` and change the second `key_at` to `1.28`. Render with `python snapcut.py work/first/film.json --out build/early` to hear how a one-second shift changes the edit.

## Take a film apart

| Film | Learn from the project |
| --- | --- |
| [8,000-Year Spring](https://aminark.github.io/vibe-short-video/#spring) | [Count a hundred lifetimes](examples/spring/film.json) in a moving illustration |
| [Mariana Trench](https://aminark.github.io/vibe-short-video/#abyss) | [Set up an underwater descent](examples/abyss/film.json) |
| [A photon's journey](https://aminark.github.io/vibe-short-video/#photon) | [Connect solar energy transport to a morning window](examples/photon/film.json) |

```sh
python snapcut.py examples/first/film.json --sheet
python snapcut.py examples/spring/film.json --pilot 6
python snapcut.py examples/photon/film.json --kit
python tools/check.py build/photon --bpm 90
```

Use `--sheet` to check framing, subtitles and planned cuts. A pilot keeps whole sentences. `--kit` adds two cover ratios, publishing copy and a music-free version with narration and effects. Movies are 1080 × 1920 at 30 fps with H.264 and AAC. The `silk` examples require OpenGL. Only render trusted projects since custom scenes can execute a local `art.py`.

## Make your own

```sh
python tools/new.py work/topic --style drive --title "Your topic"
```

Edit the storyboard, supply `voice/01.wav` and subsequent lines, then run `python snapcut.py work/topic/film.json --kit`. Set `key_at` manually or use SenseVoice. If omitted, timing is estimated from text position. Listen to the edit even after the technical checks pass.

[Storyboard guide](docs/storyboard.md) · [Offline narration and alignment](docs/voice.md) · [Credits](docs/credits.md) · [Suggest a topic](https://github.com/Aminark/vibe-short-video/issues/new?template=topic.md) · [MIT](LICENSE)

Run `python -m unittest discover -s tests` before submitting changes.
