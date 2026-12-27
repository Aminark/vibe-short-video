# The light trail trap

[Watch with English subtitles](https://aminark.github.io/vibe-short-video/watch/shutter/) · [Source notes](sources.md) · [Download project](https://aminark.github.io/vibe-short-video/watch/shutter/shutter.zip)

Freeze the camera and let one point travel at a constant speed across the sensor. Compare two exposures. A light moving at 600 pixels per second during a 0.05 second exposure travels just as far as a light moving twice as fast over half the exposure time. The trail alone cannot tell you the speed unless the exposure time is known. For the exercise, measure the distance between the centers at the start and end of the trail. Ignore the drawn halo, which makes the visible mark look longer.

Run this from the directory containing lab.py. No packages are required for the calculation.

~~~sh
python lab.py 1200 0.025
~~~

~~~text
30 像素
~~~

## Shot list

| Seconds | Mandarin | English |
| ---: | --- | --- |
| 0.00 | 光轨长十倍，车就快十倍吗 | Ten times the trail. Ten times the speed? |
| 4.03 | 盯住这盏尾灯 | Keep an eye on this tail light. |
| 5.77 | 一秒，它横穿六百个像素 | It travels 600 pixels in one second. |
| 8.37 | 快门开多久，就记下多长的路 | The shutter records the path while open. |
| 12.70 | 开半秒，拖出三百个像素 | Half a second leaves a 300 px trail. |
| 15.57 | 只开二十分之一秒，就剩三十 | At 1/20 second, only 30 pixels remain. |
| 19.90 | 其实是同一辆车，速度从没变 | Same car. Same speed. Different shutter. |

Times are relative to the first frame. The Mandarin voice is synthesized with Kokoro. For the renderer, see the [installation guide](https://github.com/Aminark/vibe-short-video/blob/main/README.en.md).
