#!/usr/bin/env python3
import math
import sys

def entropy(labels):
    """熵（log 底 2）；空为 0。"""
    # TODO
    return 0.0


def majority(labels):
    """多数标签；平票取数值较小的标签。"""
    # TODO
    return 0


def build_tree(rows, features_left, depth, max_depth):
    """ID3：返回树。节点 = ("leaf", 预测标签) 或 ("node", 特征下标, {特征值: 子树})。
    每层选信息增益最大的特征（只用 features_left 里还没用过的）；平票取下标最小的特征；
    纯节点、无特征可用、增益 <= 0 或到达 max_depth 时出叶子。"""
    # TODO
    return ("leaf", 0)


def predict(tree, x):
    # TODO
    return 0


def main():
    toks = sys.stdin.read().split()
    it = iter(toks)
    m = int(next(it)); n = int(next(it)); D = int(next(it))
    rows = []
    for _ in range(m):
        rows.append(([int(next(it)) for _ in range(n)], int(next(it))))
    q = int(next(it))
    queries = [[int(next(it)) for _ in range(n)] for _ in range(q)]
    tree = build_tree(rows, list(range(n)), 0, D)
    for x in queries:
        print(predict(tree, x))


if __name__ == "__main__":
    main()
