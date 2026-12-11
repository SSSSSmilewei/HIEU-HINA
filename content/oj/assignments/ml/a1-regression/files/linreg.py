#!/usr/bin/env python3
import math
import sys

def compute_cost(x, y, w, b):
    """官方代价函数 J = (1/2m) * sum((w*x_i + b - y_i)^2)。"""
    # TODO
    return 0.0


def compute_gradient(x, y, w, b):
    """返回 (dJ/dw, dJ/db)：(1/m) * sum((w*x_i + b - y_i) * x_i) 与 (1/m) * sum(w*x_i + b - y_i)。"""
    # TODO
    return 0.0, 0.0


def main():
    toks = sys.stdin.read().split()
    it = iter(toks)
    m = int(next(it))
    x = [float(next(it)) for _ in range(m)]
    y = [float(next(it)) for _ in range(m)]
    w = float(next(it)); b = float(next(it))
    alpha = float(next(it)); iters = int(next(it))
    costs = []
    for t in range(iters):
        costs.append(compute_cost(x, y, w, b))
        gw, gb = compute_gradient(x, y, w, b)
        w -= alpha * gw
        b -= alpha * gb
    costs.append(compute_cost(x, y, w, b))
    for c in costs[:min(iters, 10)]:
        print(f"{c:.6f}")
    print(f"{w:.6f} {b:.6f}")


if __name__ == "__main__":
    main()
