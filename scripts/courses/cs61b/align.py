"""校验中文页 <id>.md 和英文页 <id>.en.md 是否逐块对齐（三档语言系统的「上一段落英文、下一段落中文」要求）。

用法（在仓库根目录）：
    python3 scripts/courses/cs61b/align.py book          # 校验 book/ 下的章节
    python3 scripts/courses/cs61b/align.py book hw proj  # 校验多组
    python3 scripts/courses/cs61b/align.py --dir content/courses/cs61b  # 校验构建产物目录

对齐口径（和 src/client/bilingual.ts 的 splitMdBlocks 同一套分块规则）：
- 标题：个数相同、层级相同（顺序配对）；
- 代码块 / 独立公式：个数相同，内容一致（折叠空白后）；
- 其他块（段落、列表、表格、引用、分割线、折叠块）：类型序列一致；
- 图片：两边出现的图片 URL 依次相同。
两边都先过 build.py 的 gitbook() 转换再比较，和构建产物的口径一致。
"""

import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "../../.."))
sys.path.insert(0, HERE)
from build import gitbook  # noqa: E402

FENCE_RE = re.compile(r"^ {0,3}(`{3,}|~{3,})")
HEADING_RE = re.compile(r"^ {0,3}(#{1,6})\s+")
HR_RE = re.compile(r"^ {0,3}(?:[-*_]\s*){3,}$")
LIST_RE = re.compile(r"^ {0,3}(?:[-*+]|\d+[.)])\s+")
TABLE_RE = re.compile(r"^ {0,3}\|.*\|")
IMG_RE = re.compile(r'src="([^"]+)"|!\[[^\]]*\]\(([^)]+)\)')


def split_blocks(md):
    """(类型, 文本) 列表；类型同 bilingual.ts：heading/code/math/table/list/quote/hr/details/paragraph。"""
    lines = md.replace("\r\n?", "\n").split("\n")
    blocks = []
    i, n = 0, len(lines)
    while i < n:
        line = lines[i]
        if not line.strip():
            i += 1
            continue
        if FENCE_RE.match(line):
            buf = [line]
            i += 1
            while i < n:
                buf.append(lines[i])
                if re.match(r"^ {0,3}`{3,}[ \t]*$", lines[i]) or re.match(r"^ {0,3}~{3,}[ \t]*$", lines[i]):
                    i += 1
                    break
                i += 1
            blocks.append(("code", "\n".join(buf)))
            continue
        if re.match(r"^ {0,3}\$\$", line):
            buf = [line]
            single = bool(re.match(r"^ {0,3}\$\$.*\$\$\s*$", line)) and len(line.strip()) > 2
            i += 1
            if not single:
                while i < n:
                    buf.append(lines[i])
                    if re.match(r".*\$\$\s*$", lines[i]):
                        i += 1
                        break
                    i += 1
            blocks.append(("math", "\n".join(buf)))
            continue
        if re.match(r"^ {0,3}\\\[\s*$", line):
            buf = [line]
            i += 1
            while i < n:
                buf.append(lines[i])
                if re.match(r".*\\\]\s*$", lines[i]):
                    i += 1
                    break
                i += 1
            blocks.append(("math", "\n".join(buf)))
            continue
        if re.search(r"<details\b", line, re.I):
            buf = [line]
            i += 1
            while i < n:
                buf.append(lines[i])
                if re.search(r"</details>", lines[i], re.I):
                    i += 1
                    break
                i += 1
            blocks.append(("details", "\n".join(buf)))
            continue
        h = HEADING_RE.match(line)
        if h:
            blocks.append(("heading", (len(h.group(1)), line)))
            i += 1
            continue
        if HR_RE.match(line):
            blocks.append(("hr", line))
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
            blocks.append(("quote", "\n".join(buf)))
            continue
        if TABLE_RE.match(line) and i + 1 < n and re.match(r"^ {0,3}\|?[\s:-]+\|", lines[i + 1]):
            buf = [line]
            i += 1
            while i < n and lines[i].strip() and "|" in lines[i]:
                buf.append(lines[i])
                i += 1
            blocks.append(("table", "\n".join(buf)))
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
            blocks.append(("list", "\n".join(buf)))
            continue
        buf = [line]
        i += 1
        while i < n:
            cur = lines[i]
            if not cur.strip():
                break
            if FENCE_RE.match(cur) or HEADING_RE.match(cur) or HR_RE.match(cur) or re.match(r"^ {0,3}>", cur) \
                    or re.match(r"^ {0,3}\$\$", cur) or re.match(r"^ {0,3}\\\[\s*$", cur) or re.search(r"<details\b", cur, re.I) \
                    or LIST_RE.match(cur) or (TABLE_RE.match(cur) and i + 1 < n and re.match(r"^ {0,3}\|?[\s:-]+\|", lines[i + 1])):
                break
            buf.append(cur)
            i += 1
        blocks.append(("paragraph", "\n".join(buf)))
    return blocks


