#!/usr/bin/env python3
import math
import sys

def sigmoid(z):
    # TODO
    return 0.0


def compute_cost(X, y, w, b):
    """交叉熵损失：J = -(1/m) * sum(y_i*log(f_i) + (1-y_i)*log(1-f_i))，f_i = sigmoid(w·x_i + b)。"""
    # TODO
    return 0.0


def compute_gradients(X, y, w, b):
    """gw_j = (1/m) * sum((f_i - y_i) * x_ij)，gb = (1/m) * sum(f_i - y_i)。"""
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
