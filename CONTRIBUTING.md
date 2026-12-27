# 一起做一条能被复现的短片

先挑一条[样片](https://aminark.github.io/vibe-short-video/watch/)，或[提一个值得拍的问题](https://github.com/Aminark/vibe-short-video/issues/new?template=topic.md)。选题描述里写出你想让观众猜什么，以及用哪个镜头让他们改口。也可以只修正一句台词、一个读音或一条字幕。

## 从观众看到的结果开始

《雨夜追车》把两条长度不同的光轨放在一起。观众可以先猜车速，再固定车速调快门。给自己的片子也设计一次能复算的对照，在 sources.md 列出资料、单位、近似条件和素材许可。图解或示意数据请明确标注。

- 每句旁白对应一个镜头。先在手机上看开头三秒，关掉声音，再看能否读懂冲突。
- 用自己的画面、录音和可再分发素材。注明合成旁白或生成画面。勿提交密钥、模型、私人录音和缓存。
- 给计算实验保留一个可以直接运行的命令和对应结果。双语字幕的时间以旁白剪辑点为准。
- 提交问题时附系统、Python 与 FFmpeg 版本、最小复现命令和去除隐私后的报错。[渲染反馈表](https://github.com/Aminark/vibe-short-video/issues/new?template=render.yml)

## 本机复核

在仓库根目录运行。站点输出目录应为空，避免让已撤下的作品重新出现。

~~~sh
python -m unittest discover -s tests
python -m unittest discover -s examples/shutter -p test_lab.py
python snapcut.py examples/shutter/film.json --sheet
python tools/site.py --out build/site-test
~~~

提交 PR 时给出修改前后的同一秒画面、运行命令和未验证的环境。自定义 art.py 会执行 Python 代码，请先阅读来源。
