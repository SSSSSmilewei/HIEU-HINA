#!/usr/bin/env python3
"""作业 4 第 2 题：平均场坐标上升与 ELBO。

补全 mean_field_elbo；main 已把输入解析、输出格式写好。
判题按 1e-4 容差比较浮点数（参考输出为 4 位小数）。
"""
import math
import sys


def mean_field_elbo(n, edges, b, mu0, R):
    """n: 节点数（0-based）；edges: [(u, v, w)]；b: 场；mu0: 初始变分参数；
    R: 固定轮数。能量与 Gibbs 题相同：
    E(x) = sum w*[x_u == x_v] + sum b_i x_i，P(x) 正比于 exp(E(x))。

    坐标上升共 R 轮，每轮按 i = 0..n-1 依次更新（用当前最新值）：
    a_i = b_i + sum_{j in N(i)} w_ij*(2*mu_j - 1)；mu_i = 1/(1+exp(-a_i))。

    最终 ELBO（题面公式）：
    E_q[E(x)] = sum_e w_e*(mu_u*mu_v + (1-mu_u)*(1-mu_v)) + sum_i b_i*mu_i；
    ELBO = E_q[E(x)] - sum_i (mu_i*ln mu_i + (1-mu_i)*ln(1-mu_i))。
    返回 (最终 mu 列表, ELBO)。
    """
    # TODO: 你的实现
    return [0.0 for _ in range(n)], 0.0


def main():
    data = sys.stdin.read().strip("\n").split("\n")
    n, m, R = map(int, data[0].split())
    edges = []
    for i in range(m):
        u, v, w = data[1 + i].split()
        edges.append((int(u) - 1, int(v) - 1, float(w)))
    row = 1 + m
    b = [float(x) for x in data[row].split()]
    row += 1
    mu0 = [float(x) for x in data[row].split()]
    row += 1
    mu, elbo = mean_field_elbo(n, edges, b, mu0, R)
    print(" ".join("%.4f" % v for v in mu))
    print("%.4f" % elbo)


if __name__ == "__main__":
    main()
