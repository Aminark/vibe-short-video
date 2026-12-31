# 出片前先检查环境和分镜

在仓库根目录执行，使用和 `snapcut.py` 相同的 Python 解释器。检查只读取本机状态，不会安装依赖、下载字体或改动文件。

```shell
python tools/doctor.py
python tools/doctor.py --silk
```

第一条检查 CPU 路线。它列出 Python 与依赖版本，尝试用渲染器实际选中的字幕和题字字体画出「日」「月」，并确认 FFmpeg 列出了 `libx264`、ffprobe 能启动。第二条会额外创建独立 OpenGL 上下文，失败后和渲染器一样尝试 EGL。做 `spring`、`photon` 和 `abyss` 样片时用第二条。

| 出错项 | 处理办法 |
| --- | --- |
| Python 或依赖 | 使用 Python 3.10+，在当前虚拟环境运行 `python -m pip install -r requirements.txt` |
| font 或 song | 运行 `python tools/font.py` 下载字体，或设置 `SNAPCUT_FONT` 指向本机可读的中文字体。若设置过错误的路径，先修正它 |
| ffmpeg 或 ffprobe | 安装带有 libx264 的 FFmpeg，将含两个程序的目录加入 PATH，重新打开终端 |
| OpenGL | 更新显卡驱动，无显示器的 Linux 服务器可检查 Mesa 和 EGL。想先体验 CPU 路线，试试 `python snapcut.py examples/first/film.json --sheet` |

即使尚未安装依赖，也能运行检查并一次看到多个问题。检查通过返回 0，出现错误返回 1。字体抽查不能保证所有生僻词都能显示，最终请看 `sheet.jpg`。

## 一次定位多镜错误

```shell
python tools/doctor.py examples/first/film.json
python tools/doctor.py examples/photon/film.json --silk
```

传入分镜时默认只检查项目，加 `--silk` 会同时检查本机环境和 OpenGL。镜号从 1 开始，和 `voice/01.wav` 的编号一致。

例如把第一镜的 `key` 改成字幕里没有的词，并把第二镜的 `offset` 写成 `-1`，一次就能看到两处提示。

```text
[error] 第 1 镜 key  重点词需原样出现在 text 中
[error] 第 2 镜 offset  需要非负、有限的秒数
```

常见问题还包括节拍超出范围、字幕超过 18 字、插入素材没有重点词、自定义场景缺少绘制脚本。CPU 项目没有主素材时，默认使用 `card` 字卡，其他场景名需要项目自己的 `art.py`。检查过程不导入项目的 `art.py`，实际渲染会执行这个文件，使用他人模板前请先阅读代码。
