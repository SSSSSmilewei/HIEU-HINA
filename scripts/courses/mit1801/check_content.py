"""MIT 18.01SC 站内内容自查：公式定界符、视频源、正文结构。

用法（在仓库根目录）：python3 scripts/courses/mit1801/check_content.py
检查 content/courses/mit-1801/ 下全部讲义正文与 course.json 里的练手题：
- 行内 `$...$` 与独立 `$$...$$` 是否全部闭合（KaTeX 要求成对）；
- 独立公式块是否独立成段（前后空行）；
- 视频源是否可用（只统计来源分布，不做网络请求）；
- 每个条目的页面对应的 .md / .en.md 是否存在。
"""

import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "../../.."))
OUT = os.path.join(ROOT, "content/courses/mit-1801")


def check_math(text, where, errs):
    """检查 KaTeX 定界符闭合。text 里的代码块原样跳过。"""
    # 逐行扫；$$ 独立块按行首/行尾配对；行内 $ 成对出现
    lines = text.split("\n")
    in_fence = False
    fence_re = re.compile(r"^ {0,3}(`{3,}|~{3,})")
    in_display = False
    for ln, line in enumerate(lines, 1):
        if fence_re.match(line):
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        stripped = line.strip()
        if in_display:
            if "$$" in stripped:
                in_display = False
            continue
        if stripped.startswith("$$"):
            if stripped.endswith("$$") and len(stripped) > 4:
                continue  # 单行 $$...$$
            if stripped == "$$":
                in_display = True
                continue
            # $$ 开头但同一行没闭合
            if stripped.count("$$") % 2 == 1:
                in_display = True
                continue
            continue
        # 行内 $ 计数（把 $$ 当两个 $）
        n = line.count("$")
        if n % 2 == 1:
            errs.append(f"{where}:{ln} 行内 $ 数量为奇数：{stripped[:60]}")
        # 独立公式没独立成段的情形：中间夹着文字的 $$...$$
        if "$$" in line and not line.strip().startswith("$$") and not line.strip().endswith("$$"):
            errs.append(f"{where}:{ln} $$ 似乎没有独立成段：{stripped[:60]}")


def main():
    errs, warns = [], []

    # 1. 全部 .md / .en.md 正文
    md_files = sorted(f for f in os.listdir(OUT) if f.endswith(".md"))
    for f in md_files:
        text = open(os.path.join(OUT, f), encoding="utf8").read()
        check_math(text, f, errs)

    # 2. course.json：练手题与条目结构
    c = json.load(open(os.path.join(OUT, "course.json"), encoding="utf8"))
    items = [it for m in c["modules"] for it in m["items"]]
    for it in items:
        for q in it.get("practice", []):
            for field in ("prompt", "explain"):
                v = q.get(field) or ""
                check_math(v, f"{it['id']}#{q['id']}.{field}", errs)
            for i, ch in enumerate(q.get("choices", [])):
                check_math(ch, f"{it['id']}#{q['id']}.choice[{i}]", errs)
        for p in it.get("pages", []):
            base = p["id"]
            if not os.path.exists(os.path.join(OUT, base + ".md")):
                errs.append(f"{it['id']} 页面 {base} 缺 .md")
            if not os.path.exists(os.path.join(OUT, base + ".en.md")):
                warns.append(f"{it['id']} 页面 {base} 缺 .en.md")
        for v in it.get("videos", []):
            if not re.match(r"https://(www\.)?(youtube\.com/watch|bilibili\.com/video)", v["url"]):
                warns.append(f"{it['id']} 非常规视频源：{v['url'][:60]}")

    zh = sorted(f for f in md_files if not f.endswith(".en.md"))
    en = sorted(f for f in md_files if f.endswith(".en.md"))
    print(f"条目 {len(items)}  练手题 {sum(len(it.get('practice', [])) for it in items)}  "
          f"页面 .md {len(zh)}  .en.md {len(en)}")
    vids = [v for it in items for v in it.get("videos", [])]
    print(f"视频 {len(vids)} 个：youtube {sum(1 for v in vids if 'youtube' in v['url'])}，"
          f"bilibili {sum(1 for v in vids if 'bilibili' in v['url'])}")

    if errs:
        print(f"\n公式/结构错误 {len(errs)} 处：")
        for e in errs[:60]:
            print("  !", e)
        if len(errs) > 60:
            print(f"  ……另有 {len(errs) - 60} 处")
    if warns:
        print(f"提示 {len(warns)} 条（前 10）：")
        for w in warns[:10]:
            print("  -", w)
    return 1 if errs else 0


if __name__ == "__main__":
    sys.exit(main())
