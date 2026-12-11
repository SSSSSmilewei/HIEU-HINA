#!/usr/bin/env python3
import math
import sys

PRIME = 1000003


def word_ids(docs):
    """全局词表：把所有文档出现过的词排序去重，返回 {词: 0 基编号}。"""
    # TODO
    return {}


def signature(words, ids, hashers):
    """MinHash 签名：第 i 个分量为 min over words of (a_i*w + b_i) mod PRIME。
    words 是词的集合（已去重）；ids 是词表；hashers 是 [(a, b), ...]。"""
    # TODO
    return []


def similarity(sig1, sig2):
    """签名相似度：相同分量的比例。"""
    # TODO
    return 0.0


def dedup_indices(docs, hashers, tau):
    """从左到右扫描：与任一已保留文档的相似度 >= tau 的文档判为重复。
    返回 (保留下标列表, 删除数)。"""
    # TODO
    return [], 0


def main():
    raw = sys.stdin.read().split("\n")
    ptr = 0

    def nxt():
        nonlocal ptr
        ln = raw[ptr]
        ptr += 1
        return ln

    m, k = map(int, nxt().split())
    tau = float(nxt().split()[0])
    docs = []
    for _ in range(m):
        docs.append(nxt().split())
    hashers = []
    for _ in range(k):
        a, b = map(int, nxt().split())
        hashers.append((a, b))
    keep, removed = dedup_indices(docs, hashers, tau)
    print(" ".join(str(i + 1) for i in keep))
    print(removed)


if __name__ == "__main__":
    main()
