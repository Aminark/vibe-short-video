# 潜入马里亚纳海沟

如果用珠峰的海拔当尺子，海沟底还在尺子下面多远？[这 13 镜](film.json)里，水母、热液喷口和挑战者深渊是三处海洋场景，剪辑把它们串成了一次想象中的下潜。

## 用两把尺子核对开头和结尾

- **第 1、2、9 镜 · 深度。** [NOAA 给出的挑战者深渊水深](https://oceanservice.noaa.gov/facts/oceandepth.html)约为 10,935 米。减去[珠峰海拔 8,848.86 米](https://zrzyj.bozhou.gov.cn/News/show/689278.html)，相差约 2,086 米。比较的是相对海平面的两个长度。珠峰从山脚到山顶的高度取决于山脚位置。
- **第 10、11 镜 · 压力。** 按 [NOAA 的估算](https://oceanservice.noaa.gov/facts/pressure.html)，水深每增加 10.06 米，压力约增加一个标准大气压。10,935 ÷ 10.06 ≈ 1,087，口播取约 1,100。取一平方厘米的单面，作用力约为 1,100 × 101,325 × 0.0001 ≈ 11,100 牛，和约 1.1 吨物体在地面的重量相当。水压来自各个方向，物体两侧的压力差才决定净受力。

为什么只报到「约 1.1 万米」？[Gardner 等人的多波束测深](https://scholars.unh.edu/ccom/1142/)曾得到 10,984 ± 25 米。[后来的潜器测线研究](https://repository.library.noaa.gov/view/noaa/33477/noaa_33477_DS1.pdf)给出 10,935 ± 6 米，两处均为 95% 置信区间。测量方法和位置有差别，两套结果都支持开头的「还差两千多米」。

## 追踪光、黑烟和生命

| 镜头 | 画面背后的机制 | 依据 |
| --- | --- | --- |
| 3–4 | 200 米以下通常只剩极少的阳光，到约 1,000 米以下进入无光层。具体深度随水体改变。 | [NOAA 海洋光照分层](https://oceanservice.noaa.gov/facts/light_travel.html) |
| 5–6 | 有些冠水母能闪蓝光。生物发光的能量来自化学反应，荧光则需要外来的光激发。 | [MBARI 冠水母观察](https://www.mbari.org/animal/deep-sea-crown-jelly/) · [NOAA 三种发光机制](https://oceanexplorer.noaa.gov/ocean-fact/living-light/) |
| 7–8 | 高温热液和冷海水混合后析出金属硫化物，成群的小颗粒让水看起来像在冒黑烟。 | [NOAA 太平洋海洋环境实验室](https://www.pmel.noaa.gov/eoi/nemo/explorer/concepts/hydrothermal.html) |
| 12–13 | 研究人员在挑战者深渊约 10,900 米处采集到端足类动物 *Hirondellea gigas*。论文图 1 可以看到实物。 | [JAMSTEC 考察记录](https://www.jamstec.go.jp/e/about/press_release/archive/2012/20120816.pdf) · [Kobayashi 等，2012](https://doi.org/10.1371/journal.pone.0042727) |

[插画](art/prompts.md)用光色区分场景。水母旁的乌贼剪影、深渊里的鱼形和潜器灯光是艺术想象。这里关于发光的说法只指部分水母，万米深处的采样记录指端足类。片中圆环的光点用来显示进度。

## 复现

在仓库根目录运行，示例已附分句录音。重配时使用 [Kokoro 普通话音色](../../docs/voice.md) `--sid 3 --speed 1.18`，用 SenseVoice INT8 对齐关键词。

```sh
python snapcut.py examples/abyss/film.json --kit
python tools/check.py build/abyss --bpm 90
```
