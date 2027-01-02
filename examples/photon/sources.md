# 一粒光子的十万年

[影片](film.json)里有两只钟。第一只钟跟着能量在太阳内部向外传。第二只钟从可见表面附近开始计时，记录阳光穿越太空的时间。「一粒光子」是讲故事的视角，一次吸收再发射就可能换掉携带能量的光子。

## 逐镜核对

| 镜头 | 观看线索 | 依据 |
| --- | --- | --- |
| 1–3 | 开场先猜哪只钟在计时。两段旅程的能量来自太阳核心的核聚变。 | [NASA · Sun Facts，Structure](https://science.nasa.gov/sun/facts/) |
| 4–5 | 在辐射层，光子的传播方向可能因散射而改变。吸收和再发射也能把能量交给新光子。 | [内华达大学拉斯维加斯分校的随机游走图解](https://www.physics.unlv.edu/~jeffery/astro/star/photon_escape.html) |
| 6–7 | 大量这样的小步让能量缓慢地向外扩散。[NASA 的估计](https://science.nasa.gov/reference/the-heliopedia/)在十几万年量级。 | [《Astrophysics in a Nutshell》第三章，式 3.46 及脚注 4](https://assets.press.princeton.edu/chapters/s3-10772.pdf#page=9)还展示了不同简化假设怎样影响估算。 |
| 8–9 | 再往外，热等离子体上升，把能量带向光球层。片中称它为「热气体」，光球就是我们看见的太阳表面。 | [NASA · Sun Facts，Surface](https://science.nasa.gov/sun/facts/) |
| 10–11 | 取日地平均距离约 1 个天文单位，算出八分多钟。 | [NASA JPL · 天文单位](https://ssd.jpl.nasa.gov/glossary/au.html)和[光速与光行时间](https://ssd.jpl.nasa.gov/astro_par.html) |
| 12–13 | 清晨的茶杯接住最后一棒。 | [迷宫、日面、太空和晨窗](art/prompts.md)都是插画，光线和行星位置服务于叙事。 |

## 两项可以在纸上验证的计算

**为什么四处乱走很慢？** 假设每步长度都是 1，方向独立、等概率朝左或朝右。两步后，共有左左、左右、右左、右右四种等概率结果，位置分别是 −2、0、0、2。走了两步竟有一半机会回到起点。走 N 步后，位移的均方根是 √N，所以典型净距离要增加十倍，步数就要增加到约一百倍。这个玩具模型解释了绕路的代价。太阳内部的密度和平均自由程随深度改变，片名只取量级。

**为什么太空这一程反而很快？** 按日地中心间的典型距离，149,597,870.7 千米 ÷ 299,792.458 千米每秒 ≈ 499 秒，约 8 分 19 秒。台词取整到十秒。地球轨道偏心、从太阳光球而非日心出发等因素都会改变具体秒数。

## 复现

在仓库根目录运行。示例已附 [Kokoro 普通话录音](../../docs/voice.md)，参数为 `--sid 71 --speed 1.25`，关键词用 SenseVoice INT8 定位。

```sh
python snapcut.py examples/photon/film.json --kit
python tools/check.py build/photon --bpm 90
```
