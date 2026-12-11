#!/usr/bin/env python3
"""作业 1 第 1 题：d-分离判定。

补全 dsep_answers；main 已把输入解析、输出格式写好。
输出是 yes/no 文本，按逐字节比较（无浮点容差）。
"""
import sys


def dsep_answers(n, edges, queries):
    """n: 节点数（1..n）；edges: 有向边 (u, v) 列表（u→v）；
    queries: 查询列表，每项是 (X 集, Y 集, Z 集) 三个节点号列表（1-based）。

    返回与 queries 对齐的布尔列表：True 表示 X 与 Y 被 Z d-分离
    （即不存在任何给定 Z 时活跃的、连接 X 中某节点与 Y 中某节点的迹）。
    """
    # TODO: 你的实现
    return []


def main():
    data = sys.stdin.read().strip("\n").split("\n")
    n, m, q = map(int, data[0].split())
    edges = []
    for i in range(m):
        u, v = map(int, data[1 + i].split())
        edges.append((u, v))
    queries = []
    for qi in range(q):
        parts = [int(x) for x in data[1 + m + qi].split()]
        kx, ky, kz = parts[0], parts[1], parts[2]
        queries.append((parts[3:3 + kx], parts[3 + kx:3 + kx + ky],
                        parts[3 + kx + ky:]))
    answers = dsep_answers(n, edges, queries)
    print("\n".join("yes" if a else "no" for a in answers))


if __name__ == "__main__":
    main()
