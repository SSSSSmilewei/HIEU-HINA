#!/usr/bin/env python3
"""作业 2 第 1 题：因子乘法与边缘化。

补全 factor_product 与 factor_marginalize；main 已把输入解析、输出格式写好。
判题按 1e-4 容差比较浮点数（参考输出为 4 位小数）。
"""
import sys


def factor_product(factors):
    """factors: 因子列表，每个因子是 (scope 变量列表, values 值表)。

    值表下标 j 写成 |scope| 位二进制，第 t 位是 scope 第 t 个变量的取值
    （列表里第一个变量是最高位）。所有因子相乘，返回
    (按变量编号升序排列的新 scope, 新值表)，新值表同样按「升序 scope 的
    二进制展开」索引。
    """
    # TODO: 你的实现
    return [], []


def factor_marginalize(scope, vals, out_vars):
    """把 out_vars 从 (scope, vals) 里边缘化（求和）掉。

    返回 (剩余变量按编号升序, 新值表)；允许把全部变量都边缘化掉，
    此时返回空 scope 与单元素值表。
    """
    # TODO: 你的实现
    return [], []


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
    sel = [int(x) for x in data[row].split()]
    row += 1
    assert sel[0] == len(sel) - 1
    chosen = [factors[i - 1] for i in sel[1:]]
    out_parts = [int(x) for x in data[row].split()]
    row += 1
    assert out_parts[0] == len(out_parts) - 1
    out_vars = out_parts[1:]
    pscope, pvals = factor_product(chosen)
    mscope, mvals = factor_marginalize(pscope, pvals, out_vars)

    def fmt(scope, vals):
        head = " ".join(str(x) for x in [len(scope)] + list(scope))
        body = " ".join("%.4f" % v for v in vals)
        return head + "\n" + body

    print(fmt(pscope, pvals))
    print(fmt(mscope, mvals))


if __name__ == "__main__":
    main()
