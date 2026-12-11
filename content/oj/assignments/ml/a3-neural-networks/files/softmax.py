#!/usr/bin/env python3
import math
import sys

def softmax(z):
    """数值稳定 softmax：先减去最大值。"""
    # TODO
    return []


def cross_entropy(p, y):
    """交叉熵：-log(p[y])。"""
    # TODO
    return 0.0


def main():
    toks = sys.stdin.read().split()
    C = int(toks[0])
    z = [float(t) for t in toks[1:1 + C]]
    y = int(toks[1 + C])
    p = softmax(z)
    print(" ".join(f"{t:.6f}" for t in p))
    print(f"{cross_entropy(p, y):.6f}")
    grad = [pi - (1.0 if i == y else 0.0) for i, pi in enumerate(p)]
    print(" ".join(f"{t:.6f}" for t in grad))


if __name__ == "__main__":
    main()
