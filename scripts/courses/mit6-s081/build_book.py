#!/usr/bin/env python3
"""xv6 教材（rev4，MIT 许可）→ 站内双语讲义页管线。

产出（可重跑）：
  content/courses/mit6-s081/book-01.md … book-12.md      中文（优先采用 FrankZn 社区译本，缺口标 [TRANSLATE_ME] 待补译）
  content/courses/mit6-s081/book-01.en.md … .en.md       英文官方原文（LaTeX 转换）
  .staging/course-cache/mit6-s081/book-report.json       逐章配对报告（TODO 数、孤块数、抽查清单），给补译子代理用

英文：mit-pdos/xv6-riscv-book（LaTeX）逐章转成 Markdown，忠实保留段落、列表、
代码块（lstlisting/verbatim）、表格（tabular）、脚注（转成行内注）与图（转成文字说明行）。
中文：FrankZn/xv6-riscv-book-Chinese 的 9 章社区译本按节/块与英文配对；
没有译本的章（第 5 缺页、第 9 睡眠与唤醒、第 11 日志）整章标 [TRANSLATE_ME]。
配对不上的块（结构漂移、rev2→rev4 改写）也标 [TRANSLATE_ME]，由子代理补译。
代码块在两种语言里逐字一致（判题对齐检查要求）。

运行：python3 scripts/courses/mit6-s081/build_book.py
"""
import json
import os
import re
import subprocess

REPO = os.path.dirname(os.path.abspath(__file__))
CACHE = os.path.join(REPO, "../../../.staging/course-cache/mit6-s081")
TEXDIR = os.path.join(CACHE, "xv6-riscv-book")
ZHDRIR = os.path.join(CACHE, "zh-frankzn")
OUT = os.path.join(REPO, "../../../content/courses/mit6-s081")

# (页面 id, tex 文件, FrankZn 译本文件或 None, 章节号, 中文章名, 译本切片 [(起点节号或 None, 终点节号或 None), ...])
# FrankZn 的译本基于 2020 版（9 章）；rev4 把「调度」拆成 调度+睡眠唤醒、「文件系统」拆成 文件系统+日志、
# 「陷阱」里的缺页小节独立成《缺页》章，并调整了小节顺序。切片按 2020 版小节号切。
CHAPTERS = [
    ("book-01", "unix.tex", "Chapter-1.md", 1, "操作系统接口", [(None, None)]),
    ("book-02", "first.tex", "Chapter-2.md", 2, "操作系统的组织", [(None, None)]),
    ("book-03", "mem.tex", "Chapter-3.md", 3, "页表", [(None, None)]),
    ("book-04", "trap.tex", "Chapter-4.md", 4, "陷阱与系统调用", [(None, "4.6"), ("4.7", None)]),
    ("book-05", "pgfault.tex", "Chapter-4.md", 5, "缺页", [("4.6", "4.7")]),
    ("book-06", "interrupt.tex", "Chapter-5.md", 6, "中断与设备驱动", [(None, None)]),
    ("book-07", "lock.tex", "Chapter-6.md", 7, "锁", [(None, None)]),
    ("book-08", "sched.tex", "Chapter-7.md", 8, "调度", [(None, "7.5")]),
    ("book-09", "sleep.tex", "Chapter-7.md", 9, "睡眠与唤醒", [("7.5", None)]),
    ("book-10", "fs.tex", "Chapter-8.md", 10, "文件系统", [(None, "8.4"), ("8.7", None)]),
    ("book-11", "log.tex", "Chapter-8.md", 11, "日志", [("8.4", "8.7")]),
    ("book-12", "lock2.tex", "Chapter-9.md", 12, "再探并发", [(None, None)]),
]

TODO = "[TRANSLATE_ME]"


# ---------------------------------------------------------------- LaTeX 解析

def strip_comments(text):
    out = []
    for line in text.split("\n"):
        if re.match(r"\s*%", line):
            continue
        out.append(line)
    return "\n".join(out)


def match_brace(s, i):
    """s[i] == '{'，返回与之配对的 '}' 的下标（含），不配对返回 -1"""
    if s[i] != "{":
        return -1
    depth = 0
    for j in range(i, len(s)):
        if s[j] == "{":
            depth += 1
        elif s[j] == "}":
            depth -= 1
            if depth == 0:
                return j
    return -1


