# 雨夜追车，哪辆更快？ · 动手验证

把屏幕速度加倍到每秒 1200 像素，曝光时间改成 0.025 秒，和原来的短曝光亮线比较。

先写下预测，再在本目录运行。实验只用 Python 标准库。

~~~sh
python lab.py --help
python lab.py 1200 0.025
~~~

<details>
<summary>对照实际运行结果</summary>

~~~text
30 像素
~~~

</details>

## 检查边界条件

打开 [测试用例](test_lab.py)，找出每个输入对应的假设。换一个参数，在运行程序前写出期望值。计算模型和适用范围见[来源说明](sources.md)。

~~~sh
python -m unittest discover -s . -p test_lab.py -v
~~~
