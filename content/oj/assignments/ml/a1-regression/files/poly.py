#!/usr/bin/env python3
import math
import sys

def poly_features(x, k):
    """把每个标量 x_i 变成 [x_i, x_i^2, ..., x_i^k]。"""
    # TODO
    return []


def zscore(X):
    """按列 z-score（总体标准差；sigma==0 按 1 处理），返回新矩阵。"""
    # TODO
    return []


def main():
    toks = sys.stdin.read().split()
    it = iter(toks)
    m = int(next(it)); k = int(next(it))
    x = [float(next(it)) for _ in range(m)]
    y = [float(next(it)) for _ in range(m)]
    alpha = float(next(it)); iters = int(next(it))
    X = zscore(poly_features(x, k))
    n = k
    w = [0.0] * n
    b = 0.0
    for _ in range(iters):
        gw = [0.0] * n
        gb = 0.0
        for xi, yi in zip(X, y):
            pred = sum(wj * xij for wj, xij in zip(w, xi)) + b
            err = pred - yi
            for j in range(n):
                gw[j] += err * xi[j]
            gb += err
        for j in range(n):
            w[j] -= alpha * gw[j] / m
        b -= alpha * gb / m
    total = sum((sum(wj * xij for wj, xij in zip(w, xi)) + b - yi) ** 2 for xi, yi in zip(X, y)) / (2 * m)
    print(" ".join(f"{t:.6f}" for t in w))
    print(f"{b:.6f}")
    print(f"{total:.6f}")


if __name__ == "__main__":
    main()