def get_cmd(s, cmd):
    """提取 \\cmd{...}（含嵌套），返回 (内部文本, 结束下标)；没有返回 (None, -1)"""
    m = re.search(r"\\" + cmd + r"\s*\{", s)
    if not m:
        return None, -1
    start = m.end() - 1
    end = match_brace(s, start)
    if end < 0:
        return None, -1
    return s[start + 1:end], end


def clean_inline(t):
    """把一段 LaTeX 行内文本转成 Markdown。"""
    # 循环处理带嵌套的命令
    for _ in range(60):
        changed = False
        for cmd, fmt in [("footnote", "(Note: {})"), ("indextextx", "{}"), ("indextext", "*{}*"), ("texttt", "`{}`"),
                         ("emph", "*{}*"), ("textit", "*{}*"), ("textbf", "**{}**"), ("textcolor", "{}"),
                         ("textsc", "{}"), ("small", "{}"), ("footnotesize", "{}"), ("lstinline", "`{}`"),
                         ("indexcode", "`{}`"), ("fileref", "`{}`"), ("code", "`{}`"), ("note", "**NOTE:** {}"),
                         ("rtm", "**RTM:** {}"), ("mfk", "**MFK:** {}"), ("url", "{}"), ("citep", ""), ("citet", "")]:
            inner, end = get_cmd(t, cmd)
            if inner is not None:
                if cmd == "textcolor":  # \textcolor{red}{X} 两层：先吞颜色参数
                    _, end2_end = None, -1
                    rest = t[end + 1:]
                    m2 = re.match(r"\s*\{", rest)
                    if m2:
                        e2 = match_brace(rest, m2.end() - 1)
                        if e2 >= 0:
                            t = t[:t.index("\\" + cmd)] + rest[m2.end():e2] + rest[e2 + 1:]
                            changed = True
                            continue
                if cmd in ("citep", "citet"):
                    t = t[:t.index("\\" + cmd)] + t[end + 1:]
                else:
                    rep = fmt.replace("{}", inner)
                    idx = t.index("\\" + cmd)
                    t = t[:idx] + rep + t[end + 1:]
                changed = True
                break
        if not changed:
            break
    # \cite{...} / \index{...} / \label{...}：直接删除
    t = re.sub(r"~?\\cite[tp]?\{[^{}]*\}", "", t)
    t = re.sub(r"\\index\{[^{}]*\}", "", t)
    t = re.sub(r"\\label\{[^{}]*\}", "", t)
    # \ref{...} 兜底（正常情况调用方已按全书标签表替换完毕）
    t = re.sub(r"\\ref\{([^{}]+)\}", r"(\1)", t)
    t = re.sub(r"\\pageref\{[^{}]*\}", "", t)
    # \lineref{file:/pat/} / \linerefs{file:/p1/,/p2/} / 旧式多参
    t = re.sub(r"\\fileref\{([^{}]+)\}", r"`\1`", t)
    t = re.sub(r"\\lineref\{([^{}]+)\}\{([^{}]+)\}", r"`\1:\2`", t)
    t = re.sub(r"\\linerefs\{([^{}]+)\}\{([^{}]+)\}\{([^{}]+)\}", r"`\1:\2-\3`", t)
    t = re.sub(r"\\linerefs?\{([^:{}/]+/[^:{}]+):[^{}]*\}", r"(`\1`)", t)
    t = re.sub(r"\\linerefs?\{([^{}]+)\}", r"(`\1`)", t)
    # \href{url}{text}（text 与 url 相同时只留一份）
    t = re.sub(r"\\href\{([^{}]+)\}\{([^{}]*)\}", lambda m: m.group(1) if m.group(1) == m.group(2) else f"{m.group(2)} ({m.group(1)})", t)
    # 剩余转义与排版符号
    t = t.replace("~", " ").replace("\\ ", " ")
    t = t.replace("``", "“").replace("''", "”")
    t = t.replace("---", "—").replace("--", "–")
    t = t.replace("\\&", "&").replace("\\_", "_").replace("\\%", "%").replace("\\$", "$").replace("\\#", "#")
    t = re.sub(r"\{\\tt\s+([^{}]*)\}", r"`\1`", t)
    t = re.sub(r"\{\\bf\s+([^{}]*)\}", r"**\1**", t)
    t = re.sub(r"\{\\it\s+([^{}]*)\}", r"*\1*", t)
    t = re.sub(r"\{\\rm\s+([^{}]*)\}", r"\1", t)
    t = re.sub(r"\\verb'([^']*)'", r"`\1`", t)
    t = re.sub(r"\\item\s*", "", t)
    t = re.sub(r"\s*\$\\rightarrow\$\s*", " → ", t)
    t = t.replace("$\\times$", "×").replace("$^2$", "²").replace("$^{-1}$", "⁻¹")
    t = re.sub(r"\{([{}]*)\}", r"\1", t)  # 兜底去掉残余花括号
    t = re.sub(r"[ \t]{2,}", " ", t)
    t = re.sub(r"\\\\$", "", t)
    # 相邻的两个相同行内代码（\lstinline + \fileref 重复）：只留一个
    t = re.sub(r"`([^`]*)`\s*`\1`", r"`\1`", t)
    return t.strip()


