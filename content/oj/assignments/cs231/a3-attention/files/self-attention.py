#!/usr/bin/env python3
"""作业 3：缩放点积自注意力的前向计算。

补全 self_attention；main 已把输入解析、输出格式写好。
判题按 1e-4 容差比较浮点数（参考输出为 4 位小数）。
"""
import math
import sys


def self_attention(q, k, v):
    """q、k、v: T×D 列表的列表。

    返回 (A, O)：T×T 的注意力矩阵（每行 softmax 归一化）与 T×D 的输出。
    打分 = Q K^T / sqrt(D)；softmax 按行、先减行最大值。
    """
    # TODO: 你的实现
    return [], []


def main():
    toks = sys.stdin.read().split()
    it = iter(toks)
    t, d = (int(next(it)) for _ in range(2))
    mats = []
    for _ in range(3):
        mats.append([[float(next(it)) for _ in range(d)] for _ in range(t)])
    q, k, v = mats
    a, o = self_attention(q, k, v)
    for row in a:
        print(" ".join("%.4f" % x for x in row))
    for row in o:
        print(" ".join("%.4f" % x for x in row))


if __name__ == "__main__":
    main()
