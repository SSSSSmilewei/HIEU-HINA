#!/usr/bin/env python3
"""作业 1 第 2 题：按联合分布枚举做条件查询。

补全 query_posteriors；main 已把输入解析、输出格式写好。
判题按 1e-4 容差比较浮点数（参考输出为 4 位小数）。
"""
import sys


def query_posteriors(n, parents, cpts, queries):
    """n: 变量个数；parents[i]: 节点 i（0-based）的父节点下标列表；
    cpts[i]: 2^k 个浮点 —— P(X_i=1 | 父节点取配置 j)，j 的 k 位二进制里
    第 t 位是第 t 个父节点的取值；
    queries: (y, v, [(e, a), ...]) —— 求 P(X_y = v | 每个 e 都取 a)，下标 0-based。

    返回与 queries 对齐的概率列表（按定义枚举全部 2^n 个联合取值）。
    """
    # TODO: 你的实现
    return [0.0 for _ in queries]


def main():
    data = sys.stdin.read().strip("\n").split("\n")
    n, q = map(int, data[0].split())
    row = 1
    parents, cpts = [], []
    for _ in range(n):
        parts = [int(x) for x in data[row].split()]
        row += 1
        k = parts[0]
        parents.append([p - 1 for p in parts[1:]])
        cpts.append([float(x) for x in data[row].split()])
        row += 1
        assert len(cpts[-1]) == 2 ** k
    queries = []
    for _ in range(q):
        parts = [int(x) for x in data[row].split()]
        row += 1
        y = parts[0] - 1
        v = parts[1]
        m = parts[2]
        queries.append((y, v, [(parts[3 + 2 * j] - 1, parts[4 + 2 * j])
                               for j in range(m)]))
    probs = query_posteriors(n, parents, cpts, queries)
    print("\n".join("%.4f" % p for p in probs))


if __name__ == "__main__":
    main()