def convert_table(rows_raw):
    """tabular 行 → markdown 表。rows_raw: [ '\\bf X & desc \\\\', ...]"""
    md_rows = []
    for i, r in enumerate(rows_raw):
        cells = [clean_inline(c) for c in r.split("&")]
        while cells and cells[-1] == "":
            cells.pop()
        if not cells or all(c == "" for c in cells):
            continue
        md_rows.append("| " + " | ".join(cells) + " |")
        if i == 0:
            md_rows.append("|" + "---|" * len(cells))
    if md_rows and not md_rows[1].startswith("|---"):
        md_rows.insert(1, "|" + "---|" * (md_rows[0].count("|") - 1))
    return md_rows


def parse_tex_chapter(tex, chno):
    """LaTeX 章节 → 块列表 [{kind, text, depth?}]。kind: heading/paragraph/code/table/list"""
    text = strip_comments(tex)
    lines = text.split("\n")
    blocks = []
    i = 0
    n = len(lines)

    # 第一遍：登记 \label{fig:*} 的顺序（源码顺序）→ 图编号
    fig_no = {}
    for m in re.finditer(r"\\label\{(fig:[^{}]+)\}", text):
        if m.group(1) not in fig_no:
            fig_no[m.group(1)] = f"{chno}.{len(fig_no) + 1}"

    def resolve_refs(s):
        for lab, num in fig_no.items():
            s = s.replace("\\ref{" + lab + "}", num)
        return s

    ch_title = None
    while i < n:
        line = lines[i]
        stripped = line.strip()
        if not stripped:
            i += 1
            continue
        if stripped.startswith("\\chapter{"):
            inner, _ = get_cmd(stripped, "chapter")
            ch_title = clean_inline(inner)
            blocks.append({"kind": "heading", "depth": 2, "text": f"## {chno}. {ch_title}"})
            i += 1
            continue
        if stripped.startswith("\\section{"):
            inner, _ = get_cmd(stripped, "section")
            sec = len([b for b in blocks if b["kind"] == "heading" and b["depth"] == 3]) + 1
            blocks.append({"kind": "heading", "depth": 3, "text": f"### {chno}.{sec} {clean_inline(inner)}"})
            i += 1
            continue
        if stripped.startswith("\\subsection{"):
            inner, _ = get_cmd(stripped, "subsection")
            blocks.append({"kind": "heading", "depth": 4, "text": f"#### {clean_inline(inner)}"})
            i += 1
            continue
        if stripped.startswith("\\begin{lstlisting}"):
            i += 1
            buf = []
            while i < n and "\\end{lstlisting}" not in lines[i]:
                buf.append(lines[i])
                i += 1
            i += 1
            blocks.append({"kind": "code", "text": "```c\n" + "\n".join(buf).rstrip() + "\n```"})
            continue
        if stripped.startswith("\\begin{verbatim}"):
            i += 1
            buf = []
            while i < n and "\\end{verbatim}" not in lines[i]:
                buf.append(lines[i])
                i += 1
            i += 1
            blocks.append({"kind": "code", "text": "```\n" + "\n".join(buf).rstrip() + "\n```"})
            continue
        if stripped.startswith("\\begin{itemize}") or stripped.startswith("\\begin{enumerate}"):
            buf = []
            i += 1
            while i < n and not re.match(r"\\end\{(itemize|enumerate)\}", lines[i].strip()):
                if lines[i].strip():
                    buf.append(clean_inline(lines[i].strip()))
                i += 1
            i += 1
            blocks.append({"kind": "list", "text": "\n".join("- " + b for b in buf if b)})
            continue
        if stripped.startswith("\\begin{figure}"):
            # 收集整个 figure 环境
            depth = 1
            buf = [line]
            i += 1
            while i < n and depth:
                if re.match(r"\\begin\{(figure|center|tabular)\}", lines[i].strip()):
                    depth += 1
                if re.match(r"\\end\{(figure|center|tabular)\}", lines[i].strip()):
                    depth -= 1
                buf.append(lines[i])
                i += 1
            inner = "\n".join(buf[:-1])
            cap, _ = get_cmd(inner, "caption") if "\\caption" in inner else (None, -1)
            cap_text = clean_inline(cap) if cap else ""
            cap_clean = cap_text.rstrip("。.").rstrip() if cap_text else ""
            if "\\includegraphics" in inner or "\\input{fig/" in inner:
                note = f"(Figure: {cap_clean}. The original diagram is omitted here; see the official textbook PDF.)" if cap_clean else "(Original diagram omitted here; see the official textbook PDF.)"
                blocks.append({"kind": "paragraph", "text": "*" + note + "*"})
            elif "tabular" in inner:
                m = re.search(r"\\begin\{tabular\}(\{[^{}]*\})?\s*\n?(.*?)\\end\{tabular\}", inner, re.S)
                if m:
                    rows = [r for r in re.split(r"\\\\\s*\n?", m.group(2)) if r.strip()]
                    rows = [re.sub(r"\\midrule", "", r).strip() for r in rows]
                    rows = [r for r in rows if r]
                    md = convert_table(rows)
                    blocks.append({"kind": "table", "text": "\n".join(md)})
                if cap_text:
                    blocks.append({"kind": "paragraph", "text": f"*图 {len(fig_no)}：{cap_clean}。*"})
            continue
        if stripped.startswith("\\begin{center}"):
            depth = 1
            buf = []
            i += 1
            while i < n and depth:
                if re.match(r"\\begin\{", lines[i].strip()):
                    depth += 1
                if re.match(r"\\end\{", lines[i].strip()):
                    depth -= 1
                if depth > 0:
                    buf.append(lines[i])
                i += 1
            joined = clean_inline(" ".join(b for b in buf if b.strip()))
            if joined and "\\input{fig/" not in joined:
                blocks.append({"kind": "paragraph", "text": "*" + ("(Diagram omitted: " + joined + "; see the official textbook PDF.)") + "*"})
            elif "\\input{fig/" in " ".join(buf):
                blocks.append({"kind": "paragraph", "text": "*(Original TikZ diagram omitted here; see the official textbook PDF.)*"})
            continue
        if re.match(r"\\(EQ|HL)\b", stripped) or stripped.startswith("%"):
            i += 1
            continue
        # 普通段落：读到空行或环境/章节命令
        buf = [line]
        i += 1
        while i < n:
            cur = lines[i].strip()
            if not cur or cur.startswith("\\begin{") or cur.startswith("\\chapter") or cur.startswith("\\section") or cur.startswith("\\subsection") or cur.startswith("\\end{"):
                break
            buf.append(lines[i])
            i += 1
        para = clean_inline(resolve_refs(" ".join(buf)))
        if para:
            blocks.append({"kind": "paragraph", "text": para})
    # 段落里的 \ref 兜底（已经 resolve 过一遍）
    return blocks, ch_title


