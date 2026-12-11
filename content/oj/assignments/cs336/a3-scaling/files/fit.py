#!/usr/bin/env python3
import math
import sys

def ols_fit(xs, ys):
    """普通最小二乘拟合 y = a + b*x。返回 (a, b)。
    b = sum((x-x̄)(y-ȳ)) / sum((x-x̄)^2)，a = ȳ - b*x̄。"""
    # TODO
    return 0.0, 0.0


def main():
    toks = sys.stdin.read().split()
    it = iter(toks)
    m = int(next(it))
    xs, ys = [], []
    for _ in range(m):
        xs.append(float(next(it))); ys.append(float(next(it)))
    a, b = ols_fit(xs, ys)
    print(f"{a:.6f} {b:.6f}")
    k = int(next(it))
    for _ in range(k):
        x = float(next(it))
        print(f"{a + b * x:.6f}")


if __name__ == "__main__":
    main()
