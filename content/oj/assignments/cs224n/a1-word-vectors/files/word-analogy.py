#!/usr/bin/env python3
"""作业 1 第 2 题：词向量的最近邻与类比运算。

补全 run_queries；main 已把输入解析、输出格式写好。
判题按 1e-4 容差比较浮点数（参考输出为 4 位小数）。
"""
import math
import sys


def cos_sim(a, b):
    """余弦相似度（题面公式；所有向量保证非零）。"""
    dot = sum(x * y for x, y in zip(a, b))
    na = math.sqrt(sum(x * x for x in a))
    nb = math.sqrt(sum(x * x for x in b))
    return dot / (na * nb)


def run_queries(words, vecs, queries):
    """words: 词表（输入顺序）；vecs: 对齐的向量列表；queries 的元素为
      ("nn", 查询词下标, k)          —— 查询词自身的余弦最近邻（不含自身）；
      ("analogy", a, b, c, k)        —— 类比 a:b::c:?，目标向量 vecs[b]-vecs[a]+vecs[c]，
                                        候选排除 a、b、c。
    返回与 queries 对齐的结果列表：每项是 k 个 (词, 相似度) 元组，
    相似度从大到小；并列（完全相等）按词表顺序（输入行号）取先者。
    """
    # TODO: 你的实现
    return [[] for _ in queries]

def main():
    data = sys.stdin.read().strip("\n").split("\n")
    m, d = map(int, data[0].split())
    words, vecs = [], []
    for i in range(1, 1 + m):
        parts = data[i].split()
        words.append(parts[0])
        vecs.append([float(x) for x in parts[1:]])
        assert len(vecs[-1]) == d
    qn = int(data[1 + m])
    queries = []
    for j in range(2 + m, 2 + m + qn):
        parts = data[j].split()
        if parts[0] == "nn":
            queries.append(("nn", words.index(parts[1]), int(parts[2])))
        else:
            assert parts[0] == "analogy"
            queries.append(("analogy", words.index(parts[1]), words.index(parts[2]),
                            words.index(parts[3]), int(parts[4])))
    out = []
    for result in run_queries(words, vecs, queries):
        for w, s in result:
            out.append("%s %.4f" % (w, s))
    print("\n".join(out))

if __name__ == "__main__":
    main()
