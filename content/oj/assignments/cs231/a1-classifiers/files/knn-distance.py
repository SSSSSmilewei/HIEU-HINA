#!/usr/bin/env python3
"""作业 1 第 1 题：kNN 的 L2 距离矩阵与预测。

补全下面两个函数；main 已把输入解析、输出格式写好，不要改输入输出格式。
判题按 1e-4 容差比较浮点数（参考输出为 4 位小数）。
"""
import math
import sys


def l2_distances(train, query):
    """train: N×D 列表的列表；query: 长度 D 的列表。

    返回长度 N 的列表：query 到每个训练样本的 L2 距离，按训练集顺序。
    """
    # TODO: 你的实现
    return []


def knn_predict(train, labels, query, k):
    """按题面规则返回 query 的预测标签。

    规则：k 近邻投票；距离同按训练集顺序取靠前；平票取数值最小的标签。
    """
    # TODO: 你的实现
    return 0


def main():
    toks = sys.stdin.read().split()
    it = iter(toks)
    n, d, k, q = (int(next(it)) for _ in range(4))
    train, labels = [], []
    for _ in range(n):
        train.append([float(next(it)) for _ in range(d)])
        labels.append(int(next(it)))
    queries = [[float(next(it)) for _ in range(d)] for _ in range(q)]
    for query in queries:
        dists = l2_distances(train, query)
        print(" ".join("%.4f" % v for v in dists))
    print(" ".join(str(knn_predict(train, labels, query, k)) for query in queries))


if __name__ == "__main__":
    main()
