# -*- coding: utf-8 -*-
"""校验一篇中文译文和英文原文的结构是否一一对应（build.py 的同一套检查）。

用法：python3 scripts/courses/cs188/check_translation.py <zh.md> <en.md>
翻译完每一篇都跑一遍；build.py 最后还会全量再查。
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from build import check_aligned  # noqa: E402


def main():
    zh_path, en_path = sys.argv[1], sys.argv[2]
    zh = open(zh_path, encoding="utf8").read()
    en = open(en_path, encoding="utf8").read()
    # check_aligned 会把两边最前面的来源说明引用块剥掉（中文译文由 build.py 统一补，这里不占位）
    errors = []
    check_aligned(en, zh, os.path.basename(zh_path), errors)
    if errors:
        print("❌ 结构不对齐：")
        for e in errors:
            print("  -", e)
        sys.exit(1)
    print("✅ 结构对齐")


if __name__ == "__main__":
    main()
