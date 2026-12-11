#!/usr/bin/env python3
import math
import sys

def cofilter_cost(Y, R, X, W, b, lam):
    """J = (1/2) * sum_{r(i,j)=1} (w_j·x_i + b_j - y_ij)^2
         + (lam/2) * (sum ||x_i||^2 + sum ||w_j||^2)。"""
    # TODO
    return 0.0


def cofilter_step(Y, R, X, W, b, alpha, lam):
    """一步梯度下降（对 X、W、b 同时更新，用更新前的值算梯度），原地修改。"""
    # TODO
    return


def main():
    toks = sys.stdin.read().split()
    it = iter(toks)
    nm = int(next(it)); nu = int(next(it)); f = int(next(it))
    Y = [[float(next(it)) for _ in range(nu)] for _ in range(nm)]
    R = [[int(next(it)) for _ in range(nu)] for _ in range(nm)]
    X = [[float(next(it)) for _ in range(f)] for _ in range(nm)]
    W = [[float(next(it)) for _ in range(f)] for _ in range(nu)]
    b = [float(next(it)) for _ in range(nu)]
    alpha = float(next(it)); lam = float(next(it)); iters = int(next(it))
    for _ in range(iters):
        cofilter_step(Y, R, X, W, b, alpha, lam)
    print(f"{cofilter_cost(Y, R, X, W, b, lam):.6f}")
    q = int(next(it))
    for _ in range(q):
        u = int(next(it)); i = int(next(it))
        pred = sum(X[i][k] * W[u][k] for k in range(f)) + b[u]
        print(f"{pred:.6f}")


if __name__ == "__main__":
    main()
