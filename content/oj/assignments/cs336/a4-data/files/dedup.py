#!/usr/bin/env python3
import math
import sys

def normalize(text):
    """归一化：转小写；把连续空白压成单个空格；去首尾空白。"""
    # TODO
    return ""


def dedup_indices(texts):
    """返回保留文档的下标列表（0 基，升序）与被去掉的文档数。"""
    # TODO: 相同归一化文本只留最早出现的
    return [], 0


def main():
    raw = sys.stdin.read()
    lines = raw.split("\n")
    m = int(lines[0].strip())
    texts = [lines[1 + i] for i in range(m)]
    keep, removed = dedup_indices(texts)
    print(" ".join(str(i + 1) for i in keep))
    print(removed)


if __name__ == "__main__":
    main()
