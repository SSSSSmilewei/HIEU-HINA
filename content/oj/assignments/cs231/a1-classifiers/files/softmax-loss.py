#!/usr/bin/env python3
"""作业 1 第 2 题：Softmax 损失与解析梯度。

补全 softmax_loss；main 已把输入解析、输出格式写好。
判题按 1e-4 容差比较浮点数（参考输出为 4 位小数）。
"""
import math
import sys


def softmax_loss(x, w, y):
    """x: N×D；w: D×C；y: 长度 N 的标签列表。

    返回 (loss, dW)：交叉熵损失与 D×C 的解析梯度。
    记得给每个得分行减去最大值再 exp，防止溢出。
    """
    # TODO: 你的实现
    return 0.0, [[0.0] * len(w[0]) for _ in w]


def main():
    toks = sys.stdin.read().split()
    it = iter(toks)
    n, d, c = (int(next(it)) for _ in range(3))
    x = [[float(next(it)) for _ in range(d)] for _ in range(n)]
    w = [[float(next(it)) for _ in range(c)] for _ in range(d)]
    y = [int(next(it)) for _ in range(n)]
    loss, dw = softmax_loss(x, w, y)
    print("%.4f" % loss)
    for row in dw:
        print(" ".join("%.4f" % v for v in row))


if __name__ == "__main__":
    main()
