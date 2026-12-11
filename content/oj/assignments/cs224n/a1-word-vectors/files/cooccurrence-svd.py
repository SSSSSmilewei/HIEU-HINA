#!/usr/bin/env python3
"""作业 1 第 1 题：共现矩阵与截断 SVD 词向量。

补全 word_vectors_svd；main 已把输入解析、输出格式写好。
判题按 1e-4 容差比较浮点数（参考输出为 4 位小数）。
"""
import math
import sys


def word_vectors_svd(toks, w):
    """toks: 长度为 N 的词列表；w: 窗口半径。

    返回 vocab（字典序）对应的 K=2 维词向量列表：每行两个浮点数。
    规则（题面有完整定义）：
    1. 共现矩阵 X：对每个位置 t 与偏移 j∈[-w,w]\\{0}（范围内），
       X[词t][词(t+j)] 加 1；
    2. M = X X^T，幂迭代 200 步（起点全 1/sqrt(n)），得 v1、λ1；
    3. 去投影（M - λ1 v1 v1^T）后再幂迭代得 v2、λ2；
    4. 符号规范化：绝对值最大的分量（下标最小者）为负则整向量取反；
    5. 词向量 = (v1[i]*sqrt(λ1), v2[i]*sqrt(λ2))。
    """
    # TODO: 你的实现
    vocab = sorted(set(toks))
    return [[0.0, 0.0] for _ in vocab]


def main():
    data = sys.stdin.read().split("\n")
    n, w = map(int, data[0].split())
    toks = data[1].split()
    assert len(toks) == n
    rows = word_vectors_svd(toks, w)
    for row in rows:
        print(" ".join("%.4f" % x for x in row))


if __name__ == "__main__":
    main()
