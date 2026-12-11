#!/usr/bin/env python3
"""作业 2 第 2 题：窗口分类神经网络的前向与反向。

补全 window_net；main 已把输入解析、输出格式写好。
判题按 1e-4 容差比较浮点数（参考输出为 4 位小数）。
"""
import math
import sys


def window_net(x, W, b, U, y):
    """x: 窗口特征（d 维）；W: m×d；b: m 维；U: n×m；y: 正确类别下标。

    前向：a = Wx + b；h = relu(a)；s = Uh；p = softmax(s)；J = -ln p[y]。
    返回 (J, dW, db, dU)：dW 是 m×d，db 是 m 维，dU 是 n×m。
    """
    # TODO: 你的实现
    m, d = len(W), len(x)
    return (0.0, [[0.0] * d for _ in range(m)], [0.0] * m,
            [[0.0] * m for _ in range(len(U))])

def main():
    data = sys.stdin.read().strip("\n").split("\n")
    d, m, n = map(int, data[0].split())
    x = [float(t) for t in data[1].split()]
    W = [[float(t) for t in data[2 + i].split()] for i in range(m)]
    b = [float(t) for t in data[2 + m].split()]
    U = [[float(t) for t in data[3 + m + i].split()] for i in range(n)]
    y = int(data[3 + m + n])
    J, dW, db, dU = window_net(x, W, b, U, y)
    out = ["%.4f" % J]
    for row in dW:
        out.append(" ".join("%.4f" % t for t in row))
    out.append(" ".join("%.4f" % t for t in db))
    for row in dU:
        out.append(" ".join("%.4f" % t for t in row))
    print("\n".join(out))

if __name__ == "__main__":
    main()