def norm(s):
    if isinstance(s, tuple):
        s = s[1]
    return re.sub(r"\s+", " ", s).strip()


def images(md):
    return [m.group(1) or m.group(2) for m in IMG_RE.finditer(md)]


def check(zh_path, en_path):
    """→ 问题列表（空 = 对齐）。"""
    zh = gitbook(open(zh_path, encoding="utf8").read())
    en = gitbook(open(en_path, encoding="utf8").read())
    zb, eb = split_blocks(zh), split_blocks(en)
    problems = []
    # 1. 标题序列
    zh_h = [(t[0], t[1]) for k, t in zb if k == "heading"]
    en_h = [(t[0], t[1]) for k, t in eb if k == "heading"]
    if len(zb) == len(eb):
        pass  # 逐块对齐时下面统一查
    if [l for l, _ in zh_h] != [l for l, _ in en_h]:
        for i, (z, e) in enumerate(zip(zh_h, en_h)):
            if z[0] != e[0]:
                problems.append(f"标题 #{i + 1} 层级不同：zh {z[0]}「{z[1][:30]}」 vs en {e[0]}「{e[1][:30]}」")
                break
        if len(zh_h) != len(en_h):
            problems.append(f"标题数不同：zh {len(zh_h)}（{zh_h[-1][1][:40] if zh_h else '∅'} 结尾）vs en {len(en_h)}（{en_h[-1][1][:40] if en_h else '∅'} 结尾）")
    # 2. 逐块类型序列（块数不同时先用最长公共子序列定位插入/删除点）
    import difflib

    if len(zb) != len(eb):
        problems.append(f"总块数不同：zh {len(zb)} vs en {len(eb)}")
        sm = difflib.SequenceMatcher(a=[z[0] for z in zb], b=[e[0] for e in eb], autojunk=False)
        for tag, i1, i2, j1, j2 in sm.get_opcodes():
            if tag == "equal":
                continue
            zs = " | ".join(f"{k}:{norm(v)[:30]}" for k, v in zb[i1:min(i2, i1 + 2)])
            es = " | ".join(f"{k}:{norm(v)[:30]}" for k, v in eb[j1:min(j2, j1 + 2)])
            problems.append(f"    [{tag}] zh#{i1 + 1}「{zs}」 vs en#{j1 + 1}「{es}」")
    else:
        for i, (z, e) in enumerate(zip(zb, eb)):
            if z[0] != e[0]:
                problems.append(f"第 {i + 1} 块类型不同：zh {z[0]}「{norm(z[1])[:40]}」 vs en {e[0]}「{norm(e[1])[:40]}」")
            elif z[0] == "code" and norm(z[1]) != norm(e[1]):
                problems.append(f"第 {i + 1} 个代码块内容不同：zh「{norm(z[1])[:50]}」 vs en「{norm(e[1])[:50]}」")
            elif z[0] == "math" and norm(z[1]) != norm(e[1]):
                problems.append(f"第 {i + 1} 个公式不同：zh「{norm(z[1])[:50]}」 vs en「{norm(e[1])[:50]}」")
    # 3. 图片
    zi, ei = images(zh), images(en)
    if zi != ei:
        problems.append(f"图片不同：zh {len(zi)} 张 vs en {len(ei)} 张" +
                        (f"，第一处差异 zh「{[x for x in zi if x not in ei][:1]}」" if zi != ei else ""))
    return problems


