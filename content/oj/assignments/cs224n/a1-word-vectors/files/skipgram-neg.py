#!/usr/bin/env python3
"""作业 1 第 3 题：Skip-Gram 负采样损失与解析梯度。

补全 neg_sampling；main 已把输入解析、输出格式写好。
判题按 1e-4 容差比较浮点数（参考输出为 4 位小数）。
"""
import math
import sys


def neg_sampling(v_c, u_o, u_neg):
    """v_c: 中心词向量；u_o: 真外词向量；u_neg: K 个负例向量。

    J = -ln sigmoid(u_o·v_c) - Σ_s ln sigmoid(-u_s·v_c)，sigmoid(x)=1/(1+e^(-x))。
    返回 (J, dv_c, du_o, du_neg)：损失、对 v_c 的梯度（d 个）、
    对 u_o 的梯度（d 个）、对每个负例 u_s 的梯度（K 个 d 维）。
    """
    # TODO: 你的实现
    d = len(v_c)
    return (0.0, [0.0] * d, [0.0] * d, [[0.0] * d for _ in u_neg])

def main():
    data = sys.stdin.read().strip("\n").split("\n")
    d, K = map(int, data[0].split())
    v_c = [float(x) for x in data[1].split()]
    u_o = [float(x) for x in data[2].split()]
    u_neg = [[float(x) for x in data[3 + s].split()] for s in range(K)]
    J, dv, du_o, du_neg = neg_sampling(v_c, u_o, u_neg)
    out = ["%.4f" % J,
           " ".join("%.4f" % x for x in dv),
           " ".join("%.4f" % x for x in du_o)]
    for g in du_neg:
        out.append(" ".join("%.4f" % x for x in g))
    print("\n".join(out))

if __name__ == "__main__":
    main()
