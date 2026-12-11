#!/usr/bin/env python3
import math
import sys

def fit_gaussian(data):
    """按列估计 mu_j 与 sigma_j^2（MLE，除以 m）。返回 (mu 列表, var 列表)。"""
    # TODO
    return [], []


def gaussian_pdf(x, mu, var):
    """独立高斯之积：prod_j N(x_j; mu_j, var_j)。"""
    # TODO
    return 0.0


def main():
    toks = sys.stdin.read().split()
    it = iter(toks)
    m = int(next(it)); n = int(next(it))
    data = []
    for _ in range(m):
        data.append([float(next(it)) for _ in range(n)])
    t = int(next(it))
    tests = []
    for _ in range(t):
        tests.append([float(next(it)) for _ in range(n)])
    mu, var = fit_gaussian(data)
    for x in tests:
        print(f"{gaussian_pdf(x, mu, var):.6e}")


if __name__ == "__main__":
    main()
