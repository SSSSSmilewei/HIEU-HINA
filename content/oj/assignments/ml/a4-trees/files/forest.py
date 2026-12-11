#!/usr/bin/env python3
import math
import sys

def entropy(labels):
    # TODO
    return 0.0


def majority(labels):
    """多数标签；平票取数值较小的标签。"""
    # TODO
    return 0


def build_tree(rows, features_left, depth, max_depth):
    # TODO: 与第 2 题相同的 ID3 规则
    return ("leaf", 0)


def predict(tree, x):
    # TODO
    return 0


def main():
    toks = sys.stdin.read().split()
    it = iter(toks)
    m = int(next(it)); n = int(next(it)); D = int(next(it)); B = int(next(it))
    rows = []
    for _ in range(m):
        rows.append(([int(next(it)) for _ in range(n)], int(next(it))))
    bootstraps = []
    for _ in range(B):
        bootstraps.append([int(next(it)) for _ in range(m)])
    q = int(next(it))
    queries = [[int(next(it)) for _ in range(n)] for _ in range(q)]
    forest = []
    for idxs in bootstraps:
        sub = [rows[i] for i in idxs]
        forest.append(build_tree(sub, list(range(n)), 0, D))
    for x in queries:
        votes = {}
        for tree in forest:
            lab = predict(tree, x)
            votes[lab] = votes.get(lab, 0) + 1
        best = None
        for lab in sorted(votes):
            if best is None or votes[lab] > votes[best]:
                best = lab
        print(best)


if __name__ == "__main__":
    main()
