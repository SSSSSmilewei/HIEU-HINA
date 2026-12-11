# -*- coding: utf-8 -*-
"""把官方教科书（BerkeleyAI/textbook）拉到 .staging/cs188-textbook 缓存。

用法（仓库根目录）：python3 scripts/courses/cs188/fetch_notes.py
缓存目录不进仓库；build.py 从这里读英文原文。
"""
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "../../.."))
CACHE = os.path.join(ROOT, ".staging/cs188-textbook")
REPO = "https://github.com/BerkeleyAI/textbook.git"

SKIP = {"textbook_full.pdf", "assets", "pdf-generation", ".github", ".git"}


def main():
    os.makedirs(os.path.dirname(CACHE), exist_ok=True)
    if not os.path.isdir(os.path.join(CACHE, ".git")):
        subprocess.run(["git", "clone", "--depth", "1", "--filter=blob:none", REPO, CACHE], check=True)
        # 仓库里有一份 32 MB 的全本 PDF，检出时跳过（只要 Markdown 源）
        subprocess.run(["git", "-C", CACHE, "sparse-checkout", "init", "--no-cone"], check=True)
        subprocess.run(["git", "-C", CACHE, "sparse-checkout", "set",
                        "/*.md", "/*/", "!textbook_full.pdf", "!assets", "!pdf-generation", "!.github"], check=True)
        subprocess.run(["git", "-C", CACHE, "checkout"], check=True)
    else:
        subprocess.run(["git", "-C", CACHE, "fetch", "--depth", "1", "origin", "main"], check=False)
    n = sum(1 for d, _, files in os.walk(CACHE) for f in files if f.endswith(".md") and ".git" not in d)
    print(f"{CACHE}：{n} 个 .md")
    if n < 50:
        print("缓存不完整，应有 75 个左右 .md", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
