#!/usr/bin/env python3
"""单对双语页自检（供批量生产时逐页跑）：块类型序列、公式块逐字相同、$ 配平、免责声明。

用法：python3 scripts/courses/<course>/pair_check.py <course-dir> <页id>
例如：python3 scripts/courses/signals-and-systems-avo/pair_check.py signals-and-systems-avo lec04
      python3 scripts/courses/cs149/pair_check.py cs149 lec03
页源文件在 scripts/courses/<course>/notes/<页id>.md 与 <页id>.en.md。
"""
import re
import sys

COURSE = sys.argv[1]
PID = sys.argv[2]
HERE = __file__.rsplit("/", 1)[0]
BASE = f"{HERE}/notes/{PID}"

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


bad = 0
zh_path, en_path = BASE + ".md", BASE + ".en.md"
try:
    zh = open(zh_path, encoding="utf8").read()
    en = open(en_path, encoding="utf8").read()
except FileNotFoundError as e:
    print("FAIL 缺文件:", e)
    sys.exit(1)

zb, eb = split_md_blocks(zh), split_md_blocks(en)
if [b[0] for b in zb] != [b[0] for b in eb]:
    print(f"FAIL 块类型序列不一致")
    for i, (a, b) in enumerate(zip([x[0] for x in zb], [x[0] for x in eb])):
        if a != b:
            print(f"  第 {i} 块：zh={a} en={b}")
            break
    if len(zb) != len(eb):
        print(f"  块数 zh={len(zb)} en={len(eb)}")
    bad += 1
zh_heads = [(b[1]) for b in zb if b[0] == "heading"]
en_heads = [(b[1]) for b in eb if b[0] == "heading"]
if zh_heads != en_heads:
    print(f"FAIL 标题层级序列不一致 zh={zh_heads} en={en_heads}")
    bad += 1
norm = lambda s: re.sub(r"\s+", " ", s.strip())
zm = [b[2] for b in zb if b[0] == "math"]
em = [b[2] for b in eb if b[0] == "math"]
if len(zm) != len(em):
    print(f"FAIL 公式块数不一致 zh={len(zm)} en={len(em)}")
    bad += 1
for i, (a, b) in enumerate(zip(zm, em)):
    if norm(a) != norm(b):
        print(f"FAIL 第 {i + 1} 个公式块不逐字相同：\n  zh: {norm(a)[:100]}\n  en: {norm(b)[:100]}")
        bad += 1
for name, t in (("zh", zh), ("en", en)):
    if t.count("$$") % 2 != 0:
        print(f"FAIL {name}: $$ 不配平")
        bad += 1
    seg = re.sub(r"\$\$[\s\S]*?\$\$", " ", t).replace("\\$", "")
    if seg.count("$") % 2 != 0:
        print(f"FAIL {name}: 行内 $ 不配平")
        bad += 1
    if re.search(r"[⎡⎣⎢⎤⎦⎥⎨⎬\uf0b1\uf0b2\uf0b3]", t):
        print(f"FAIL {name}: 残留裸 Unicode 数学括号")
        bad += 1
for para in re.split(r"\n\s*\n", en):
    if len(para) > 60 and len(re.findall(r"[\u4e00-\u9fff]", para)) > len(para) * 0.3:
        print(f"FAIL en: 疑似整段中文 {para[:40]!r}")
        bad += 1
for bad_math in re.findall(r"\\text\{[^}]*[\u4e00-\u9fff][^}]*\}", en):
    print(f"FAIL en: 公式里残留中文 {bad_math!r}")
    bad += 1
if not re.search(r"^# ", zh, re.M) or not re.search(r"^# ", en, re.M):
    print("FAIL 缺 H1 标题")
    bad += 1
if len(zh.encode("utf8")) < 3000:
    print(f"WARN zh 偏薄（{len(zh.encode('utf8'))} 字节）")
if "本页是" not in zh and "MIT 开放式课程" not in zh:
    print("WARN zh 缺免责声明")
if "unofficial" not in en and "original" not in en:
    print("WARN en 缺免责声明")

if bad == 0:
    print(f"OK {PID}：{len(zb)} 块对齐、{len(zm)} 个共享公式块、zh {len(zh.encode())}B / en {len(en.encode())}B")
sys.exit(1 if bad else 0)
