#!/usr/bin/env python3
import math
import sys

def zscore(X):
    """按列做 z-score 标准化：返回 (标准化后的新矩阵, 每列均值 mu, 每列标准差 sigma)。
    sigma 用总体标准差（除以 m）；某列 sigma == 0 时按 1 处理。"""
    # TODO
    return [], [], []


def compute_cost(X, y, w, b):
    """J = (1/2m) * sum((w·x_i + b - y_i)^2)，w 是长度 n 的向量。"""
    # TODO
    return 0.0


def compute_gradients(X, y, w, b):
    """返回 (gw 长度 n 的列表, gb)。gw_j = (1/m) * sum(err_i * x_ij)，gb = (1/m) * sum(err_i)。"""
    # TODO
    return [], 0.0


def main():
    toks = sys.stdin.read().split()
    it = iter(toks)
    m = int(next(it)); n = int(next(it))
    X = []
    for _ in range(m):
        X.append([float(next(it)) for _ in range(n)])
    y = [float(next(it)) for _ in range(m)]
    w = [float(next(it)) for _ in range(n)]
    b = float(next(it)); alpha = float(next(it)); iters = int(next(it))
    X, mu, sigma = zscore(X)
    for _ in range(iters):
        gw, gb = compute_gradients(X, y, w, b)
        for j in range(n):
            w[j] -= alpha * gw[j]
        b -= alpha * gb
    print(" ".join(f"{t:.6f}" for t in w))
    print(f"{b:.6f}")
    print(f"{compute_cost(X, y, w, b):.6f}")


if __name__ == "__main__":
    main()
