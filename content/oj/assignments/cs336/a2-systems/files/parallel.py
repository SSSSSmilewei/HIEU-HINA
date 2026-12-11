#!/usr/bin/env python3
import math
import sys

def dp_per_gpu_bytes(P, p, o):
    """纯数据并行：每卡都复制全套权重、梯度、优化器状态。"""
    # TODO
    return 0


def zero3_per_gpu_bytes(P, p, o, G):
    """ZeRO-3：三类显存按 G 卡整除分片（// 整除）。"""
    # TODO
    return 0


def bubble_percent(stages, microbatches):
    """流水线空泡占比：(stages-1)/(microbatches+stages-1) * 100。"""
    # TODO
    return 0.0


def main():
    toks = sys.stdin.read().split()
    P = int(toks[0]); p = int(toks[1]); o = int(toks[2]); G = int(toks[3])
    stages = int(toks[4]); micro = int(toks[5])
    print(dp_per_gpu_bytes(P, p, o))
    print(zero3_per_gpu_bytes(P, p, o, G))
    print(f"{bubble_percent(stages, micro):.2f}")


if __name__ == "__main__":
    main()
