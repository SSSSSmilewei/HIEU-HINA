#!/usr/bin/env python3
"""作业 2 第 3 题：BatchNorm 前向与反向传播。

补全 batchnorm_forward 和 batchnorm_backward；main 已把输入解析、输出格式写好。
epsilon 固定为 1e-5；方差按 1/N（总体方差）计算。
判题按 1e-4 容差比较浮点数（参考输出为 4 位小数）。
"""
import sys

EPS = 1e-5


def batchnorm_forward(x, gamma, beta):
    """x: N×D；gamma、beta: 长度 D。

    返回 (out, xhat, inv_std)：前向输出、标准化后的值、1/sqrt(var+eps)。
    """
    # TODO: 你的实现
    return [[0.0] * len(gamma) for _ in x], None, None


def batchnorm_backward(dout, gamma, xhat, inv_std):
    """dout: N×D。返回 (dx, dgamma, dbeta)。"""
    # TODO: 你的实现
    return [], [], []


def main():
    toks = sys.stdin.read().split()
    it = iter(toks)
    n, d = (int(next(it)) for _ in range(2))
    x = [[float(next(it)) for _ in range(d)] for _ in range(n)]
    gamma = [float(next(it)) for _ in range(d)]
    beta = [float(next(it)) for _ in range(d)]
    dout = [[float(next(it)) for _ in range(d)] for _ in range(n)]
    out, xhat, inv_std = batchnorm_forward(x, gamma, beta)
    for row in out:
        print(" ".join("%.4f" % v for v in row))
    dx, dgamma, dbeta = batchnorm_backward(dout, gamma, xhat, inv_std)
    print(" ".join("%.4f" % v for v in dgamma))
    print(" ".join("%.4f" % v for v in dbeta))
    for row in dx:
        print(" ".join("%.4f" % v for v in row))


if __name__ == "__main__":
    main()
