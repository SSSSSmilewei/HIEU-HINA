#!/usr/bin/env python3
"""双语讲义对齐自查：模拟 src/client/bilingual.ts 的 splitMdBlocks 切块逻辑，
检查 <id>.md 与 <id>.en.md 的块序列是否 1-to-1 对齐。

规则（与 bilingual.ts 渲染行为一致）：
- 两个文件的块序列（kind 列表）必须完全相同
- 标题块的层级 (# 个数) 必须相同
- 代码块、独立公式块的文本必须逐字相同（渲染时只显示一份）
- 其余块（段落、列表、表格、引用）只要求块数与 kind 相同，内容是翻译

用法：
  python3 check_align.py <pageId>.md <pageId>.en.md     # 单页检查
  python3 check_align.py <目录>                          # 目录下全部 *.md 检查
"""
import re
import sys
from pathlib import Path

FENCE_RE = re.compile(r"^ {0,3}(`{3,}|~{3,})")
HEADING_RE = re.compile(r"^ {0,3}(#{1,6})\s+")
HR_RE = re.compile(r"^ {0,3}(?:[-*_]\s*){3,}$")
LIST_RE = re.compile(r"^ {0,3}(?:[-*+]|\d+[.)])\s+")
TABLE_RE = re.compile(r"^ {0,3}\|.*\|")


def split_blocks(md: str):
    lines = md.replace("\r\n", "\n").replace("\r", "\n").split("\n")
    blocks = []
    i, n = 0, len(lines)
    while i < n:
        line = lines[i]
        if not line.strip():
            i += 1
            continue
        # 1. fenced code block
        fence = FENCE_RE.match(line)
        if fence:
            ch, ln = fence.group(1)[0], len(fence.group(1))
            close = re.compile(r"^ {0,3}%s{%d,}[ \t]*$" % (re.escape(ch), ln))
            buf = [line]
            i += 1
            while i < n:
                buf.append(lines[i])
                if close.match(lines[i]):
                    i += 1
                    break
                i += 1
            blocks.append(("code", "\n".join(buf).strip()))
            continue
        # 2. display math $$ ... $$
        if re.match(r"^ {0,3}\$\$", line):
            single = re.match(r"^ {0,3}\$\$[\s\S]+\$\$[ \t]*$", line) and len(line.strip()) > 2
            buf = [line]
            i += 1
            if not single:
                while i < n:
                    buf.append(lines[i])
                    if re.search(r"\$\$[ \t]*$", lines[i]):
                        i += 1
                        break
                    i += 1
            blocks.append(("math", "\n".join(buf).strip()))
            continue
        # 2b. \[ ... \]
        if re.match(r"^ {0,3}\\\[\s*$", line):
            buf = [line]
            i += 1
            while i < n:
                buf.append(lines[i])
                if re.search(r"\\\][ \t]*$", lines[i]):
                    i += 1
                    break
                i += 1
            blocks.append(("math", "\n".join(buf).strip()))
            continue
        # 3. <details>
        if re.match(r"^ {0,3}<details\b", line, re.I):
            buf = [line]
            i += 1
            if "</details>" not in line:
                while i < n:
                    buf.append(lines[i])
                    if "</details>" in lines[i]:
                        i += 1
                        break
                    i += 1
            blocks.append(("details", "\n".join(buf).strip()))
            continue
        # 4. heading
        h = HEADING_RE.match(line)
        if h:
            blocks.append(("heading%d" % len(h.group(1)), line.strip()))
            i += 1
            continue
        # 5. hr
        if HR_RE.match(line):
            blocks.append(("hr", line.strip()))
            i += 1
            continue
        # 6. quote
        if line.startswith(">") or line.lstrip().startswith(">") and not line.strip().startswith("```"):
            if re.match(r"^ {0,3}>", line):
                buf = [line]
                i += 1
                while i < n and lines[i].strip() and (re.match(r"^ {0,3}>", lines[i]) or not HEADING_RE.match(lines[i])):
                    if not re.match(r"^ {0,3}>", lines[i]) and (FENCE_RE.match(lines[i]) or HR_RE.match(lines[i])):
                        break
                    buf.append(lines[i])
                    i += 1
                blocks.append(("quote", "\n".join(buf).strip()))
                continue
        # 7. table
        if TABLE_RE.match(line) and i + 1 < n and re.match(r"^ {0,3}\|?[\s:-]+\|", lines[i + 1]):
            buf = [line]
            i += 1
            while i < n and lines[i].strip() and "|" in lines[i]:
                buf.append(lines[i])
                i += 1
            blocks.append(("table", "\n".join(buf).strip()))
            continue
        # 8. list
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
                if LIST_RE.match(cur) or re.match(r"^ {2,}|\t", cur):
                    buf.append(cur)
                    i += 1
                    continue
                buf.append(cur)
                i += 1
            blocks.append(("list", "\n".join(buf).strip()))
            continue
        # 9. paragraph
        buf = [line]
        i += 1
        while i < n:
            cur = lines[i]
            if not cur.strip():
                break
            if (
                FENCE_RE.match(cur)
                or HEADING_RE.match(cur)
                or HR_RE.match(cur)
                or re.match(r"^ {0,3}>", cur)
                or re.match(r"^ {0,3}\$\$", cur)
                or re.match(r"^ {0,3}\\\[\s*$", cur)
                or re.match(r"^ {0,3}<details\b", cur, re.I)
                or LIST_RE.match(cur)
                or (TABLE_RE.match(cur) and i + 1 < n and re.match(r"^ {0,3}\|?[\s:-]+\|", lines[i + 1]))
            ):
                break
            buf.append(cur)
            i += 1
        blocks.append(("paragraph", "\n".join(buf).strip()))
    return blocks


