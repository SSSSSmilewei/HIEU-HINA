#!/usr/bin/env python3
"""njuse 讲义页双语咬合自检（每写完一对页就跑一次；最终以 verify.ts 的真实 alignBilingualBlocks 为准）。

用法：python3 scripts/courses/njuse/pair_check.py <页id> [<页id> ...]
检查（zh = pages/<id>.md，en = pages/<id>.en.md）：
  1. 块类型序列一致（标题带层级，代码/公式/表格/列表/引用/段落/hr/details）；
  2. 代码块、公式块逐字相同（trim 后）——双语渲染时共享块只显示一次；
  3. 中文页 ≥3500 字节、无一级标题；英文页零残留中文（代码/公式块除外）；
  4. $ 定界符配平（剥掉代码块后：$$ 偶数个、行内 $ 偶数个）；首块是免责声明引用块。
"""
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
PAGES = HERE / "pages"

ZH_DISCLAIMER_KEY = "海纳协会"
EN_DISCLAIMER_KEY = "HIANA Association"

FENCE_RE = re.compile(r"^ {0,3}(`{3,}|~{3,})")
HEADING_RE = re.compile(r"^ {0,3}(#{1,6})\s+")
HR_RE = re.compile(r"^ {0,3}(?:[-*_]\s*){3,}$")
LIST_RE = re.compile(r"^ {0,3}(?:[-*+]|\d+[.)])\s+")
TABLE_RE = re.compile(r"^ {0,3}\|.*\|")


def split_md_blocks(md: str):
    """src/client/bilingual.ts splitMdBlocks 的 Python 复刻（本课程页面用到的块类型）。"""
    lines = md.replace("\r\n?", "\n").replace("\r\n", "\n").split("\n")
    blocks = []
    i, n = 0, len(lines)
    while i < n:
        line = lines[i]
        if not line.strip():
            i += 1
            continue
        fence = FENCE_RE.match(line)
        if fence:
            ch, ln = fence.group(1)[0], len(fence.group(1))
            close = re.compile(r"^ {0,3}%s{%d,}[ \t]*$" % (ch, ln))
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
        if re.match(r"^ {0,3}\$\$", line):
            buf = [line]
            single = re.match(r"^ {0,3}\$\$.+\$\$[ \t]*$", line) and len(line.strip()) > 4
            i += 1
            if not single:
                while i < n:
                    buf.append(lines[i])
                    if re.search(r"\$\$[ \t]*$", lines[i]):
                        i += 1
                        break
                    i += 1
            blocks.append(("math", 0, "\n".join(buf)))
            continue
        if re.match(r"^ {0,3}<details\b", line, re.I):
            buf = [line]
            i += 1
            while i < n and not re.search(r"</details>", lines[i - 1], re.I):
                buf.append(lines[i])
                i += 1
            blocks.append(("details", 0, "\n".join(buf)))
            continue
        h = HEADING_RE.match(line)
        if h:
            blocks.append(("heading", len(h.group(1)), line))
            i += 1
            continue
        if HR_RE.match(line):
            blocks.append(("hr", 0, line))
            i += 1
            continue
        if re.match(r"^ {0,3}>", line):
            buf = [line]
            i += 1
            while i < n and lines[i].strip() and (re.match(r"^ {0,3}>", lines[i]) or not HEADING_RE.match(lines[i])):
                if not re.match(r"^ {0,3}>", lines[i]) and (FENCE_RE.match(lines[i]) or HR_RE.match(lines[i])):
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
                if LIST_RE.match(cur) or re.match(r"^ {2,}|\t", cur):
                    buf.append(cur)
                    i += 1
                    continue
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
            if (
                FENCE_RE.match(cur)
                or HEADING_RE.match(cur)
                or HR_RE.match(cur)
                or re.match(r"^ {0,3}>", cur)
                or re.match(r"^ {0,3}\$\$", cur)
                or re.match(r"^ {0,3}<details\b", cur, re.I)
                or LIST_RE.match(cur)
                or (TABLE_RE.match(cur) and i + 1 < n and re.match(r"^ {0,3}\|?[\s:-]+\|", lines[i + 1]))
            ):
                break
            buf.append(cur)
            i += 1
        blocks.append(("paragraph", 0, "\n".join(buf)))
    return blocks


