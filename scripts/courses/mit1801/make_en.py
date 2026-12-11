"""MIT 18.01SC 英文原文页（<pageId>.en.md）生成工具。

英文页与中文页逐块对应：标题层级、$$ 公式块、段落结构 1-to-1，供前端
alignBilingualBlocks「上英下中」对照渲染（相同的公式块只展示一次）。

用法：
  python3 scripts/courses/mit1801/make_en.py work <files...>   # 导出待译块到 .staging/mit1801-en/
  python3 scripts/courses/mit1801/make_en.py assemble          # 从 .staging/mit1801-en/*.en.json 组装并校验
块类型与 src/client/bilingual.ts 的 splitMdBlocks 保持一致。
"""

import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "../../.."))
OUT = os.path.join(ROOT, "content/courses/mit-1801")
WORK = os.path.join(ROOT, ".staging/mit1801-en")

FENCE_RE = re.compile(r"^ {0,3}(`{3,}|~{3,})")
HEADING_RE = re.compile(r"^ {0,3}(#{1,6})\s+")
HR_RE = re.compile(r"^ {0,3}(?:[-*_]\s*){3,}$")
LIST_RE = re.compile(r"^ {0,3}(?:[-*+]|\d+[.)])\s+")
TABLE_RE = re.compile(r"^ {0,3}\|.*\|")


def split_blocks(md):
    """与 src/client/bilingual.ts splitMdBlocks 相同的顶层分块。"""
    lines = md.replace("\r\n?", "\n").split("\n")
    blocks, i, n = [], 0, len(lines)
    while i < n:
        line = lines[i]
        if not line.strip():
            i += 1
            continue
        fence = FENCE_RE.exec(line) if False else FENCE_RE.match(line)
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
            blocks.append(("code", "\n".join(buf)))
            continue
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
            blocks.append(("math", "\n".join(buf)))
            continue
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
            blocks.append(("details", "\n".join(buf)))
            continue
        h = HEADING_RE.match(line)
        if h:
            blocks.append(("heading", line))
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
                if LIST_RE.match(cur) or re.match(r"^ {2,}|\t", cur):
                    buf.append(cur)
                    i += 1
                    continue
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
            if (FENCE_RE.match(cur) or HEADING_RE.match(cur) or HR_RE.match(cur)
                    or re.match(r"^ {0,3}>", cur) or re.match(r"^ {0,3}\$\$", cur)
                    or re.match(r"^ {0,3}<details\b", cur, re.I) or LIST_RE.match(cur)
                    or (TABLE_RE.match(cur) and i + 1 < n and re.match(r"^ {0,3}\|?[\s:-]+\|", lines[i + 1]))):
                break
            buf.append(cur)
            i += 1
        blocks.append(("paragraph", "\n".join(buf)))
    return blocks


INTRO_EN = {
    "notes": ("This page contains the session notes of MIT OpenCourseWare 18.01SC, one section per lecture clip "
              "video in this item; the Chinese translation below is ours. The original PDFs are linked at the "
              "bottom of the page, © MIT OpenCourseWare, CC BY-NC-SA 4.0. The original figures are not "
              "reproduced here; they are described in words instead."),
    "examples": ("This page contains a Worked Example of MIT OpenCourseWare 18.01SC together with its official "
                 "solution; the Chinese translation below is ours. The original PDFs are linked at the bottom of "
                 "the page, © MIT OpenCourseWare, CC BY-NC-SA 4.0. Try the problem yourself before unfolding the "
                 "solution."),
    "psets": ("This page contains the problems assigned for this problem set of MIT OpenCourseWare 18.01SC, from "
              "the 18.01 Exercises by David Jerison and Arthur Mattuck, together with the official solutions; the "
              "Chinese translation below is ours. Problem numbers follow the original booklet so you can check "
              "against the PDFs linked at the bottom of the page, © MIT OpenCourseWare, CC BY-NC-SA 4.0. "
              "Do a section on your own before unfolding the solutions."),
    "exams": ("This page contains an exam of MIT OpenCourseWare 18.01SC together with the official solutions; the "
              "Chinese translation below is ours. The original PDFs are linked at the bottom of the page, "
              "© MIT OpenCourseWare, CC BY-NC-SA 4.0."),
}


def page_type(pid):
    if pid == "guide":
        return "guide"
    if pid.endswith("-notes"):
        return "notes"
    if pid.endswith("-examples"):
        return "examples"
    if pid.startswith("ps"):
        return "psets"
    return "exams"


LABELS_EN = json.load(open(os.path.join(WORK, "text-labels-en.json"), encoding="utf8"))


def translate_math(text):
    """把公式块 \text{…} 里的中文标签换成英文；无中文则原样返回。"""
    if not re.search(r"[\u4e00-\u9fff]", text):
        return text

    def sub(m):
        inner = m.group(1)
        return "\\text{" + LABELS_EN.get(inner, inner) + "}"

    out = re.sub(r"\\text\{([^}]*)\}", sub, text)
    return out



