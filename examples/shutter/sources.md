# 雨夜追车，哪辆更快？

[Blender 运动模糊手册](https://docs.blender.org/manual/en/4.3/render/cycles/render_settings/motion_blur.html)解释了快门时间如何改变运动在一帧里的累积。这里固定相机，让亮点在成像平面上以恒定速度横穿。几何位移 = 屏幕速度 × 曝光时间。

如果光点中心每秒移动 600 像素，曝光 0.5 秒和 0.05 秒时，起终点距离分别为 300 和 30 像素。画面为示意，额外光晕不计入长度。车在成像平面的速度为教学设定。像素长度以宽 1080 像素的原始工程为准。街景与追拍是叙事镜头，测量段固定机位，只模拟尾灯光轨，不模拟整个场景的真实曝光量。两个曝光都用慢放展示，和播放器的帧间隔无关。

## 自己算一次

在仓库根目录运行下列两组参数。先猜输出，再看计算结果。

~~~sh
python examples/shutter/lab.py 600 0.5
python examples/shutter/lab.py 600 0.05
~~~

这段动画由本项目用 Pillow 和 NumPy 绘制。普通话为 Kokoro v1.1 合成，音色和语速见成片工程的 film.json。
