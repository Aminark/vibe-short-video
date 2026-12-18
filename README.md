<div align="center">

# 🎬 Vibe Short Video · 有声知识短片 Agent Skill

**让旁白指挥镜头。** 给 Claude Code / Codex 一个选题或几张图，一键生成抖音、小红书「Vibe 知识大赏」风格的 9:16 有声科普短片。

**免浏览器 · 免云端 API · 离线中文配音 · 重音高亮字幕 · 3D 浮雕穿梭运镜 · 双比例封面与无配乐版一键出片**

<p>
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-MIT-2ea043?style=flat-square" alt="MIT License"></a>
  <img src="https://img.shields.io/badge/Python-3.10%2B-3776AB?style=flat-square" alt="Python 3.10+">
  <img src="https://img.shields.io/badge/Agents-Claude%20Code%20%C2%B7%20Codex%20%C2%B7%20Cursor-1f2937?style=flat-square" alt="AI Agents">
  <img src="https://img.shields.io/badge/Demos-4%20Built--in%20Films-d97706?style=flat-square" alt="4 Built-in Demos">
  <a href="README.en.md"><img src="https://img.shields.io/badge/Docs-English-0969da?style=flat-square" alt="English README"></a>
</p>

<p>
  <a href="#四种画风实时预览">四种画风预览</a> ·
  <a href="#30-秒跑出第一条视频">30 秒上手</a> ·
  <a href="#安装为-ai-agent-skill">安装 Skill</a> ·
  <a href="#零代码定制新题材">零代码换题材</a> ·
  <a href="#为什么选择-vibe-short-video">核心特性</a> ·
  <a href="docs/storyboard.md">分镜教程</a> ·
  <a href="docs/voice.md">离线配音与对齐</a> ·
  <a href="README.en.md">English</a>
</p>

</div>

---

## 四种画风实时预览

仓库内置 **4 条完整可复现样片**（均自带分句中文旁白，克隆即可直接渲染，**无需下载模型、无需 API Key、无需 Chrome/Playwright**）：

