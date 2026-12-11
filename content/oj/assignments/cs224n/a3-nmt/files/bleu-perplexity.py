#!/usr/bin/env python3
"""作业 3 第 2 题：Corpus BLEU-4 与困惑度。

补全 corpus_bleu4 与 perplexity；main 已把输入解析、输出格式写好。
判题按 1e-4 容差比较浮点数（参考输出为 4 位小数）。
"""
import math
import sys


def corpus_bleu4(segments):
    """segments: 每项是 (refs, cand)：refs 是该候选句的参考句列表（词列表），
    cand 是候选句（词列表）。按题面定义算 corpus BLEU-4（无平滑）：
    截断计数、BP = min(1, exp(1 - r/c))，任一阶分子为 0 则 BLEU = 0。
    """
    # TODO: 你的实现
    return 0.0


def perplexity(probs):
    """probs: 一串条件概率 p_i ∈ (0, 1)。PPL = exp(-mean(ln p))。"""
    # TODO: 你的实现
    return 0.0

def main():
    data = sys.stdin.read().strip("\n").split("\n")
    S = int(data[0])
    row = 1
    segments = []
    for _ in range(S):
        nr = int(data[row]); row += 1
        refs = []
        for _ in range(nr):
            refs.append(data[row].split()); row += 1
        cand = data[row].split(); row += 1
        segments.append((refs, cand))
    M = int(data[row]); row += 1
    probs = [float(t) for t in data[row].split()]
    assert len(probs) == M
    print("%.4f" % corpus_bleu4(segments))
    print("%.4f" % perplexity(probs))

if __name__ == "__main__":
    main()
