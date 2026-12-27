# 雨夜追车，哪辆更快？

[▶ 播放与试验](https://aminark.github.io/vibe-short-video/watch/shutter/) · [下载工程](https://aminark.github.io/vibe-short-video/watch/shutter/shutter.zip) · [English](guide.en.md)

同一条雨街，两道相差十倍的尾灯光轨。把监控定格，量出尾灯移动的距离。你能仅凭一张照片判断车速吗？

## 看完能回答吗？

亮点每秒横移 600 像素。快门从半秒改为四分之一秒，几何拖影多长？

- 75 像素
- 300 像素
- 150 像素

<details>
<summary>揭晓答案</summary>

**150 像素**　匀速运动的位移等于速度乘以曝光时间。600 × 0.25 = 150 像素。不要把播放器每秒显示的帧数当作曝光秒数。

</details>

[改一组参数复算](workshop.md) · [核对资料与模型假设](sources.md)

## 拆开镜头

| 秒 | 旁白 | 画面重音 |
| ---: | --- | --- |
| 0.00 | 光轨长十倍，车就快十倍吗 | 十倍 |
| 4.03 | 盯住这盏尾灯 | 尾灯 |
| 5.77 | 一秒，它横穿六百个像素 | 六百 |
| 8.37 | 快门开多久，就记下多长的路 | 快门 |
| 12.70 | 开半秒，拖出三百个像素 | 半秒 |
| 15.57 | 只开二十分之一秒，就剩三十 | 三十 |
| 19.90 | 其实是同一辆车，速度从没变 | 同一辆 |

把 art.py 里第 5、6 镜的 duration 和最后一镜的两组曝光同步改成 0.25 和 0.125 秒，调整秒数标签与台词。把片尾的分屏对照剪到开场，看看观众会不会改口。

按[安装指南](https://github.com/Aminark/vibe-short-video#readme)准备运行环境。检查 [art.py](art.py) 后从仓库根目录运行。

~~~sh
python snapcut.py examples/shutter/film.json --sheet
python snapcut.py examples/shutter/film.json --kit
~~~
