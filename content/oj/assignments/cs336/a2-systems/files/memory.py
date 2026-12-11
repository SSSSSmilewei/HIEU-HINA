#!/usr/bin/env python3
import math
import sys

def count_params(L, d, V, h):
    """题面架构的总参数量（整数）：V*d + L*(4d^2 + 3*h*d + 2*d) + d。"""
    # TODO
    return 0


def training_memory_bytes(N, p, o):
    """权重 + 梯度 + 优化器状态的字节数（整数）：N*(p + p + o)。"""
    # TODO
    return 0


def activation_bytes(L, b, s, k, d, p):
    """激活显存（整数）：b*s*L*k*d*p。"""
    # TODO
    return 0


def main():
    toks = sys.stdin.read().split()
    L, d, V, h, b, s, p, o, k, G = (int(toks[i]) for i in range(10))
    mem_limit = int(toks[10])
    N = count_params(L, d, V, h)
    total = training_memory_bytes(N, p, o)
    act = activation_bytes(L, b, s, k, d, p)
    per_gpu_zero3 = total // G + act
    print(N)
    print(total)
    print(act)
    print("yes" if per_gpu_zero3 <= mem_limit * (1024 ** 3) else "no")


if __name__ == "__main__":
    main()
