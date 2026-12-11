#!/usr/bin/env python3
"""作业 4 第 1 题：多头自注意力（因果掩码）。

补全 mha_causal；main 已把输入解析、输出格式写好。
判题按 1e-4 容差比较浮点数（参考输出为 4 位小数）。
"""
import math
import sys


def mha_causal(Q, K, V, Wo, H):
    """Q/K/V: T×D；Wo: D×D；H: 头数（D % H == 0），每头维度 dh = D/H。

    第 h 个头用列区间 [h*dh, (h+1)*dh) 的 Q/K/V：
      A[i][j] = softmax_j( Σ_c Q[i][c]K[j][c] / sqrt(dh) )，因果掩码：只有 j <= i；
      head_out[i][c] = Σ_{j<=i} A[i][j] · V[j][c]。
    把 H 个头沿特征维拼接成 T×D，再右乘 Wo：out[t][j] = Σ_i concat[t][i]·Wo[i][j]。
    返回 T×D。
    """
    # TODO: 你的实现
    T, D = len(Q), len(Q[0])
    return [[0.0] * D for _ in range(T)]

def main():
    data = sys.stdin.read().strip("\n").split("\n")
    T, D, H = map(int, data[0].split())
    row = 1
    Q = [[float(t) for t in data[row + i].split()] for i in range(T)]; row += T
    K = [[float(t) for t in data[row + i].split()] for i in range(T)]; row += T
    V = [[float(t) for t in data[row + i].split()] for i in range(T)]; row += T
    Wo = [[float(t) for t in data[row + i].split()] for i in range(D)]; row += D
    out = mha_causal(Q, K, V, Wo, H)
    for r in out:
        print(" ".join("%.4f" % t for t in r))

if __name__ == "__main__":
    main()