# ---------------------------------------------------------------- FrankZn 译文解析

def parse_zh_md(path):
    """FrankZn 的 markdown → 块列表（与 tex 同一套 kind）"""
    raw = open(path, encoding="utf-8").read()
    raw = raw.replace("\u200b", "")
    lines = raw.split("\n")
    blocks = []
    i = 0
    n = len(lines)
    while i < n:
        line = lines[i].rstrip()
        if not line.strip():
            i += 1
            continue
        if line.startswith("```"):
            buf = [line]
            i += 1
            while i < n and not lines[i].startswith("```"):
                buf.append(lines[i])
                i += 1
            if i < n:
                buf.append(lines[i].rstrip())
                i += 1
            blocks.append({"kind": "code", "text": "\n".join(buf).strip()})
            continue
        if line.lstrip().startswith("|"):
            buf = [line.strip()]
            i += 1
            while i < n and lines[i].lstrip().startswith("|"):
                buf.append(lines[i].strip())
                i += 1
            blocks.append({"kind": "table", "text": "\n".join(buf)})
            continue
        if line.startswith("#"):
            depth = len(line) - len(line.lstrip("#"))
            blocks.append({"kind": "heading", "depth": depth, "text": line.strip()})
            i += 1
            continue
        if line.lstrip().startswith("!["):
            blocks.append({"kind": "image", "text": line.strip()})
            i += 1
            continue
        # 段落：空行分隔
        buf = [line.strip()]
        i += 1
        while i < n:
            cur = lines[i].rstrip()
            if not cur.strip() or cur.startswith("```") or cur.startswith("#") or cur.lstrip().startswith("|") or cur.lstrip().startswith("!["):
                break
            buf.append(cur.strip())
            i += 1
        para = "\n".join(buf)
        para = re.sub(r"\[\[\d+\]\]\(#ftn\d+\)", "", para)  # 脚注标记
        para = re.sub(r"^\[[^\]]+\]\(#ftn\d+\)\s*", "", para)
        if para.strip():
            blocks.append({"kind": "paragraph", "text": para.strip()})
    return blocks


