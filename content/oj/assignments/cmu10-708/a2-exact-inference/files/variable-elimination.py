#!/usr/bin/env python3
"""作业 2 第 2 题：变量消除求后验。

补全 restrict_factor / factor_product / factor_marginalize / variable_elimination；
main 已把输入解析、输出格式写好。判题按 1e-4 容差比较浮点数。
"""
import sys


def restrict_factor(scope, vals, ev):
    """按证据字典 ev（变量 -> 取值）把因子限制到证据一致的表项：
    证据变量从 scope 中去掉，只保留与其取值一致的项。"""
    # TODO: 你的实现
    return [], []


def factor_product(factors):
    """若干因子相乘：返回 (变量编号升序的 scope, 值表)。
    值表下标 j 的 |scope| 位二进制里第 t 位是 scope 第 t 个变量的取值。"""
    # TODO: 你的实现
    return [], []


def factor_marginalize(scope, vals, out_vars):
    """把 out_vars 边缘化掉：返回 (剩余变量升序 scope, 值表)。"""
    # TODO: 你的实现
    return [], []


def variable_elimination(factors, q, evidence, order):
    """factors: (scope, values) 列表；q: 查询变量；evidence: {变量: 取值}；
    order: 给定消除顺序（每个变量都出现在至少一个受限因子里）。

    步骤：1) 全部因子按证据限制；2) 依序消除：把含该变量的因子相乘、求和掉
    该变量、放回因子池（空 scope 的标量因子也要保留）；3) 剩余因子相乘得到
    未归一化的 (f0, f1)，归一化输出。返回 [P(q=0|e), P(q=1|e)]。
    """
    # TODO: 你的实现
    return [0.0, 0.0]


def main():
    data = sys.stdin.read().strip("\n").split("\n")
    f = int(data[0])
    factors = []
    row = 1
    for _ in range(f):
        parts = [int(x) for x in data[row].split()]
        row += 1
        k = parts[0]
        scope = parts[1:]
        vals = [float(x) for x in data[row].split()]
        row += 1
        assert len(vals) == 2 ** k
        factors.append((scope, vals))
    parts = [int(x) for x in data[row].split()]
    row += 1
    q = parts[0]
    m = parts[1]
    evidence = {parts[2 + 2 * j]: parts[3 + 2 * j] for j in range(m)}
    oparts = [int(x) for x in data[row].split()]
    row += 1
    assert oparts[0] == len(oparts) - 1
    order = oparts[1:]
    p0, p1 = variable_elimination(factors, q, evidence, order)
    print("%.4f %.4f" % (p0, p1))


if __name__ == "__main__":
    main()
