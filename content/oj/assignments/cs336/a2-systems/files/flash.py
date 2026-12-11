#!/usr/bin/env python3
import math
import sys

def flash_attention_blocks(q, K, V, B, d):
    """单查询 FlashAttention：把 K、V 按 B 行分块流式处理，维护 running max m 与 running sum l。
    返回 (stats, out)：stats 是每个块处理完后的 (m, l) 列表；out 是最终输出向量（除以 l）。"""
    # TODO: online softmax——记住 rescale = exp(m_old - m_new)
    return [], []


def main():
    toks = sys.stdin.read().split()
    it = iter(toks)
    d = int(next(it)); T = int(next(it)); B = int(next(it))
    q = [float(next(it)) for _ in range(d)]
    def mat(rows):
        return [[float(next(it)) for _ in range(d)] for _ in range(rows)]
    K, V = mat(T), mat(T)
    stats, out = flash_attention_blocks(q, K, V, B, d)
    for m, l in stats:
        print(f"{m:.6f} {l:.6f}")
    print(" ".join(f"{t:.6f}" for t in out))


if __name__ == "__main__":
    main()
