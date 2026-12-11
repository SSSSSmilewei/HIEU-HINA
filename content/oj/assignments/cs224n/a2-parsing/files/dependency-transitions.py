#!/usr/bin/env python3
"""作业 2 第 1 题：Arc-Standard 依存分析器与 Oracle 转移序列。

补全 arc_standard_oracle；main 已把输入解析、输出格式写好。
转移与弧全是整数/文本，判题按精确比对。
"""
import sys


def arc_standard_oracle(heads):
    """heads: 长度 n 的列表，heads[i] 是词 i+1 的 gold 中心词编号（0 表示 ROOT）。
    输入保证构成以 ROOT 为根的投影依存树。

    arc-standard 确定性 oracle（题面写死了优先级）：
    栈 sigma（初始 [0]）、缓冲 beta（初始 [1..n]）、弧集 A（初始空）。
    记栈顶为 t、次顶为 s；head(i) 是 i 的 gold 中心词；ch(i) 是以 i 为中心的词。
    每步依次判断：
      1. |sigma|>=2 且 s!=0 且 head(s)==t        -> LA：加弧 (t,s)，弹出 s；
      2. |sigma|>=2 且 head(t)==s 且 ch(t) 全连弧 -> RA：加弧 (s,t)，弹出 t；
      3. beta 非空                                 -> S：beta 首词入栈；
      4. 否则结束（sigma==[0]、beta 空）。
    返回 (transitions, arcs)：transitions 是恰好 2n 个 "S"/"LA"/"RA"；
    arcs 是 n 个 (head, dep)，按 dep 升序。
    """
    # TODO: 你的实现
    return [], []

def main():
    data = sys.stdin.read().strip("\n").split("\n")
    n = int(data[0])
    words = data[1].split()
    heads = [int(x) for x in data[2].split()]
    assert len(words) == n and len(heads) == n
    trans, arcs = arc_standard_oracle(heads)
    out = [" ".join(trans)]
    for h, dep in arcs:
        out.append("%d %d" % (h, dep))
    print("\n".join(out))

if __name__ == "__main__":
    main()
