#!/usr/bin/env python3
import math
import sys

def sigmoid(z):
    # TODO
    return 0.0


def compute_cost_reg(X, y, w, b, lam):
    """交叉熵 + L2 正则：J = CE + (lam / 2m) * sum(w_j^2)。b 不正则化。"""
    # TODO
    return 0.0


def compute_gradients_reg(X, y, w, b, lam):
    """gw_j = (1/m) * sum((f_i - y_i) * x_ij) + (lam/m) * w_j；gb 同无正则版本。"""
    # TODO
    return [], 0.0


def main():
    toks = sys.stdin.read().split()
    it = iter(toks)
    m = int(next(it)); n = int(next(it))
    lam = float(next(it))
    X = []
    for _ in range(m):
        X.append([float(next(it)) for _ in range(n)])
    y = [float(next(it)) for _ in range(m)]
    w = [float(next(it)) for _ in range(n)]
    b = float(next(it)); alpha = float(next(it)); iters = int(next(it))
    for _ in range(iters):
        gw, gb = compute_gradients_reg(X, y, w, b, lam)
        for j in range(n):
            w[j] -= alpha * gw[j]
        b -= alpha * gb
    print(" ".join(f"{t:.6f}" for t in w))
    print(f"{b:.6f}")
    print(f"{compute_cost_reg(X, y, w, b, lam):.6f}")


if __name__ == "__main__":
    main()
