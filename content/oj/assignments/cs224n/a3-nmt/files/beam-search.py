#!/usr/bin/env python3
"""作业 3 第 1 题：带长度惩罚的 Beam Search 解码。

补全 beam_decode；main 已把输入解析、输出格式写好。
路径与得分按题面规则确定（并列按词元序列字典序）。
"""
import sys


def beam_decode(k, alpha, children):
    """k: 束宽；alpha: 长度惩罚指数；children[u]: 节点 u 的出边列表
    [(词元编号, 子节点, log概率), ...]（按输入顺序）；无出边的节点是叶。
    节点 0 是根；完整路径（根到叶）的得分
        score = logP / |y|^alpha，logP = 路径上各边 log 概率之和，|y| = 词元个数。
    返回 (tokens, score)：得分最大的完整路径；并列（得分完全相等）取
    词元编号序列字典序最小者。
    """
    # TODO: 你的实现
    return [], 0.0

def main():
    data = sys.stdin.read().strip("\n").split("\n")
    parts = data[0].split()
    k, alpha = int(parts[0]), float(parts[1])
    V, E = map(int, data[1].split())
    children = {}
    for i in range(E):
        u, t, c, p = data[2 + i].split()
        children.setdefault(int(u), []).append((int(t), int(c), float(p)))
    ch = [children.get(u, []) for u in range(E + 1)]
    toks, score = beam_decode(k, alpha, ch)
    print(" ".join(map(str, toks)))
    print("%.4f" % score)

if __name__ == "__main__":
    main()
