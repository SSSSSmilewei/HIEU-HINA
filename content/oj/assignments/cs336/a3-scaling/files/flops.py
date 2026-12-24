#!/usr/bin/env python3
import math
import sys

def count_params(L, d, V, h):
    """与作业 2 相同的架构：N = V*d + L*(4d^2 + 3*h*d + 2*d) + d。"""
    # TODO
    return 0


def train_flops(N, D):
    """训练总 FLOPs = 6*N*D（大整数精确算术）。"""
    # TODO
    return 0


def main():
    toks = sys.stdin.read().split()
    L, d, V, h, b, s, steps, gpus, flops, mfu = (int(toks[i]) for i in range(10))
    N = count_params(L, d, V, h)
    D = b * s * steps
    total = train_flops(N, D)
    hours = total / (gpus * flops * (mfu / 1000)) / 3600
    print(N)
    print(D)
    print(total)
    print(f"{hours:.6f}")


if __name__ == "__main__":
    main()