def cmd_work(fnames):
    os.makedirs(WORK, exist_ok=True)
    for fn in fnames:
        base = fn[:-3] if fn.endswith(".md") else fn
        zh = open(os.path.join(OUT, base + ".md"), encoding="utf8").read()
        blocks = split_blocks(zh)
        job = {"pageId": base, "type": page_type(base), "blocks": [
            {"i": i, "kind": k, "text": t} for i, (k, t) in enumerate(blocks)]}
        open(os.path.join(WORK, base + ".job.json"), "w", encoding="utf8").write(
            json.dumps(job, ensure_ascii=False, indent=1))
        print("work", base, len(blocks), "blocks")


def load_en(base):
    p = os.path.join(WORK, base + ".en.json")
    if not os.path.exists(p):
        return None
    return json.load(open(p, encoding="utf8"))


def math_inventory(text):
    """提取一个块里的 $$ 公式段（有序）和行内 $…$ 段（无序比较用）。"""
    disp = re.findall(r"\$\$[\s\S]*?\$\$", text)
    rest = re.sub(r"\$\$[\s\S]*?\$\$", "", text)
    inline = re.findall(r"\$[^$\n]+\$", rest)
    return disp, inline


def assemble_one(base, write=True):
    """组装并校验单页英文版。返回 (块数, [错误])；无错误且 write 时落盘 .en.md。"""
    zh = open(os.path.join(OUT, base + ".md"), encoding="utf8").read()
    zb = split_blocks(zh)
    en = load_en(base)
    if not en:
        return len(zb), [f"{base} 缺 .en.json"]
    errs = []
    parts = []
    overridden = set()
    for i, (k, t) in enumerate(zb):
        if k in ("math", "hr"):
            v = en.get(str(i)) if k == "math" else None
            if v is not None:
                overridden.add(i)
            parts.append(v if v is not None else translate_math(t))
        elif k == "code":
            parts.append(t)
        else:
            v = en.get(str(i))
            if v is None:
                errs.append(f"{base} block {i} ({k}) 无英文")
                v = ""
            parts.append(v)
    out = "\n\n".join(parts) + "\n"
    eb = split_blocks(out)
    # 校验 1：块类型序列一致
    if [k for k, _ in eb] != [k for k, _ in zb]:
        errs.append(f"{base} 块类型序列不一致: {[k for k, _ in eb]} vs {[k for k, _ in zb]}")
        return len(zb), errs
    for j, ((ek, et), (zk, zt)) in enumerate(zip(eb, zb)):
        if ek == "math":
            if et != zt and j not in overridden and et != translate_math(zt):
                errs.append(f"{base} 公式块 {j} 被改动")
            if re.search(r"[\u4e00-\u9fff]", et):
                errs.append(f"{base} 公式块 {j} 残留中文标签")
            continue
        if ek in ("code", "hr"):
            continue
        # 校验 2：散文块里的公式必须原样保留（\text 标签按映射译成英文后比较）
        zdisp, zinline = math_inventory(zt)
        edisp, einline = math_inventory(et)
        if [translate_math(d) for d in zdisp] != edisp:
            errs.append(f"{base} block {j} ({ek}) $$ 公式段不一致")
        if sorted(translate_math(s) for s in zinline) != sorted(einline):
            errs.append(f"{base} block {j} ({ek}) 行内公式段不一致: {sorted(zinline)[:3]} vs {sorted(einline)[:3]}")
    if re.search(r"[\u4e00-\u9fff]", out):
        zhleft = re.findall(r"[\u4e00-\u9fff]+", out)
        errs.append(f"{base} 英文页残留中文: {zhleft[:5]}")
    if not errs and write:
        open(os.path.join(OUT, base + ".en.md"), "w", encoding="utf8").write(out)
    return len(zb), errs


def cmd_assemble(fnames=None):
    if fnames:
        total = 0
        all_errs = []
        for base in fnames:
            n, errs = assemble_one(base)
            total += n
            all_errs += errs
        print(f"check {len(fnames)} 篇 {total} 块，错误 {len(all_errs)} 条")
        for e in all_errs[:60]:
            print("  !", e)
        return 1 if all_errs else 0
    zh_files = sorted(f for f in os.listdir(OUT) if f.endswith(".md") and not f.endswith(".en.md"))
    made, missing, errs = [], [], []
    for f in zh_files:
        base = f[:-3]
        if not os.path.exists(os.path.join(WORK, base + ".en.json")):
            missing.append(base)
            continue
        n, e = assemble_one(base)
        if e:
            errs += e
        else:
            made.append(base)
    print(f"组装 {len(made)} 篇；缺英文 {len(missing)} 篇")
    if missing:
        print("  缺:", " ".join(missing[:20]), "..." if len(missing) > 20 else "")
    if errs:
        print(f"错误 {len(errs)} 条:")
        for e in errs[:40]:
            print("  !", e)
        return 1
    return 0


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "assemble"
    if cmd == "work":
        cmd_work(sys.argv[2:])
    elif cmd == "assemble":
        sys.exit(cmd_assemble())
    elif cmd == "check":
        sys.exit(cmd_assemble(sys.argv[2:]))
    else:
        print(__doc__)
