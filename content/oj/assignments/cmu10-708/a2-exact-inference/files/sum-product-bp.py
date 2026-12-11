#!/usr/bin/env python3
"""作业 2 第 3 题：树上 Sum-Product 信念传播。

补全 tree_marginals；main 已把输入解析、输出格式写好。
判题按 1e-4 容差比较浮点数（参考输出为 4 位小数）。
"""
import sys


def tree_marginals(n, edges, unary, epots):
    """n: 节点数（0-based）；edges: 无向树边 (u, v) 列表（按输入顺序）；
    unary: 每个节点的单变量势 (psi(0), psi(1))；
    epots[i]: 第 i 条边的 2x2 势 [p00, p01, p10, p11]，
    按「该边在输入里列出的端点顺序」索引（第一个端点取值是行）。

    返回 n 个 [P(X_u=0), P(X_u=1)]（已归一化的边缘分布）。
    消息定义（题面）：m_{i->j}(x_j) = sum_{x_i} psi_i(x_i) psi_ij(x_i, x_j)
    prod_{k in N(i)\\{j}} m_{k->i}(x_i)；根为节点 0，先叶到根、再根到叶两趟。
    """
    # TODO: 你的实现
    return [[0.0, 0.0] for _ in range(n)]


def main():
    data = sys.stdin.read().strip("\n").split("\n")
    n = int(data[0])
    edges = []
    row = 1
    for _ in range(n - 1):
        u, v = map(int, data[row].split())
        row += 1
        edges.append((u - 1, v - 1))
    unary = []
    for _ in range(n):
        a, b = map(float, data[row].split())
        row += 1
        unary.append((a, b))
    epots = []
    for _ in range(n - 1):
        epots.append([float(x) for x in data[row].split()])
        row += 1
    marginals = tree_marginals(n, edges, unary, epots)
    print("\n".join("%.4f %.4f" % (m[0], m[1]) for m in marginals))


if __name__ == "__main__":
    main()