def run_dir(d, ext_pair=(".md", ".en.md")):
    bad = 0
    total = 0
    for f in sorted(os.listdir(d)):
        if not f.endswith(ext_pair[0]) or f.endswith(ext_pair[1]):
            continue
        zh_path = os.path.join(d, f)
        en_path = os.path.join(d, f[:-3] + ext_pair[1])
        if not os.path.exists(en_path):
            print(f"{f}: ✗ 缺少 {f[:-3] + ext_pair[1]}")
            bad += 1
            continue
        total += 1
        problems = check(zh_path, en_path)
        if problems:
            bad += 1
            print(f"{f}: ✗")
            for p in problems[:6]:
                print(f"    {p}")
    print(f"{d}: {total} 对中英文件，{bad} 对未对齐")
    return bad


def check_statement(zh, en):
    """题面 statement / statementEn 的逐块对齐检查：→ 问题列表（空 = 对齐）。"""
    zb, eb = split_blocks(zh), split_blocks(en)
    problems = []
    if len(zb) != len(eb):
        problems.append(f"块数不同：zh {len(zb)} vs en {len(eb)}")
        import difflib

        sm = difflib.SequenceMatcher(a=[z[0] for z in zb], b=[e[0] for e in eb], autojunk=False)
        for tag, i1, i2, j1, j2 in sm.get_opcodes():
            if tag == "equal":
                continue
            zs = " | ".join(f"{k}:{norm(v)[:36]}" for k, v in zb[i1:min(i2, i1 + 2)])
            es = " | ".join(f"{k}:{norm(v)[:36]}" for k, v in eb[j1:min(j2, j1 + 2)])
            problems.append(f"  [{tag}] zh#{i1 + 1}「{zs}」 vs en#{j1 + 1}「{es}」")
    for i, (z, e) in enumerate(zip(zb, eb)):
        if z[0] != e[0]:
            problems.append(f"第 {i + 1} 块类型不同：zh {z[0]} vs en {e[0]}")
        elif z[0] == "code" and norm(z[1]) != norm(e[1]):
            problems.append(f"第 {i + 1} 个代码块内容不同")
    return problems


def run_statements():
    """校验 content/oj/assignments/cs61b/*/assignment.json 里每道题的 statement / statementEn。"""
    import glob
    import json as _json

    bad = total = 0
    for f in sorted(glob.glob(os.path.join(ROOT, "content/oj/assignments/cs61b/*/assignment.json"))):
        d = _json.load(open(f, encoding="utf8"))
        for p in d["problems"]:
            total += 1
            problems = check_statement(p["statement"], p.get("statementEn") or "")
            if problems:
                bad += 1
                print(f"{d['id']}/{p['id']}: ✗")
                for x in problems[:5]:
                    print(f"    {x}")
    print(f"题面：{total} 道，{bad} 道未对齐")
    return bad


if __name__ == "__main__":
    if "--dir" in sys.argv:
        run_dir(sys.argv[sys.argv.index("--dir") + 1])
        sys.exit()
    if sys.argv[1:] == ["stmt"]:
        sys.exit(1 if run_statements() else 0)
    bad = 0
    for sub in sys.argv[1:]:
        bad += run_dir(os.path.join(HERE, sub))
    sys.exit(1 if bad else 0)
