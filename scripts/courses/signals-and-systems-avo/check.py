#!/usr/bin/env python3
"""signals-and-systems-avo 全量内容质检（交付门禁之一）。

用法（仓库根目录）：python3 scripts/courses/signals-and-systems-avo/check.py
对照 src/client/bilingual.ts 的 splitMdBlocks 分块规则检查：
1. course.json 每个页面：中文 .md、英文 .en.md 都存在；免责声明齐全；
2. 每对中英：块类型序列一致、独立公式块逐字相同、标题层级序列一致、代码/表格/列表数一致；
3. 公式完整性：$ / $$ 配对、\\begin\\end 配对、英文页无整段中文、无裸 Unicode 数学符号；
4. 练手题：字段齐全、choice 下标合法、题面 $ 配平；题目 id 合法（[a-z0-9-]）；
5. 条目审计：26 讲每讲有 B 站分集（p=1..26 各一次）+ 官方 YouTube；OJ 作业包的 item
   都在课程条目里；exam 条目存在且考核 JSON 的 item 与之匹配。
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "../../.."))
OUT = os.path.join(ROOT, "content/courses/signals-and-systems-avo")
course = json.load(open(os.path.join(OUT, "course.json"), encoding="utf8"))

FENCE_RE = re.compile(r"^ {0,3}(`{3,}|~{3,})")
HEADING_RE = re.compile(r"^ {0,3}(#{1,6})\s+")
HR_RE = re.compile(r"^ {0,3}(?:[-*_]\s*){3,}$")
LIST_RE = re.compile(r"^ {0,3}(?:[-*+]|\d+[.)])\s+")
TABLE_RE = re.compile(r"^ {0,3}\|.*\|")


def split_md_blocks(md):
    lines = md.replace("\r\n", "\n").replace("\r", "\n").split("\n")
    blocks, i, n = [], 0, len(lines)
    while i < n:
        line = lines[i]
        if not line.strip():
            i += 1
            continue
        m = FENCE_RE.match(line)
        if m:
            ch, ln = m.group(1)[0], len(m.group(1))
            close = re.compile(r"^ {0,3}" + ch + "{" + str(ln) + ",}[ \t]*$")
            buf = [line]
            i += 1
            while i < n:
                buf.append(lines[i])
                if close.match(lines[i]):
                    i += 1
                    break
                i += 1
            blocks.append(("code", 0, "\n".join(buf)))
            continue
        if line.lstrip().startswith("$$"):
            buf = [line]
            single = re.match(r"^ {0,3}\$\$.*\$\$\s*$", line) and line.strip() != "$$"
            i += 1
            if not single:
                while i < n:
                    buf.append(lines[i])
                    if re.search(r"\$\$\s*$", lines[i]):
                        i += 1
                        break
                    i += 1
            blocks.append(("math", 0, "\n".join(buf)))
            continue
        if re.match(r"^ {0,3}<details\b", line, re.I):
            buf = [line]
            i += 1
            while i < n:
                buf.append(lines[i])
                if re.search(r"</details>", lines[i], re.I):
                    i += 1
                    break
                i += 1
            blocks.append(("details", 0, "\n".join(buf)))
            continue
        m = HEADING_RE.match(line)
        if m:
            blocks.append(("heading", len(m.group(1)), line))
            i += 1
            continue
        if HR_RE.match(line):
            blocks.append(("hr", 0, line))
            i += 1
            continue
        if line.startswith(">"):
            buf = [line]
            i += 1
            while i < n and lines[i].strip() and (lines[i].startswith(">") or not HEADING_RE.match(lines[i])):
                if not lines[i].startswith(">") and (FENCE_RE.match(lines[i]) or HR_RE.match(lines[i])):
                    break
                buf.append(lines[i])
                i += 1
            blocks.append(("quote", 0, "\n".join(buf)))
            continue
        if TABLE_RE.match(line) and i + 1 < n and re.match(r"^ {0,3}\|?[\s:-]+\|", lines[i + 1]):
            buf = [line]
            i += 1
            while i < n and lines[i].strip() and "|" in lines[i]:
                buf.append(lines[i])
                i += 1
            blocks.append(("table", 0, "\n".join(buf)))
            continue
        if LIST_RE.match(line):
            buf = [line]
            i += 1
            while i < n:
                cur = lines[i]
                if not cur.strip():
                    if i + 1 < n and (LIST_RE.match(lines[i + 1]) or re.match(r"^ {2,}|\t", lines[i + 1])):
                        buf.append(cur)
                        i += 1
                        continue
                    break
                if FENCE_RE.match(cur) or HEADING_RE.match(cur) or HR_RE.match(cur):
                    break
                buf.append(cur)
                i += 1
            blocks.append(("list", 0, "\n".join(buf)))
            continue
        buf = [line]
        i += 1
        while i < n:
            cur = lines[i]
            if not cur.strip():
                break
            if (FENCE_RE.match(cur) or HEADING_RE.match(cur) or HR_RE.match(cur) or cur.startswith(">")
                    or cur.lstrip().startswith("$$") or re.match(r"^ {0,3}<details\b", cur, re.I)
                    or LIST_RE.match(cur)
                    or (TABLE_RE.match(cur) and i + 1 < n and re.match(r"^ {0,3}\|?[\s:-]+\|", lines[i + 1]))):
                break
            buf.append(cur)
            i += 1
        blocks.append(("paragraph", 0, "\n".join(buf)))
    return blocks


def math_segments(md):
    md = re.sub(r"\$\$[\s\S]*?\$\$", " ", md)
    md = re.sub(r"```[\s\S]*?```", " ", md)
    return md


def scan_formulas(name, md, is_en, problems):
    if md.count("$$") % 2 != 0:
        problems.append(f"{name}: $$ 数量为奇数，有未闭合的独立公式")
    seg = math_segments(md).replace("\\$", "")
    if seg.count("$") % 2 != 0:
        problems.append(f"{name}: 行内 $ 未配对")
    begins = re.findall(r"\\begin\{(\w+\*?)\}", md)
    ends = re.findall(r"\\end\{(\w+\*?)\}", md)
    if sorted(begins) != sorted(ends):
        problems.append(f"{name}: \\begin/\\end 不配对")
    if is_en:
        for bad in re.findall(r"\\text\{[^}]*[\u4e00-\u9fff][^}]*\}", md):
            problems.append(f"{name}: 英文页公式里残留中文 {bad!r}")
        for para in re.split(r"\n\s*\n", md):
            if len(para) > 60 and len(re.findall(r"[\u4e00-\u9fff]", para)) > len(para) * 0.3:
                problems.append(f"{name}: 英文页疑似整段中文 {para[:50]!r}")
    if re.search(r"[⎡⎣⎢⎤⎦⎥⎨⎬\uf0b1\uf0b2\uf0b3]", md):
        problems.append(f"{name}: 残留裸 Unicode 数学括号")
    if re.search(r"\n{4,}", md):
        problems.append(f"{name}: 连续 3 个以上空行")


problems = []
pages = {}
items = []
for mod in course["modules"]:
    for it in mod["items"]:
        items.append(it)
        for p in it.get("pages", []):
            pages[p["id"]] = it
print(f"页面数: {len(pages)}，条目数: {len(items)}")

stats = {"pairs": 0, "shared_math": 0, "total_math": 0}
for pid in pages:
    zh_path = os.path.join(OUT, pid + ".md")
    en_path = os.path.join(OUT, pid + ".en.md")
    if not os.path.exists(zh_path):
        problems.append(f"{pid}: 缺少中文 .md")
        continue
    zh = open(zh_path, encoding="utf8").read()
    scan_formulas(pid + ".md", zh, False, problems)
    if len(zh.encode("utf8")) < 3000 and pid != "guide" or pid == "guide" and len(zh.encode("utf8")) < 2000:
        problems.append(f"{pid}.md: 正文太薄（{len(zh.encode('utf8'))} 字节）")
    if pid != "guide" and "MIT 开放式课程" not in zh:
        problems.append(f"{pid}.md: 缺少标准免责声明")
    if not os.path.exists(en_path):
        problems.append(f"{pid}: 缺少英文 .en.md")
        continue
    en = open(en_path, encoding="utf8").read()
    scan_formulas(pid + ".en.md", en, True, problems)
    if "original" not in en and "unofficial" not in en:
        problems.append(f"{pid}.en.md: 缺少英文页免责声明")

    zb = split_md_blocks(zh)
    eb = split_md_blocks(en)
    if [b[0] for b in zb] != [b[0] for b in eb]:
        problems.append(f"{pid}: 块类型序列不一致 zh={[b[0] for b in zb]} en={[b[0] for b in eb]}")
    zh_heads = [(b[0], b[1]) for b in zb if b[0] == "heading"]
    en_heads = [(b[0], b[1]) for b in eb if b[0] == "heading"]
    if zh_heads != en_heads:
        problems.append(f"{pid}: 标题层级序列不一致")
    zh_math = [b for b in zb if b[0] == "math"]
    en_math = [b for b in eb if b[0] == "math"]
    stats["total_math"] += len(zh_math)
    if len(zh_math) != len(en_math):
        problems.append(f"{pid}: 独立公式块数不一致 zh={len(zh_math)} en={len(en_math)}")
    norm = lambda s: re.sub(r"\s+", " ", s.strip())
    for a, b in zip(zh_math, en_math):
        if norm(a[2]) != norm(b[2]):
            problems.append(f"{pid}: 公式块不逐字相同：{norm(a[2])[:60]!r} vs {norm(b[2])[:60]!r}")
        else:
            stats["shared_math"] += 1
    for kind in ("code", "list", "table", "details", "quote"):
        zn = sum(1 for b in zb if b[0] == kind)
        en_ = sum(1 for b in eb if b[0] == kind)
        if zn != en_:
            problems.append(f"{pid}: {kind} 块数不一致 zh={zn} en={en_}")
    stats["pairs"] += 1

# ---------- 练手题 ----------
n_practice = 0
for it in items:
    for q in it.get("practice", []):
        n_practice += 1
        if not re.fullmatch(r"[a-z0-9][a-z0-9-]*", q["id"]):
            problems.append(f"{it['id']}/{q['id']}: 题目 id 不合法")
        if q["type"] == "choice":
            if not isinstance(q["answer"], (int, list)):
                problems.append(f"{it['id']}/{q['id']}: choice 答案类型不对")
            elif isinstance(q["answer"], int) and not (0 <= q["answer"] < len(q["options"])):
                problems.append(f"{it['id']}/{q['id']}: 答案下标越界")
            elif isinstance(q["answer"], list) and any(a >= len(q["options"]) for a in q["answer"]):
                problems.append(f"{it['id']}/{q['id']}: 多选答案下标越界")
        elif q["type"] == "text":
            if not q.get("answer"):
                problems.append(f"{it['id']}/{q['id']}: 填空题没有答案")
        elif q["type"] == "code":
            if not q.get("tests"):
                problems.append(f"{it['id']}/{q['id']}: 代码题没有测试")
        for f in ("prompt",):
            if q[f].count("$$") % 2 != 0:
                problems.append(f"{it['id']}/{q['id']}: 题面 $$ 不配对")
            if "$" in re.sub(r"\$\$[\s\S]*?\$\$", "", q[f]).replace("\\$", "") and \
               re.sub(r"\$\$[\s\S]*?\$\$", "", q[f]).replace("\\$", "").count("$") % 2 != 0:
                problems.append(f"{it['id']}/{q['id']}: 题面行内 $ 不配对")

# ---------- 条目与视频审计 ----------
lec_items = [it for it in items if it["kind"] == "lecture"]
if len(lec_items) != 26:
    problems.append(f"讲座条目应为 26 个，实际 {len(lec_items)}")
seen_p = set()
for it in lec_items:
    bili = [v for v in it["videos"] if "bilibili.com" in v["url"]]
    if not bili:
        problems.append(f"{it['id']}: 缺少 B 站视频")
        continue
    m = re.search(r"\?p=(\d+)", bili[0]["url"])
    if not m or int(m.group(1)) in seen_p:
        problems.append(f"{it['id']}: B 站分集号缺失或重复")
    seen_p.add(int(m.group(1)) if m else 0)
    if not any("youtube.com" in v["url"] for v in it["videos"]):
        problems.append(f"{it['id']}: 缺少官方 YouTube 源")

# OJ 作业包 item 审计
item_ids = {it["id"] for it in items}
oj_dir = os.path.join(ROOT, "content/oj/assignments/signals-and-systems-avo")
for d in sorted(os.listdir(oj_dir)):
    aj = os.path.join(oj_dir, d, "assignment.json")
    if not os.path.exists(aj):
        continue
    a = json.load(open(aj, encoding="utf8"))
    if a["item"] not in item_ids:
        problems.append(f"作业包 {d} 的 item {a['item']} 不在课程条目里")

# 考核审计
exam_items = [it for it in items if it["kind"] == "exam"]
if len(exam_items) != 1:
    problems.append(f"exam 条目应恰有 1 个，实际 {len(exam_items)}")
exam_path = os.path.join(ROOT, "content/exams/signals-and-systems-avo-final.json")
if os.path.exists(exam_path):
    e = json.load(open(exam_path, encoding="utf8"))
    if e.get("item") not in item_ids:
        problems.append("考核 JSON 的 item 不在课程条目里")

print(f"双语页对: {stats['pairs']}；共享公式块 {stats['shared_math']}/{stats['total_math']}；练手题 {n_practice}")
if problems:
    print(f"\n{len(problems)} 个问题：")
    for p in problems[:40]:
        print(" ✗", p)
    sys.exit(1)
print("全部通过")
