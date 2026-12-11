#!/usr/bin/env python3
import math
import sys

def entropy(labels):
    """熵 H = -sum(p_c * log2(p_c))；空列表或只有一类时为 0。"""
    # TODO
    return 0.0


def info_gain(parent, left, right):
    """IG = H(parent) - (|left|/|parent|)*H(left) - (right 同理)。"""
    # TODO
    return 0.0


def main():
    toks = sys.stdin.read().split()
    it = iter(toks)
    m = int(next(it)); k = int(next(it))
    rows = []
    for _ in range(m):
        rows.append(([float(next(it)) for _ in range(k)], int(next(it))))
    f = int(next(it)); s = float(next(it))
    parent = [lab for _, lab in rows]
    left = [lab for x, lab in rows if x[f] <= s]
    right = [lab for x, lab in rows if x[f] > s]
    print(f"{entropy(parent):.6f}")
    print(f"{entropy(left):.6f}")
    print(f"{entropy(right):.6f}")
    print(f"{info_gain(parent, left, right):.6f}")


if __name__ == "__main__":
    main()
