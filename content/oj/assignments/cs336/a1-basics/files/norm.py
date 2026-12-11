#!/usr/bin/env python3
import math
import sys

def rmsnorm(x, eps):
    """RMSNorm：x_i / sqrt(mean(x^2) + eps)，缩放权重 g = 1。"""
    # TODO: 按 RMSNorm 公式计算
    return []


def swiglu(u, v):
    """SwiGLU：silu(u_i) * v_i，其中 silu(t) = t * sigmoid(t)。"""
    # TODO: 元素级计算门控输出
    return []


def main():
    toks = sys.stdin.read().split()
    it = iter(toks)
    n = int(next(it)); eps = float(next(it))
    x = [float(next(it)) for _ in range(n)]
    m = int(next(it))
    u = [float(next(it)) for _ in range(m)]
    v = [float(next(it)) for _ in range(m)]
    print(" ".join(f"{t:.4f}" for t in rmsnorm(x, eps)))
    print(" ".join(f"{t:.4f}" for t in swiglu(u, v)))


if __name__ == "__main__":
    main()
