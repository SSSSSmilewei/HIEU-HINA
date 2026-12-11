"""把洛谷社区翻译合进刷题区题库（故事 10.3，负责人 2026-12-06 决定：直接搬洛谷翻译，校内使用，题面标注来源）。

用法（仓库根目录）：
    python3 -I scripts/oj/luogu_apply.py             # 合并所有能合的
    python3 -I scripts/oj/luogu_apply.py --redo     # 已合并的也重做

前置：.staging/oj-cache/luogu/<题号>.json 里已有洛谷抓取缓存（真浏览器逐题抓的，脚本见故事记录）。
做了的事：
- statementEn = 英文原题面，statement = 中文题面 + 一行来源标注（负责人定的口径）；
- 中文题面按洛谷的字段拼装：题目描述（含背景）/ 输入格式 / 输出格式 / 说明提示；
- 样例不翻译（数字与原文一致），从英文题面的 Examples 段换成中文标签复用；
- 缓存里没有中文（404 / 没翻译）的题记入待翻清单，不改。
"""

import glob
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
CACHE = os.path.join(ROOT, ".staging", "oj-cache", "luogu")
MARK = "> 中文题面来自洛谷社区翻译，仅供校内学习使用；如有出入，以英文原题为准。\n\n"
MAX_STATEMENT = 60_000


def samples_from_english(en: str) -> str:
    """英文题面的 ### Examples 段换成中文标签（样例内容原样，不翻译）。"""
    m = re.search(r"### Examples\n\n(.*?)(?=\n### |\Z)", en, re.S)
    if not m:
        return ""
    block = m.group(1)
    block = re.sub(r"\*\*Example (\d+)\*\*", r"**样例 \1**", block)
    block = block.replace("Input:\n", "输入：\n").replace("Output:\n", "输出：\n")
    return f"### 输入输出样例\n\n{block}".rstrip()


def build_zh(c: dict, en: str) -> str:
    parts = []
    if c.get("background"):
        parts.append(c["background"].strip())
    if c.get("description"):
        parts.append(c["description"].strip())
    if c.get("formatI"):
        parts.append(f"### 输入格式\n\n{c['formatI'].strip()}")
    if c.get("formatO"):
        parts.append(f"### 输出格式\n\n{c['formatO'].strip()}")
    samples = samples_from_english(en)
    if samples:
        parts.append(samples)
    if c.get("hint"):
        parts.append(f"### 说明/提示\n\n{c['hint'].strip()}")
    return "\n\n".join(parts)


def main():
    redo = "--redo" in sys.argv
    applied, missing, bad = [], [], []
    for f in sorted(glob.glob(os.path.join(ROOT, "content/oj/problems/cf-*", "problem.json")) + glob.glob(os.path.join(ROOT, "content/oj/problems/abc*", "problem.json"))):
        pid = json.load(open(f, encoding="utf-8"))["id"]
        d = json.load(open(f, encoding="utf-8"))
        if not redo and d.get("statementEn"):
            continue
        cache_file = os.path.join(CACHE, f"{pid}.json")
        if not os.path.exists(cache_file):
            missing.append(pid)
            continue
        c = json.load(open(cache_file, encoding="utf-8"))
        if not c.get("locale") == "zh-CN":
            missing.append(pid)
            continue
        zh = build_zh(c, d["statement"])
        if not zh or len(zh) > MAX_STATEMENT:
            bad.append((pid, "空" if not zh else "过长"))
            continue
        d["statementEn"] = d["statement"]
        d["statement"] = MARK + zh
        with open(f, "w", encoding="utf-8") as fh:
            fh.write(json.dumps(d, ensure_ascii=False, indent=2) + "\n")
        applied.append(pid)
    print(f"合并 {len(applied)} 题；没翻译（待自翻）{len(missing)}：{sorted(missing)}；异常 {bad}")


if __name__ == "__main__":
    main()