def zh_title_from_heading(h):
    """'### 1.1 Processes and memory[1.1 进程和内存]' → '进程和内存'（去掉编号前缀）；'## 第一章：操作系统接口' → '操作系统接口'"""
    m = re.search(r"\[([^\[\]]+)\]\s*$", h)
    if m:
        t = m.group(1).strip()
        return re.sub(r"^\d+(?:\.\d+)*\s*", "", t).strip()
    h = re.sub(r"^#+\s*", "", h)
    h = re.sub(r"^第[一二三四五六七八九十百0-9]+章[：:]\s*", "", h)
    return re.sub(r"^\d+(?:\.\d+)*\s*", "", h).strip()


# ---------------------------------------------------------------- 配对

def norm_code(s):
    return re.sub(r"\s+", " ", s.replace("```c", "").replace("```", "")).strip()


def align_blocks(en, zh):
    """按 kind 做简单 DP 对齐。返回 pairs: [(en_block|None, zh_block|None)], 以及统计"""
    m, k = len(en), len(zh)
    INF = 10 ** 9
    # dp[i][j]: 前配完的最小代价
    dp = [[INF] * (k + 1) for _ in range(m + 1)]
    back = [[0] * (k + 1) for _ in range(m + 1)]  # 1=配对 2=跳过zh 3=跳过en
    dp[0][0] = 0
    for i in range(m + 1):
        for j in range(k + 1):
            if dp[i][j] == INF:
                continue
            if i < m and j < k:
                c = 0 if en[i]["kind"] == zh[j]["kind"] else 2
                if dp[i][j] + c < dp[i + 1][j + 1]:
                    dp[i + 1][j + 1] = dp[i][j] + c
                    back[i + 1][j + 1] = 1
            if i < m and dp[i][j] + 3 < dp[i + 1][j]:
                dp[i + 1][j] = dp[i][j] + 3
                back[i + 1][j] = 3
            if j < k and dp[i][j] + 3 < dp[i][j + 1]:
                dp[i][j + 1] = dp[i][j] + 3
                back[i][j + 1] = 2
    pairs = []
    i, j = m, k
    while i > 0 or j > 0:
        b = back[i][j]
        if b == 1:
            pairs.append((en[i - 1], zh[j - 1]))
            i -= 1
            j -= 1
        elif b == 3:
            pairs.append((en[i - 1], None))
            i -= 1
        elif b == 2:
            pairs.append((None, zh[j - 1]))
            j -= 1
        else:
            break
    pairs.reverse()
    return pairs


