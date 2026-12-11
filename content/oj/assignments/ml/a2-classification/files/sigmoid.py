#!/usr/bin/env python3
import math
import sys

def sigmoid(z):
    """sigmoid(z) = 1 / (1 + e^{-z})。"""
    # TODO
    return 0.0


def main():
    toks = sys.stdin.read().split()
    it = iter(toks)
    n = int(next(it))
    w = [float(next(it)) for _ in range(n)]
    b = float(next(it))
    q = int(next(it))
    for _ in range(q):
        x = [float(next(it)) for _ in range(n)]
        z = sum(wi * xi for wi, xi in zip(w, x)) + b
        p = sigmoid(z)
        print(f"{z:.4f} {p:.4f} {1 if p >= 0.5 else 0}")


if __name__ == "__main__":
    main()
