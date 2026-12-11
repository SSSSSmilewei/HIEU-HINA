#!/usr/bin/env python3
"""作业 4 第 2 题：完整 Transformer 编码块。

补全 encoder_block；main 已把输入解析、输出格式写好。
判题按 1e-4 容差比较浮点数（参考输出为 4 位小数）。
"""
import math
import sys


def encoder_block(X, Wq, Wk, Wv, Wo, W1, W2, g1, b1, g2, b2, H):
    """完整编码块前向（行向量右乘：Y[t][j] = Σ_i A[t][i]·W[i][j]）：
    1. Q=XWq、K=XWk、V=XWv；
    2. 多头自注意力（无掩码，头 h 用列区间 [h*D/H,(h+1)*D/H)）：
       A=softmax(Qh Kh^T/sqrt(D/H))，head=A·Vh，拼接后右乘 Wo；
    3. u1 = X + attn；x1 = LayerNorm(u1, g1, b1)；
    4. f = relu(x1·W1)；ffn = f·W2；
    5. u2 = x1 + ffn；返回 LayerNorm(u2, g2, b2)。
    LayerNorm 按行：mu、总体方差 var（除 D）、y_j = g_j*(u_j-mu)/sqrt(var+1e-5)+b_j。
    返回 T×D。
    """
    # TODO: 你的实现
    T, D = len(X), len(X[0])
    return [[0.0] * D for _ in range(T)]

def main():
    data = sys.stdin.read().strip("\n").split("\n")
    T, D, H, F = map(int, data[0].split())
    row = 1
    X = [[float(t) for t in data[row + i].split()] for i in range(T)]; row += T
    Wq = [[float(t) for t in data[row + i].split()] for i in range(D)]; row += D
    Wk = [[float(t) for t in data[row + i].split()] for i in range(D)]; row += D
    Wv = [[float(t) for t in data[row + i].split()] for i in range(D)]; row += D
    Wo = [[float(t) for t in data[row + i].split()] for i in range(D)]; row += D
    W1 = [[float(t) for t in data[row + i].split()] for i in range(D)]; row += D
    W2 = [[float(t) for t in data[row + i].split()] for i in range(F)]; row += F
    g1 = [float(t) for t in data[row].split()]; row += 1
    b1 = [float(t) for t in data[row].split()]; row += 1
    g2 = [float(t) for t in data[row].split()]; row += 1
    b2 = [float(t) for t in data[row].split()]; row += 1
    out = encoder_block(X, Wq, Wk, Wv, Wo, W1, W2, g1, b1, g2, b2, H)
    for r in out:
        print(" ".join("%.4f" % t for t in r))

if __name__ == "__main__":
    main()
