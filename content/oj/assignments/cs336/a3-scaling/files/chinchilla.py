#!/usr/bin/env python3
import math
import sys

def optimal_params(C, r):
    """给定总 FLOPs C 与配比 r（每个参数配 r 个 token），按 C = 6*N*D、D = r*N 求 N 和 D。"""
    # TODO: 解出 N = sqrt(C / (6*r))，D = r*N
    return 0.0, 0.0


def train_hours(C, gpus, flops_per_gpu, mfu):
    """训练墙钟时间（小时）：C / (gpus * flops_per_gpu * mfu) / 3600。"""
    # TODO
    return 0.0


def main():
    toks = sys.stdin.read().split()
    C = float(toks[0]); r = float(toks[1])
    gpus = int(toks[2]); flops = float(toks[3]); mfu = float(toks[4])
    N, D = optimal_params(C, r)
    print(f"{N:.6f}")
    print(f"{D:.6f}")
    print(f"{train_hours(C, gpus, flops, mfu):.6f}")


if __name__ == "__main__":
    main()
