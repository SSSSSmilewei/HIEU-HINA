#!/usr/bin/env python3
import math
import sys

def dense(a_in, W, b):
    """一层前向传播：z_j = sum(W[i][j]*a_in[i]) + b[j]，再过 sigmoid，返回激活向量。
    注意：z 可能非常负（如 -1500），朴素写法 1/(1+e^{-z}) 会溢出；
    z < 0 时用等价形式 e^z / (1 + e^z)。"""
    # TODO
    return []


def main():
    toks = sys.stdin.read().split()
    it = iter(toks)
    n0 = int(next(it)); n1 = int(next(it)); n2 = int(next(it))
    W1 = [[float(next(it)) for _ in range(n1)] for _ in range(n0)]
    b1 = [float(next(it)) for _ in range(n1)]
    W2 = [[float(next(it)) for _ in range(n2)] for _ in range(n1)]
    b2 = [float(next(it)) for _ in range(n2)]
    x = [float(next(it)) for _ in range(n0)]
    if next(it, None) is not None:
        raise ValueError("unexpected extra input tokens")
    a1 = dense(x, W1, b1)
    a2 = dense(a1, W2, b2)
    print(" ".join(f"{t:.6f}" for t in a1))
    print(" ".join(f"{t:.6f}" for t in a2))


if __name__ == "__main__":
    main()
