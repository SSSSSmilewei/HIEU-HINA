#!/usr/bin/env python3
"""作业 4 第 1 题：Ising 式二值 MRF 上的 Gibbs 扫描。

补全 gibbs_scan；main 已把输入解析、输出格式写好。
判题按 1e-4 容差比较浮点数（概率为 4 位小数，配置为 0/1）。
"""
import math
import sys


def gibbs_scan(n, edges, b, x0, us):
    """n: 节点数（0-based）；edges: [(u, v, w)]；b: 场（每个节点一项）；
    x0: 初始配置（0/1 列表）；us: T 行、每行 n 个伪随机数（与扫描一一对应）。

    能量 E(x) = sum_{(u,v,w)} w*[x_u == x_v] + sum_i b_i*x_i，P(x) 正比于 exp(E(x))。
    共 T 轮扫描，每轮按节点编号 i = 0..n-1 依次更新：
    s_i = b_i + sum_{j in N(i)} w_ij*(2*x_j - 1)（其余节点取当前值），
    p_i = 1/(1+exp(-s_i))；若 u < p_i 则 x_i = 1，否则 x_i = 0。
    返回 (概率表 probs[T][n]，终态配置列表)。
    """
    # TODO: 你的实现
    return [], list(x0)


def main():
    data = sys.stdin.read().strip("\n").split("\n")
    n, m, T = map(int, data[0].split())
    edges = []
    for i in range(m):
        u, v, w = data[1 + i].split()
        edges.append((int(u) - 1, int(v) - 1, float(w)))
    row = 1 + m
    b = [float(x) for x in data[row].split()]
    row += 1
    x0 = [int(t) for t in data[row].split()]
    row += 1
    us = []
    for t in range(T):
        us.append([float(z) for z in data[row].split()])
        row += 1
    probs, x = gibbs_scan(n, edges, b, x0, us)
    out = [" ".join("%.4f" % p for p in prow) for prow in probs]
    out.append(" ".join(str(v) for v in x))
    print("\n".join(out))


if __name__ == "__main__":
    main()