| 国风工笔 · [《八千岁为春》](examples/spring) | 宇宙暗金 · [《一粒光子的十万年》](examples/photon) | 深海荧光 · [《潜入马里亚纳海沟》](examples/abyss) | 复古剪纸 · [《车轮为什么会倒转》](examples/wheel) |
| :---: | :---: | :---: | :---: |
| ![八千岁为春动图预览](docs/spring.gif) | ![一粒光子的十万年动图预览](docs/photon.gif) | ![潜入马里亚纳海沟动图预览](docs/abyss.gif) | ![车轮为什么会倒转动图预览](docs/wheel.gif) |
| 3D 浮雕穿梭 · 雨丝天灯 · 古琴配乐 | **纯 JSON 驱动** · 琥珀星尘 · 晨光雨窗 | **纯 JSON 驱动** · 深海荧光 · 万米水压 | **纯 CPU 矢量渲染** · 无需显卡 · 电钢卡点 |
| [▶ 有声成片 MP4](https://raw.githubusercontent.com/Aminark/vibe-short-video/main/docs/spring.mp4) · [源码](examples/spring/film.json) | [物理依据](examples/photon/sources.md) · [源码](examples/photon/film.json) | [海洋依据](examples/abyss/sources.md) · [源码](examples/abyss/film.json) | [原理拆解](examples/wheel/sources.md) · [源码](examples/wheel/film.json) |

<details>
<summary><b>展开查看高清五联分镜长图（《八千岁为春》 / 《一粒光子的十万年》 / 《潜入马里亚纳海沟》）</b></summary>

#### 1. 《八千岁为春》（《庄子·逍遥游》国风改编）
[![八千岁为春五联分镜](docs/frames.jpg)](https://raw.githubusercontent.com/Aminark/vibe-short-video/main/docs/spring.mp4)

#### 2. 《一粒光子的十万年》（太阳辐射层随机游走 · 零 Python 改动）
![一粒光子的十万年五联分镜](docs/photon-frames.jpg)

#### 3. 《潜入马里亚纳海沟》（10,984 米深海垂直下潜 · 蓝绿荧光微粒）
![潜入马里亚纳海沟五联分镜](docs/abyss-frames.jpg)

</details>

---

## 为什么选择 Vibe Short Video？

| 痛点 | 传统脚本 / 浏览器渲染方案 | Vibe Short Video |
| :--- | :--- | :--- |
| **渲染依赖** | 需要重型无头浏览器 + Node/Remotion 工程 | 纯 Python + FFmpeg，OpenGL / CPU 双引擎直出 H.264 |
| **画风复用** | 换个题材就要重写整套前端动效代码 | `film.json` 直接配置 `worlds / motes / counter / finale`，换 4 张图即出 3D 穿梭大片 |
| **字幕与卡点** | 字幕与语音脱节、音乐盖过人声 | **先听旁白再排半拍网格**，SenseVoice 毫秒级对齐关键词重音，说话自动压低 BGM |
| **实拍混剪** | 只能做纯动画或只能剪实拍 | 原生支持本地照片/视频 `media`，读到关键词瞬间自动 `insert` 切镜 |
| **发布交付** | 只导出一个裸视频，封面文案还得另做 | `--kit` 一次输出 `film.mp4`、`no-music.mp4`（方便换平台热门音乐）、9:16/3:4 封面、SRT 字幕、分镜拼图和发布文案 |
| **质量验收** | 肉眼排查黑帧、音画不同步 | 内置 `tools/check.py` 自动全帧解码验收：检查帧数、黑帧、定格、音轨峰值与切点偏差 |

---

## 安装为 AI Agent Skill

支持 **Claude Code、Codex、Cursor、OpenClaw** 等兼容 `SKILL.md` 规范的 AI 编程 Agent：

```shell
# 方式一：通过 skills CLI 一行安装（推荐）
npx skills add Aminark/vibe-short-video

# 方式二：直接克隆到 Claude Code / Codex 全局 Skills 目录
git clone https://github.com/Aminark/vibe-short-video.git ~/.claude/skills/vibe-short-video
# Codex 用户可克隆到 ~/.codex/skills/vibe-short-video
```

装好后，直接把下面这段提示词发给 Agent：

```text
请读取 SKILL.md，用 vibe-short-video 做一条 35 秒有声科普短片。
题目是“为什么月亮总跟着我走”。
先核对视差原理并写好 sources.md，用 tools/new.py 建工程，先给我 6 秒试片（--pilot 6）和分镜拼图，确认后再出完整发布包（--kit）。
```

---

## 30 秒跑出第一条视频

环境只需 **Python 3.10+** 和带 `libx264` 的 **FFmpeg / ffprobe**（Windows / macOS / Linux 均可，建议虚拟环境）：

```shell
git clone https://github.com/Aminark/vibe-short-video.git
cd vibe-short-video
python -m pip install -r requirements.txt

# 1) 渲染默认国风样片《八千岁为春》（带封面、无配乐版、SRT 字幕、发布文案）
python snapcut.py --kit

# 2) 渲染宇宙科普样片《一粒光子的十万年》
python snapcut.py examples/photon/film.json --kit

# 3) 渲染深海探索样片《潜入马里亚纳海沟》
python snapcut.py examples/abyss/film.json --kit

# 4) 无显卡 / 纯 CPU 环境？直接渲染复古剪纸样片《车轮为什么会倒转》或两镜实拍示例
python snapcut.py examples/wheel/film.json --kit
python snapcut.py examples/first/film.json
```

打开 **`build/<项目名>/film.mp4`** 即可观看成片，同目录还会生成：
- `no-music.mp4` — 保留旁白与转场音效的无配乐版（上传抖音/小红书时直接配平台热歌）
- `cover-9x16.jpg` & `cover-3x4.jpg` — 抖音竖屏与小红书 3:4 双比例高对比封面
- `captions.srt`、`cuts.json`、`sheet.jpg`、`publish.txt` — 外挂字幕、帧级切点表、分镜拼图与发布文案

> **小贴士**
> - **同款字体**：运行 `python tools/font.py` 自动下载开源思源宋体与思源黑体（只需一次）。
> - **先看开头 6 秒**：追加 `--pilot 6` 仅渲染前 6 秒并保留完整分句；追加 `--sheet` 秒出分镜拼图。
> - **自动体检**：运行 `python tools/check.py build/photon --bpm 90` 核对音画时长、0 黑帧与节拍精度。

---

## 零代码定制新题材

用内置脚手架 1 秒创建新项目（支持 `silk` 3D 穿梭风 / `drive` 纯 CPU 实拍卡点风）：

```shell
python tools/new.py work/moon --title "为什么月亮总跟着我走" --style silk
```

只需在 `work/moon/film.json` 里填写 `worlds`（场景图、运镜预设、浮雕形态、章节竖字、雨丝/天灯天气）、`motes`（`gold`/`amber`/`cyan`/`white`）、`counter`（100 点动态计数环）和 `finale`（收尾金字题匾），**无需修改任何 Python 代码**即可渲染全新 3D 短片。

- 详细字段与本地素材混剪写法见 [**分镜与实拍剪辑指南**](docs/storyboard.md)
- 需要离线合成中文配音（Kokoro v1.1 zh）与自动校准关键词时间（SenseVoice INT8），见 [**离线配音与对齐教程**](docs/voice.md)

---

## 工作原理

1. **先听旁白**：FFmpeg 解码每句录音，自动裁去首尾静音并保留句中呼吸停顿；镜头长度向上对齐到半拍网格，绝不截断尾音。
2. **再锁重音**：音乐节拍控制句子交接，关键词时间戳（`key_at`）精确控制高亮变色与 `insert` 切镜，允许在两拍之间丝滑切换画面。
3. **最后合成**：ModernGL + GLSL（或纯 CPU Pillow/aggdraw）逐帧渲染 1080×1920 30fps 画面，程序合成五声调式/电钢配乐与转场音效，人声响起自动闪避音乐，经 FFmpeg 编码输出 BT.709 H.264 / AAC。

---

## 一起做下一期 & Star 支持

如果这个项目帮到了你，欢迎点一个 **Star ⭐** 让更多人看到！

- 有想亲眼看懂的硬核知识点？欢迎 [**提一个选题 Issue**](https://github.com/Aminark/vibe-short-video/issues/new?template=topic.md)
- 欢迎 PR 提交新的科普案例、视觉运镜或动画模块（提交前请运行 `python -m unittest discover -s tests`）

本项目受 [vibe-knowledge-film](https://github.com/HeyChengC/vibe-knowledge-film) 的知识动画思路、[vibe-zhishi](https://github.com/gnipbao/vibe-zhishi) 的试片与发布流程及 [chengfeng-videocut-skills](https://github.com/Agentchengfeng/chengfeng-videocut-skills) 的剪辑工作流启发，与抖音、小红书及以上项目无官方合作关系。

[MIT 开源许可](LICENSE) · [示例素材来源与第三方依赖](docs/credits.md) · [English Documentation](README.en.md)
