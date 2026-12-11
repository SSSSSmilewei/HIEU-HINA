#!/usr/bin/env python3
import math
import sys

def model_grads(X, y, W1, b1, W2, b2):
    """两层 sigmoid 网络 + 二元交叉熵。返回 (dW1, db1, dW2, db2)——对整批的平均梯度。
    dW1 与 W1 同形（n0 行 n1 列），dW2 是长度 n1 的列表（单输出）。"""
    # TODO: 前向逐样本算 a1、a2；dz2 = a2 - y；反向传给 a1
    return [], [], [], 0.0


def main():
    toks = sys.stdin.read().split()
    it = iter(toks)
    m = int(next(it)); n0 = int(next(it)); n1 = int(next(it))
    W1 = [[float(next(it)) for _ in range(n1)] for _ in range(n0)]
    b1 = [float(next(it)) for _ in range(n1)]
    W2 = [float(next(it)) for _ in range(n1)]
    b2 = float(next(it))
    X = []
    for _ in range(m):
        X.append([float(next(it)) for _ in range(n0)])
    y = [float(next(it)) for _ in range(m)]
    if next(it, None) is not None:
        raise ValueError("unexpected extra input tokens")
    dW1, db1, dW2, db2 = model_grads(X, y, W1, b1, W2, b2)
    for row in dW1:
        print(" ".join(f"{t:.6f}" for t in row))
    print(" ".join(f"{t:.6f}" for t in db1))
    print(" ".join(f"{t:.6f}" for t in dW2))
    print(f"{db2:.6f}")


if __name__ == "__main__":
    main()
