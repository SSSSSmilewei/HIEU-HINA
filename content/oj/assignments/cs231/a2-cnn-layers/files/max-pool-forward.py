#!/usr/bin/env python3
"""作业 2 第 2 题：最大池化前向传播。

补全 max_pool_forward；main 已把输入解析、输出格式写好。
判题按 1e-4 容差比较浮点数（参考输出为 4 位小数）。
"""
import sys


def max_pool_forward(img, size, stride):
    """img: H×W 列表的列表；size: 窗口边长 F；stride: 步长 S。

    返回 H'×W' 的池化结果（列表的列表）。
    """
    # TODO: 你的实现
    return []


def main():
    toks = sys.stdin.read().split()
    it = iter(toks)
    h, w, f, s = (int(next(it)) for _ in range(4))
    img = [[float(next(it)) for _ in range(w)] for _ in range(h)]
    out = max_pool_forward(img, f, s)
    for row in out:
        print(" ".join("%.4f" % v for v in row))


if __name__ == "__main__":
    main()
