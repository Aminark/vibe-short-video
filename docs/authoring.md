# 从选题到录音

## 先改一条能播放的样片

在仓库根目录运行下列命令。按[分镜教程](storyboard.md)装好渲染依赖后，可以直接看修改前后的区别。

```shell
python tools/new.py work/edit --from-example first
python snapcut.py work/edit/film.json --out build/before
```

打开 `work/edit/film.json`，把第二镜的 `key_at` 从 `2.28` 调成 `0.5`，再运行下列命令。对比两条片里古树出现的时刻，听听哪次切换更贴合「百分之一」。

```shell
python snapcut.py work/edit/film.json --out build/after
```

可用 `python tools/new.py --help` 查看当前仓库所有可选样片。以下是几种常见用法。

| 样片 | 适合试改 |
| --- | --- |
| `first` | 两句带配音的大字卡和插入镜头。复制时会把引用的古树素材放进新目录 |
| `spring` | 默认运镜，替换 `art/` 下的 PNG 插画 |
| `photon`、`abyss` | 在 `worlds` 里调整场景，试试交换 `motes` 的配色 |

复制命令只接受尚不存在的目录，不能叠加 `--force`、`--title` 或 `--style`。副本带上所需的录音、画面、原样片的来源说明和许可。可以把整个副本移到仓库外，再从仓库根目录运行 `snapcut.py` 并传入分镜的完整路径。原样片的复现说明仍以原工程为例。

## 新建一个空白工程

在仓库根目录运行下列命令。新建工程只需要 Python 3.10+。

```shell
python tools/new.py work/window --style drive --title "为什么月亮跟着车走"
```

打开 `work/window/film.json`，把模板里的 `text`（屏幕字幕）、`say`（朗读稿）、`key`（重读词）换成自己的内容。把第一句录音放在 `work/window/voice/01.wav`，第二句放在 `02.wav`。把核对过的知识点和出处记到 `sources.md`。

默认的 `--style silk` 还会创建插画目录，需要补上 `art/01.jpg`、`02.jpg` 和 `03.jpg`。想先用纯 CPU 做大字卡或剪本地素材，可选上例的 `--style drive`。准备好素材后按[分镜教程](storyboard.md)预览。

标题可以含引号、反斜线和花括号，只要是单行文字。已有 `film.json` 时命令默认停止。**`--force` 会替换整份分镜**，保留既有的 `sources.md`、录音和插画。改版前先备份分镜，旧录音的顺序也要重新核对。
