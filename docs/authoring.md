# 从选题到录音

## 新建一个空白工程

在仓库根目录运行下列命令。新建工程只需要 Python 3.10+。

```shell
python tools/new.py work/window --style drive --title "为什么月亮跟着车走"
```

打开 `work/window/film.json`，把模板里的 `text`（屏幕字幕）、`say`（朗读稿）、`key`（重读词）换成自己的内容。把第一句录音放在 `work/window/voice/01.wav`，第二句放在 `02.wav`。把核对过的知识点和出处记到 `sources.md`。

默认的 `--style silk` 还会创建插画目录，需要补上 `art/01.jpg`、`02.jpg` 和 `03.jpg`。想先用纯 CPU 做大字卡或剪本地素材，可选上例的 `--style drive`。准备好素材后按[分镜教程](storyboard.md)预览。

标题可以含引号、反斜线和花括号，只要是单行文字。已有 `film.json` 时命令默认停止。**`--force` 会替换整份分镜**，保留既有的 `sources.md`、录音和插画。改版前先备份分镜，旧录音的顺序也要重新核对。
