#!/usr/bin/env python3
import math
import sys

def rope_rotate(x, m):
    """对向量 x 按位置 m 做 RoPE 旋转（交错配对约定，见题面），返回旋转后的向量。"""
    # TODO: 按 (x[2i], x[2i+1]) 配对旋转
    return []


def main():
    toks = sys.stdin.read().split()
    d = int(toks[0]); m = int(toks[1])
    x = [float(t) for t in toks[2:2 + d]]
    print(" ".join(f"{t:.4f}" for t in rope_rotate(x, m)))


if __name__ == "__main__":
    main()
