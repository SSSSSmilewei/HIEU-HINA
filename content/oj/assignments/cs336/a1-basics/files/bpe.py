#!/usr/bin/env python3
import math
import sys

def count_pairs(words):
    """words: [(符号列表, 出现次数)]。返回 {符号对: 加权频次} 字典。"""
    # TODO: 统计每个相邻符号对的加权出现次数
    return {}


def most_frequent_pair(words):
    """返回当前最高频的相邻符号对 (a, b)；没有相邻对时返回 None。

    平票规则：取字典序最小的符号对（先比 a 再比 b），保证确定性。
    """
    # TODO: 选出频次最大的符号对；频次相同取字典序最小
    return None


def apply_merge(words, pair):
    """把符号对 pair (a, b) 合并成 ab，对每个词实例从左到右贪心应用。"""
    # TODO: 原地把 words 里所有相邻的 (a, b) 换成 "ab"
    return


def encode_query(word, merges):
    """word 从单字符开始，按 merges 的顺序逐个应用合并（每个合并做一趟从左到右贪心），
    返回最终 token 列表。"""
    # TODO: 用学到的合并规则编码查询词
    return []


def main():
    lines = [ln.strip() for ln in sys.stdin.read().split("\n")]
    ptr = 0

    def nxt():
        nonlocal ptr
        ln = lines[ptr]
        ptr += 1
        return ln

    m, w = map(int, nxt().split())
    words = []
    for _ in range(w):
        parts = nxt().split()
        words.append((list(parts[0]), int(parts[1])))
    merges = []
    for _ in range(m):
        pair = most_frequent_pair(words)
        if pair is None:
            break
        merges.append(pair)
        apply_merge(words, pair)
    for a, b in merges:
        print(f"{a} {b} -> {a}{b}")
    q = int(nxt())
    for _ in range(q):
        toks = encode_query(nxt(), merges)
        print(" ".join(toks))


if __name__ == "__main__":
    main()
