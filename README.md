# Vibe Short Video · 有声知识短片

**让旁白指挥镜头。** 在[两镜示例](examples/first/film.json)里，读到“百分之一”，字幕亮起，画面从万家灯火切到一棵巨树。

用 Claude Code 或 Codex，把选题、文案和手头素材做成抖音、小红书的 9:16 科普视频。支持离线中文配音、自动字幕、卡点剪辑、国风动画和封面导出。

[**▶ 看 33.8 秒有声样片**](https://raw.githubusercontent.com/Aminark/vibe-short-video/main/docs/spring.mp4) · [用自己的照片试剪](docs/storyboard.md) · [本地配音与关键词对齐](docs/voice.md) · [下载源码 ZIP](https://github.com/Aminark/vibe-short-video/archive/refs/heads/main.zip)

[![八千岁为春，从大椿的树根穿过朝菌、夏蝉与人间灯火，再回到树冠](docs/frames.jpg)](https://raw.githubusercontent.com/Aminark/vibe-short-video/main/docs/spring.mp4)

> **你活了八十年，这棵树的春天才过了百分之一。**
> 《八千岁为春》改编自《庄子·逍遥游》。四张原创生成插画铺在有深度的网格上，镜头穿过云雾，把一百段人生连成一圈。 [分镜源码](examples/spring/film.json) · [原文与改编](examples/spring/sources.md) · [插画提示词](examples/spring/art/prompts.md)

A local-first AI short video generator and Agent Skill for narrated explainers. Sync footage, animated scenes and highlighted captions to Mandarin speech. Both examples include their voice tracks.

## 你可以拿它做什么

| 想做的片子 | 从哪里开始 | 能改的部分 |
| --- | --- | --- |
| 抖音 Vibe 知识大赏风格的有声短片（国风） | [八千岁为春](examples/spring) | 山水插画、连续运镜、雨丝、天灯、旁白与题字 |
| 天文宇宙科普穿梭短片（纯 JSON 驱动） | [一粒光子的十万年](examples/photon) | 无需改 Python，在 `film.json` 写 `worlds/counter/finale` 即可出 3D 运镜 |
| 实拍素材加讲解 | [两句话试剪](examples/first/film.json) | 本地照片、视频、录音、素材起点、重音切镜 |
| 把一个原理演给人看（纯 CPU） | [车轮为什么会倒转](examples/wheel) | [拆解相邻帧的角度和旋转错觉](examples/wheel/sources.md) |

### 新样片：《一粒光子的十万年》

> **你此刻脸上照到的阳光，早在十万年前就已经出发了。**
> 从太阳核心等离子体迷宫一路冲破日冕、穿越 1.5 亿公里深空，最后落进清晨的雨窗与茶杯。[分镜源码](examples/photon/film.json) · [物理依据](examples/photon/sources.md) · [插画提示词](examples/photon/art/prompts.md)

![一粒光子的十万年五联分镜](docs/photon-frames.jpg)

```shell
python snapcut.py examples/photon/film.json --kit
python tools/new.py work/my-topic --title "我的新短片" --style silk
```

**一句话能不能出片？** 有 Agent 时，可以让它研究选题、写分镜、编排素材，再调用本地工具。命令行直接读取写好的分镜和分句音频。新题材需要准备相应画面，或让 Agent 编写动画。两条完整样片都能直接渲染，无需模型、API Key 或浏览器。

## 先跑一条

准备 Python 3.10+ 和带 libx264 的 FFmpeg，确保命令行能找到 `ffmpeg`、`ffprobe`。下面的命令适用于 Windows PowerShell 和常见终端，已在 Windows、Python 3.12 上实测。建议在虚拟环境里安装。

```shell
git clone https://github.com/Aminark/vibe-short-video.git
cd vibe-short-video
python -m pip install -r requirements.txt
python snapcut.py --kit
```

打开 **`build/spring/film.mp4`**。同一目录下还有保留旁白与音效的 `no-music.mp4`、9:16 和 3:4 封面、字幕 SRT、分镜拼图、逐句时间表和发布文案。

- **字体**　默认尝试本机中文字体。运行 `python tools/font.py` 可下载与样片相同的 Noto Serif SC 和 Noto Sans SC 字体。下载只需一次。
- **显卡**　默认国风样片需要 OpenGL 3.3 上下文。无法创建时，先用 `python snapcut.py examples/first/film.json` 跑本地素材版，或用 `python snapcut.py examples/wheel/film.json --kit` 跑车轮版，两者均可用 CPU 渲染。
- **只看开场**　运行 `python snapcut.py --pilot 6`，会保留完整分句。只看分镜可用 `python snapcut.py --sheet`。
- **检查成片**　运行 `python tools/check.py build/spring --bpm 90`，检查音视频时长、黑帧、近似定格和计划切点。更换节奏时用对应的 BPM。

## 把这段话发给 Codex 或 Claude Code

在克隆好的项目目录里打开 Agent，复制下面这段就能开始。希望长期使用时，可把整个仓库放进工具的 skills 目录，目录名用 `vibe-short-video`。

```text
请读取 SKILL.md，用《八千岁为春》的方法做一条 35 秒有声科普。
题目是“为什么月亮总跟着我走”。我有一段车窗外的夜景，放在 work/moon/。
让路灯、远山和月亮在同一个镜头里呈现不同的相对速度。
先核对视差原理，用两句旁白给我试片。读到“月亮”时，把画面切到远景。
```

没有 AI 编程工具也能用。打开 [最小分镜](examples/first/film.json)，把 `media` 换成自己的素材。在 `key_at` 指定的瞬间，字幕中的 `key` 会变色，画面换成 `insert`。改过旁白后，可以手填时间，也可以用 [SenseVoice 自动找词](docs/voice.md)。未标时的关键词按字数比例估时。

## 为什么能卡到同一句话

1. **先听旁白。** FFmpeg 解码每句录音，裁去首尾静音，保留句中停顿。分镜长度向上取到下一个半拍，避免切掉尾音。
2. **再定重音。** 配乐节拍控制句子交接。关键词按语音时间触发，允许在两拍之间切素材。
3. **最后合成。** Python 和 GLSL 生成画面，程序合成配乐与音效。说话时压低音乐，FFmpeg 输出 H.264 / AAC，1080 × 1920，30 fps。

## 一起做下一期

有想亲眼看懂的知识点？[提一个选题](https://github.com/Aminark/vibe-short-video/issues/new?template=topic.md)。也欢迎提交包含脚本、可复现素材和预览的镜头。提交前运行 `python -m unittest discover -s tests`，并注明新增素材的来源和许可。

这个项目参考了 [vibe-knowledge-film](https://github.com/HeyChengC/vibe-knowledge-film) 的动画讲解、[vibe-zhishi](https://github.com/gnipbao/vibe-zhishi) 的试片和发布流程、[chengfeng-videocut-skills](https://github.com/Agentchengfeng/chengfeng-videocut-skills) 的剪辑工作流。与抖音、小红书及以上项目无官方合作关系。

[MIT 开源许可](LICENSE) · [示例素材与第三方依赖](docs/credits.md)
