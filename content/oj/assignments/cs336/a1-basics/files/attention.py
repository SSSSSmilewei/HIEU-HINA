#!/usr/bin/env python3
import math
import sys

def softmax(scores):
    """数值稳定的 softmax：减去最大值再指数归一。"""
    # TODO
    return []


def causal_attention(Q, K, V, d):
    """单头缩放点积注意力，带因果掩码：位置 i 只能看 j <= i。
    返回 (T×T 注意力矩阵, T×d 输出矩阵)。"""
    # TODO: 得分 = Q·K / sqrt(d)；掩码后逐行 softmax；输出 = attn @ V
    return [], []


def main():
    toks = sys.stdin.read().split()
    it = iter(toks)
    T = int(next(it)); d = int(next(it))
    def mat(rows):
        return [[float(next(it)) for _ in range(d)] for _ in range(rows)]
    Q, K, V = mat(T), mat(T), mat(T)
    attn, out = causal_attention(Q, K, V, d)
    for row in attn:
        print(" ".join(f"{t:.4f}" for t in row))
    for row in out:
        print(" ".join(f"{t:.4f}" for t in row))


if __name__ == "__main__":
    main()