def check(pid: str) -> int:
    zh_path, en_path = PAGES / f"{pid}.md", PAGES / f"{pid}.en.md"
    bad = 0
    if not zh_path.exists():
        print(f"✗ {pid}: 缺 {zh_path.name}")
        return 1
    if not en_path.exists():
        print(f"✗ {pid}: 缺 {en_path.name}")
        return 1
    zh, en = zh_path.read_text(encoding="utf-8"), en_path.read_text(encoding="utf-8")
    bz, be = split_md_blocks(zh), split_md_blocks(en)
    kinds_zh = [(k, d) for k, d, _ in bz]
    kinds_en = [(k, d) for k, d, _ in be]
    if kinds_zh != kinds_en:
        bad += 1
        print(f"✗ {pid}: 块类型序列不一致 zh={kinds_zh} en={kinds_en}")
    cz = [t.strip() for k, _, t in bz if k in ("code", "math")]
    ce = [t.strip() for k, _, t in be if k in ("code", "math")]
    if cz != ce:
        bad += 1
        for a, b in zip(cz, ce):
            if a != b:
                print(f"✗ {pid}: 共享块不逐字相同\n  zh={a[:100]!r}\n  en={b[:100]!r}")
                break
        if len(cz) != len(ce):
            print(f"✗ {pid}: 共享块数量 zh={len(cz)} en={len(ce)}")
    size = zh_path.stat().st_size
    if size < 3500:
        bad += 1
        print(f"✗ {pid}: 中文正文仅 {size} 字节（<3500）")
    if any(k == "heading" and d == 1 for k, d, _ in bz):
        bad += 1
        print(f"✗ {pid}: 中文页出现一级标题")
    for side, blocks, key in (("zh", bz, ZH_DISCLAIMER_KEY), ("en", be, EN_DISCLAIMER_KEY)):
        if not blocks or blocks[0][0] != "quote" or key not in blocks[0][2]:
            bad += 1
            print(f"✗ {pid}: {side} 首块不是含「{key}」的免责声明引用块")
    for side, md, blocks in (("zh", zh, bz), ("en", en, be)):
        stripped = "\n".join(t for k, _, t in blocks if k != "code")
        if stripped.count("$$") % 2:
            bad += 1
            print(f"✗ {pid}: {side} $$ 不配平")
        body = re.sub(r"\$\$.*?\$\$", "", stripped, flags=re.S)
        body = body.replace("$$", "")
        if body.count("$") % 2:
            bad += 1
            print(f"✗ {pid}: {side} 行内 $ 不配平")
    cjk_in_en = []
    for k, _, t in be:
        if k in ("code", "math"):
            continue
        found = re.findall(r"[\u4e00-\u9fff]+", t)
        if found:
            cjk_in_en.extend(found[:3])
    if cjk_in_en:
        bad += 1
        print(f"✗ {pid}: 英文页残留中文：{'、'.join(cjk_in_en[:6])}")
    if not bad:
        zc = len(zh)
        print(f"✓ {pid}: {size} 字节 / {len(bz)} 块 / 共享块 {len(cz)} / 英文 {len(en)} 字符")
    return bad


def main() -> None:
    if len(sys.argv) < 2:
        pids = sorted(p.stem[:-3] if p.name.endswith(".en.md") else p.stem for p in PAGES.glob("*.md"))
        pids = sorted(set(pids))
    else:
        pids = sys.argv[1:]
    bad = sum(check(pid) for pid in pids)
    print("全部通过" if not bad else f"{bad} 个问题")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