def classify_md_text(text):
    """前端分块器会把这段文本识别成什么块？用于防止「译文是列表而原文是段落」这类错配。"""
    first = text.lstrip().split("\n")[0]
    if first.startswith("#"):
        return "heading"
    if first.startswith("|"):
        return "table"
    if re.match(r"^ {0,3}(?:[-*+]|\d+[.)])\s+", first):
        return "list"
    if re.match(r"^ {0,3}(`{3,}|~{3,})", first):
        return "code"
    return "paragraph"


def zh_text_ok(en_b, zh_b):
    """同 kind 的配对能不能直接用中文？返回 (ok, 原因)"""
    if en_b["kind"] != zh_b["kind"]:
        return False, "kind 不一致"
    # 中文文本实际会被渲染成什么块？必须和英文一致
    got = classify_md_text(zh_b["text"])
    if got != en_b["kind"]:
        return False, f"中文文本会渲染成 {got}（英文是 {en_b['kind']}）"
    if en_b["kind"] in ("paragraph", "quote"):
        zl, el = len(zh_b["text"]), len(en_b["text"])
        if zl < el * 0.15:
            return False, f"译文过短（zh {zl} vs en {el}）"
        if zl > el * 6:
            return False, f"译文过长（zh {zl} vs en {el}）"
        return True, ""
    if en_b["kind"] == "table":
        en_rows = en_b["text"].count("\n")
        zh_rows = zh_b["text"].count("\n")
        if abs(en_rows - zh_rows) <= 1:
            return True, ""
        return False, f"表格行数不同（en {en_rows} vs zh {zh_rows}）"
    if en_b["kind"] == "list":
        en_items = en_b["text"].count("\n") + 1
        zh_items = zh_b["text"].count("\n") + 1
        if abs(en_items - zh_items) <= 1:
            return True, ""
        return False, f"列表项数不同（{en_items} vs {zh_items}）"
    return True, ""


def clean_zh_text(text, kind):
    """清理社区译文里的引用标记（[14] 这类方括号数字是旧版脚注/引用编号）。"""
    if kind in ("paragraph", "list"):
        text = re.sub(r"\s*\[\d{1,3}\]", "", text)
    return text


def emit_todo(en_b):
    """按块类型打「待补译」标记，保证中英两侧的块类型一致。"""
    t = en_b["text"]
    if en_b["kind"] == "list":
        # 列表：加一个标记项，保持列表块类型
        return "- " + TODO + "\n" + t
    if en_b["kind"] == "table":
        # 表格：中文侧先保留英文原表（单元格待译），保证表块类型一致
        return t
    return TODO + " " + t


