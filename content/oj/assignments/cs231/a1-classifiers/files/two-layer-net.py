#!/usr/bin/env python3
"""作业 1 第 3 题：两层神经网络的前向与反向传播。

补全 forward 和 backward；main 已把输入解析、输出格式写好。
损失 = Softmax 损失 + 0.5 * reg * (ΣW1² + ΣW2²)。
判题按 1e-4 容差比较浮点数（参考输出为 4 位小数）。
"""
import math
import sys


def forward(x, w1, b1, w2, b2):
    """返回 (h, scores)：ReLU 后的隐藏层激活与最终得分。"""
    # TODO: 你的实现
    return None, None


def backward(x, h, w1, w2, y, scores, reg):
    """返回 (loss, dw1, db1, dw2, db2)。

    loss 含正则项 0.5*reg*(ΣW1²+ΣW2²)；梯度也含正则项 λW。
    """
    # TODO: 你的实现
    return 0.0, [], [], [], []


def main():
    toks = sys.stdin.read().split()
    it = iter(toks)
    n, d, h, c = (int(next(it)) for _ in range(4))
    reg = float(next(it))
    x = [[float(next(it)) for _ in range(d)] for _ in range(n)]
    w1 = [[float(next(it)) for _ in range(h)] for _ in range(d)]
    b1 = [float(next(it)) for _ in range(h)]
    w2 = [[float(next(it)) for _ in range(c)] for _ in range(h)]
    b2 = [float(next(it)) for _ in range(c)]
    y = [int(next(it)) for _ in range(n)]
    hh, scores = forward(x, w1, b1, w2, b2)
    loss, dw1, db1, dw2, db2 = backward(x, hh, w1, w2, y, scores, reg)
    print("%.4f" % loss)
    for row in dw1:
        print(" ".join("%.4f" % v for v in row))
    print(" ".join("%.4f" % v for v in db1))
    for row in dw2:
        print(" ".join("%.4f" % v for v in row))
    print(" ".join("%.4f" % v for v in db2))


if __name__ == "__main__":
    main()
