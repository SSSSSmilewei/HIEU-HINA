#!/usr/bin/env python3
"""作业 2 第 1 题：二维卷积层前向传播。

补全 conv_forward；main 已把输入解析、输出格式写好。
判题按 1e-4 容差比较浮点数（参考输出为 4 位小数）。
"""
import sys


def conv_forward(img, kernel, bias, pad, stride):
    """img: H×W 列表的列表；kernel: F×F；bias: 浮点数。

    返回 H'×W' 的输出矩阵（列表的列表）。
    """
    # TODO: 你的实现
    return []


def main():
    toks = sys.stdin.read().split()
    it = iter(toks)
    h, w, f, p, s = (int(next(it)) for _ in range(5))
    img = [[float(next(it)) for _ in range(w)] for _ in range(h)]
    kernel = [[float(next(it)) for _ in range(f)] for _ in range(f)]
    bias = float(next(it))
    out = conv_forward(img, kernel, bias, p, s)
    for row in out:
        print(" ".join("%.4f" % v for v in row))


if __name__ == "__main__":
    main()