def check_pair(zh_path: Path, en_path: Path):
    zh = split_blocks(zh_path.read_text(encoding="utf-8"))
    en = split_blocks(en_path.read_text(encoding="utf-8"))
    problems = []
    if len(zh) != len(en):
        problems.append(f"块数不一致：中文 {len(zh)} 块 / 英文 {len(en)} 块")
    for idx, (b1, b2) in enumerate(zip(zh, en)):
        k1, t1 = b1
        k2, t2 = b2
        if k1 != k2:
            problems.append(f"第 {idx + 1} 个块的类型不一致：中文={k1}，英文={k2}（中文开头：{t1[:40]!r}）")
            continue
        if k1 in ("code", "math"):
            if t1 != t2:
                problems.append(f"第 {idx + 1} 个 {k1} 块文本不一致（应逐字相同）")
        elif k1 == "details":
            # <details> 折叠块：标题/文字可翻译，但里面的代码块必须相同——按行数粗查
            if len(t1.splitlines()) != len(t2.splitlines()):
                problems.append(f"第 {idx + 1} 个 details 块行数不一致（中文 {len(t1.splitlines())} / 英文 {len(t2.splitlines())}）")
    return problems


def main():
    args = sys.argv[1:]
    if not args:
        print(__doc__)
        sys.exit(2)
    targets = []
    if len(args) == 2 and args[0].endswith(".md") and args[1].endswith(".md"):
        targets = [(Path(args[0]), Path(args[1]))]
    else:
        d = Path(args[0])
        for f in sorted(d.glob("*.md")):
            if f.name.endswith(".en.md"):
                continue
            en = f.with_suffix(".en.md")
            targets.append((f, en))
    bad = 0
    for zh_path, en_path in targets:
        if not en_path.exists():
            print(f"[缺失] {en_path} 不存在（{zh_path.name} 有中文版但没有英文版）")
            bad += 1
            continue
        problems = check_pair(zh_path, en_path)
        if problems:
            bad += 1
            print(f"[不齐] {zh_path.name}：")
            for p in problems:
                print(f"    - {p}")
        else:
            print(f"[对齐] {zh_path.name}（{len(split_blocks(zh_path.read_text(encoding='utf-8')))} 块）")
    if bad:
        print(f"\n{bad} 个页面未对齐")
        sys.exit(1)
    print("\n全部页面对齐")


if __name__ == "__main__":
    main()
