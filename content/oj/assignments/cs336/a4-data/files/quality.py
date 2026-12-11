#!/usr/bin/env python3
import math
import sys

def doc_stats(words):
    """返回 (词数, 平均词长, 纯字母词比例)。"""
    # TODO
    return 0, 0.0, 0.0


def keep_document(words, wmin, wmax, lmin, lmax, alpha):
    """按题面三条规则判定文档是否保留（边界都是闭区间 / 闭阈值）。"""
    # TODO
    return False


def main():
    head = sys.stdin.read().split("\n")
    m, wmin, wmax = map(int, head[0].split()[:3])
    lmin, lmax, alpha = head[0].split()[3], head[0].split()[4], head[0].split()[5]
    lmin = float(lmin); lmax = float(lmax); alpha = float(alpha)
    texts = head[1:1 + m]
    keep, removed = [], 0
    for i, line in enumerate(texts):
        if keep_document(line.split(), wmin, wmax, lmin, lmax, alpha):
            keep.append(i + 1)
        else:
            removed += 1
    print(" ".join(str(i) for i in keep))
    print(removed)


if __name__ == "__main__":
    main()