def main():
    os.makedirs(OUT, exist_ok=True)
    report = {}
    for pid, texfile, zhfile, chno, zh_chtitle, slices in CHAPTERS:
        tex = open(os.path.join(TEXDIR, texfile), encoding="utf8").read()
        en_all, ch_title = parse_tex_chapter(tex, chno)
        # 章标题手动输出（中文用上面表里的定名），不进配对
        en_blocks = [b for b in en_all if not (b["kind"] == "heading" and b["depth"] == 2)]
        zh_blocks = []
        if zhfile:
            zh_all = parse_zh_md(os.path.join(ZHDRIR, zhfile))
            # 按 2020 版小节号切片；丢掉译本的章标题（## 开头）
            if slices == [(None, None)]:
                zh_blocks = list(zh_all)
            else:
                for start, end in slices:
                    si = ei = None
                    if start:
                        si = next((i for i, b in enumerate(zh_all) if b["kind"] == "heading" and re.search(rf"\b{re.escape(start)}\b", b["text"])), None)
                    if end:
                        ei = next((i for i, b in enumerate(zh_all) if b["kind"] == "heading" and re.search(rf"\b{re.escape(end)}\b", b["text"])), None)
                    if start and si is None:
                        print(f"[警告] {pid}：译本 {zhfile} 里找不到小节 {start}")
                    seg = zh_all[si:ei] if (si is not None or ei is not None) else []
                    zh_blocks.extend(seg)
            zh_blocks = [b for b in zh_blocks if not (b["kind"] == "heading" and b["depth"] == 2)]
        pairs = align_blocks(en_blocks, zh_blocks)

        note_en = ("> Original text: xv6 book (riscv-rev4), Chapter " + str(chno) + ", © Russ Cox, Frans Kaashoek, and Robert Morris (MIT License); "
                   "see mit-pdos/xv6-riscv-book on GitHub and the official PDF at pdos.csail.mit.edu/6.828/2024/xv6/book-riscv-rev4.pdf.")
        note_zh = ("> 本文是 xv6 教材第 " + str(chno) + " 章的站内双语版：中文优先采用 FrankZn/xv6-riscv-book-Chinese 的社区译本"
                   "（该译本依据 2020 年版翻译，与 rev4 原文的少量出入以英文原文为准），缺口与漂移段落由海纳协会补译；"
                   "非官方翻译，仅限本校非商业学习交流使用，版权归原作者所有。")

        en_final = []
        zh_final = []
        todos = []
        orphans = []
        for en_b, zh_b in pairs:
            if en_b is None:
                # 译文里多出来的块：丢弃（多半是脚注、图片、旧版表格）
                orphans.append(zh_b["kind"] + ": " + zh_b["text"][:60].replace("\n", " "))
                continue
            en_final.append(en_b["text"])
            if en_b["kind"] == "heading":
                depth = en_b["depth"]
                hashes = "#" * depth
                m2 = re.match(r"#+ (\d+(?:\.\d+)?)\s*(.*)", en_b["text"])
                if not m2:
                    zh_final.append(en_b["text"])
                    continue
                num, title_en = m2.group(1), m2.group(2)
                ztitle = None
                if zh_b is not None and zh_b["kind"] == "heading":
                    ztitle = zh_title_from_heading(zh_b["text"].lstrip("# ").strip())
                zh_final.append((f"{hashes} {num} {ztitle}" if ztitle else f"{hashes} {num} {title_en}").strip())
                if zh_b is None:
                    todos.append({"kind": "heading", "why": "标题缺失", "en": en_b["text"][:120]})
                continue
            if en_b["kind"] in ("code",):
                # 代码块两种语言逐字一致
                zh_final.append(en_b["text"])
                continue
            if zh_b is None:
                zh_final.append(emit_todo(en_b))
                todos.append({"kind": en_b["kind"], "why": "译文缺失", "en": en_b["text"][:160].replace("\n", " ")})
                continue
            ok, why = zh_text_ok(en_b, zh_b)
            if ok:
                zh_final.append(clean_zh_text(zh_b["text"], en_b["kind"]))
            else:
                zh_final.append(emit_todo(en_b))
                todos.append({"kind": en_b["kind"], "why": why, "en": en_b["text"][:160].replace("\n", " ")})

        en_md = note_en + "\n\n## " + str(chno) + ". " + (ch_title or "") + "\n\n" + "\n\n".join(x for x in en_final if x) + "\n"
        zh_md = note_zh + "\n\n## " + str(chno) + ". " + zh_chtitle + "\n\n" + "\n\n".join(x for x in zh_final if x) + "\n"
        open(os.path.join(OUT, pid + ".en.md"), "w", encoding="utf8").write(en_md)
        open(os.path.join(OUT, pid + ".md"), "w", encoding="utf8").write(zh_md)
        report[pid] = {
            "chapter": chno, "title": ch_title, "enBlocks": len(en_blocks),
            "zhBlocks": len(zh_blocks), "todos": todos, "orphanZhDropped": orphans,
            "todoCount": len(todos),
        }
        print(f"{pid} 第{chno}章《{ch_title}》：英文 {len(en_blocks)} 块，可用中文 {len(en_blocks)-len(todos)}，"
              f"待补译 {len(todos)}，丢弃译文孤块 {len(orphans)}")
    os.makedirs(CACHE, exist_ok=True)
    with open(os.path.join(CACHE, "book-report.json"), "w", encoding="utf8") as f:
        json.dump(report, f, ensure_ascii=False, indent=1)
    print("报告：.staging/course-cache/mit6-s081/book-report.json")


if __name__ == "__main__":
    main()
