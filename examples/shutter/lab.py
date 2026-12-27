"""雨夜追车，哪辆更快？"""

import argparse
import math


def measure(a, b):
    if not all(math.isfinite(n) and n >= 0 for n in (a, b)):
        raise ValueError("参数需要非负有限数")
    return a * b


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("a", type=float, nargs="?", default=600, help="像素每秒")
    p.add_argument("b", type=float, nargs="?", default=0.5, help="曝光秒数")
    args = p.parse_args()
    try:
        print(f"{measure(args.a,args.b):.6g} 像素")
    except ValueError as error:
        p.error(str(error))
