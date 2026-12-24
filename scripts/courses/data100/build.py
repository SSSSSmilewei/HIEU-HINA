"""UCB Data100 数据科学原理与技术（data100）课程包构建脚本。

数据来源（官方开源，全部可核对）：
- 讲义：官方课程笔记 DS-100/course-notes（ds100.org/course-notes，© UC Berkeley Data 100
  课程组，CC BY-NC-ND 4.0，仓库 github.com/DS-100/course-notes，main 分支 .ipynb/.md）。
  英文原文由本脚本从缓存中的官方笔记本汇编成 <id>.en.md（markdown 单元照抄、代码单元进
  ```python 围栏、文本输出进 ``` 围栏，图片输出丢弃并在页首注明），未作改写。
  中文 .md 由 translate.py（EN→ZH 便宜模型管线）生成，本脚本绝不覆盖 .md。
- 教材：Learning Data Science（learningds.org，Sam Lau、Joseph Gonzalez、Deb Nolan，
  CC BY-NC-ND 4.0）各章作为每讲的阅读链接；附录概率复习与向量空间复习两篇作为选学条目。
- 视频：双源——B 站中英字幕全集（BV1Ct421N7Ap，2024 春季 27 讲逐讲分 P，按主题对齐
  2025 春季讲座）+ 官方 2025 春季 YouTube 录像（ds100.org/sp25 课表 lecture/lecNN.md）。
  2024 春季版没有 PCA 两讲（用决策树替代），讲座 24/25 只有官方录像；2024 春第 24 讲
  「决策树」作为选学条目收进站内。
- 作业：改编自官方 lab/hw（DS-100/sp25-student），题目出处写进各题 source；纯 Python
  标准库 + sqlite3（判题沙箱实测只有标准库，没有 numpy/pandas），参考解只放 .staging。
- 练手题改编自官方课程笔记与讲义练习（origin: official）。

用法（仓库根目录）：
    python3 scripts/courses/data100/build.py            # 重建 course.json + .en.md
    python3 scripts/courses/data100/build.py --check   # 只对账不写文件

缓存：.staging/course-cache/data100-*（fetch.py 可重跑刷新）。
"""

import json
import os
import re
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "../../.."))
OUT = os.path.join(ROOT, "content/courses/data100")
CACHE = os.path.join(ROOT, ".staging/course-cache")
NOTES = os.path.join(CACHE, "data100-notes-nb")     # 官方课程笔记（course-notes 仓库）
BOOK = os.path.join(CACHE, "data100-book-nb")       # 教材笔记本（附录条目用）
SP25 = os.path.join(CACHE, "data100-sp25")          # 官方 2025 春课表（讲座标题、录像、slides）

EN_DISCLAIMER = (
    "> This page is the original English text of the UC Berkeley Data 100 course notes "
    "(ds100.org/course-notes; © UC Berkeley Data 100 course staff, CC BY-NC-ND 4.0), assembled by our "
    "generation script from the official source repository (github.com/DS-100/course-notes) without "
    "rewriting: markdown cells are kept verbatim, code cells are placed in fenced blocks, text cell "
    "outputs follow the code, and image-only outputs are omitted. The Chinese translation shown alongside "
    "is machine-assisted by the HINA Association and spot-checked; it is unofficial—for any discrepancy "
    "the English original is authoritative. Both are provided for internal, non-commercial study within "
    "our school only and must not be redistributed.\n"
)

ZH_DISCLAIMER = (
    "> 本页上半部分为英文原文、下半部分为中文翻译，或按你的语言设置只显示其一。英文原文来自 "
    "UC Berkeley Data 100 官方课程笔记（ds100.org/course-notes，© UC Berkeley Data 100 课程组，"
    "CC BY-NC-ND 4.0 署名—非商业性使用—禁止演绎），由生成脚本自官方源仓库汇编，未作改写："
    "markdown 单元照抄、代码单元进代码围栏、文本输出附在代码后、纯图片输出未收录；"
    "中文翻译由海纳协会借助机器翻译批量完成、经抽查修订，是非官方译文，如有出入以英文原文为准。"
    "本站内容仅供本校师生内部非商业学习交流使用，不得对外转载。\n"
)

BILI = "https://www.bilibili.com/video/BV1Ct421N7Ap/?p="
YT = "https://youtu.be/"
BOOK_URL = "https://learningds.org/"
NOTES_URL = "https://ds100.org/course-notes/"
RAW_NOTES_URL = "https://raw.githubusercontent.com/DS-100/course-notes/main/"
RAW_BOOK_URL = "https://raw.githubusercontent.com/DS-100/textbook/master/"

# 官方笔记/教材各条目在 GitHub 源仓库中的真实目录（用于稳定加载全部图表）
NOTE_REPO_DIR = {
    "lec01": "content/intro_lec", "lec02": "content/pandas_1", "lec03": "content/pandas_2",
    "lec04": "content/pandas_3", "lec05": "content/eda", "lec06": "content/regex",
    "lec07": "content/visualization_1", "lec08": "content/visualization_2", "lec09": "content/sampling",
    "lec10": "content/modeling_slr", "lec11": "content/constant_model_loss_transformations",
    "lec12": "content/ols", "lec13": "content/gradient_descent", "lec14": "content/feature_engineering",
    "lec15": "content/case_study_HCE", "lec16": "content/cv_regularization", "lec17": "content/probability_1",
    "lec18": "content/probability_2", "lec19": "content/inference_causality", "lec20": "content/sql_I",
    "lec21": "content/sql_II", "lec22": "content/logistic_regression_1", "lec23": "content/logistic_regression_2",
    "lec24": "content/_pca_1", "lec25": "content/_pca_2", "lec26": "content/clustering",
    "decision-tree": "content/_decision_tree",
    "appendix-prob": "content/ch/a01", "appendix-vector": "content/ch/a02",
}

# ---------------------------------------------------------------- 官方笔记本 → Markdown

LABEL_RE = re.compile(r"^\([a-zA-Z0-9_:\.-]+\)=[ \t]*\n")  # Jupyter Book 标签 (ch:xxx)=
MYST_ANCHOR_RE = re.compile(r"^\([^\s)]+\)=\s*$", re.M)


def cell_text(src):
    return "".join(src) if isinstance(src, list) else (src or "")


def cell_outputs_text(outputs, cap_lines=40, cap_chars=3500):
    """代码单元的文本输出（stream stdout / text plain 结果），拼成一段；图片输出丢弃。"""
    texts = []
    for o in outputs or []:
        data = o.get("data") or {}
        plain = data.get("text/plain") if isinstance(data, dict) else None
        if plain is not None and "image" not in "".join(data.keys()):
            texts.append(cell_text(plain))
        elif o.get("output_type") == "stream":
            texts.append(cell_text(o.get("text")))
    out = "\n".join(t for t in texts if t and t.strip())
    if not out.strip():
        return ""
    lines = out.splitlines()
    if len(lines) > cap_lines:
        lines = lines[:cap_lines] + ["…（输出截断）"]
    body = "\n".join(lines)
    if len(body) > cap_chars:
        body = body[:cap_chars] + "\n…（输出截断）"
    return body


def notebook_to_md(path, cap_outputs=True):
    nb = json.load(open(path, encoding="utf8"))
    parts = []
    for c in nb["cells"]:
        src = cell_text(c.get("source"))
        if c["cell_type"] == "markdown":
            src = MYST_ANCHOR_RE.sub("", src)
            if src.strip():
                parts.append(src.strip())
        elif c["cell_type"] == "code":
            if not src.strip():
                continue
            parts.append("```python\n" + src.rstrip() + "\n```")
            if cap_outputs:
                out = cell_outputs_text(c.get("outputs"))
                if out:
                    parts.append("```\n" + out + "\n```")
    return "\n\n".join(parts).strip() + "\n"


def md_file_to_md(path):
    src = open(path, encoding="utf8").read()
    return MYST_ANCHOR_RE.sub("", src).strip() + "\n"


# ---- Jupyter Book / MyST 语法 → 站内可渲染、可翻译的 Markdown ----
FRONT_RE = re.compile(r"\A---\n[\s\S]{0,400}?\n---\n?")
CALLOUT_RE = re.compile(r"\A\.callout-([a-z]+)")
ROLE_RE = re.compile(r"\{(?:numref|ref|doc|eq|std|abbr|func)\}`([^`]+)`")
MYST_OPEN_RE = re.compile(r"^([ \t]*)(`{3,}|:{3,})[ \t]*\{([^}]+)\}[ \t]*(.*)$")
PLAIN_FENCE_RE = re.compile(r"^[ \t]*(`{3,}|~{3,})")


def _parse_myst_options(body_lines):
    """解析 MyST 指令体顶部的 YAML (--- ... ---) 或 :key: val 选项，返回 (opts, content_lines)。"""
    opts = {}
    i = 0
    n = len(body_lines)
    while i < n and not body_lines[i].strip():
        i += 1
    if i < n and body_lines[i].strip() == "---":
        i += 1
        while i < n and body_lines[i].strip() != "---":
            m = re.match(r"^\s*([A-Za-z0-9_-]+)\s*:\s*(.*)$", body_lines[i])
            if m:
                opts[m.group(1).lower()] = m.group(2).strip().strip('"').strip("'")
            i += 1
        if i < n and body_lines[i].strip() == "---":
            i += 1
    else:
        while i < n:
            m = re.match(r"^\s*:([A-Za-z0-9_-]+):\s*(.*)$", body_lines[i])
            if not m:
                break
            opts[m.group(1).lower()] = m.group(2).strip()
            i += 1
    return opts, body_lines[i:]


def _render_directive(name_raw, title, body_lines):
    name = name_raw.strip().split()[0]
    opts, content_lines = _parse_myst_options(body_lines)
    content = "\n".join(content_lines).strip()

    if name in ("image", "figure"):
        img_path = title.strip().strip('"').strip("'")
        alt = (opts.get("alt") or os.path.basename(img_path)).replace("[", "(").replace("]", ")")
        alt = re.sub(r"\s+", " ", alt).strip()
        out = f"\n\n![{alt}]({img_path})\n\n"
        if content:
            cap = dest_myst(content).strip()
            if cap:
                out += f"*{cap}*\n\n"
        return out

    inner = dest_myst(content).strip() if content else ""
    if name == "dropdown":
        summary = title.strip() or "Click to expand"
        return f"\n\n<details>\n<summary>{summary}</summary>\n\n{inner}\n\n</details>\n\n"

    m = CALLOUT_RE.match(name)
    if m:
        name = m.group(1).capitalize()
    header = "> **%s%s**" % (name, (" — " + title.strip()) if title.strip() else "")
    lines = [header]
    for ln in inner.splitlines():
        lines.append("> " + ln if ln.strip() else ">")
    return "\n\n" + "\n".join(lines) + "\n\n"


def _expand_myst_blocks(md):
    """按围栏字符（` 或 :）和长度栈式配对解析 MyST 指令，避免 4 反引号 {dropdown} 吞并正文。"""
    lines = md.splitlines()
    out = []
    i = 0
    n = len(lines)
    in_plain_fence = False
    pf_char = ""
    pf_len = 0

    while i < n:
        ln = lines[i]
        if in_plain_fence:
            out.append(ln)
            if re.match(rf"^[ \t]*{re.escape(pf_char)}{{{pf_len},}}[ \t]*$", ln):
                in_plain_fence = False
            i += 1
            continue

        m = MYST_OPEN_RE.match(ln)
        if m:
            fence = m.group(2)
            fchar = fence[0]
            flen = len(fence)
            dname = m.group(3)
            dtitle = m.group(4)
            body = []
            i += 1
            # 栈：追踪内部嵌套代码围栏与同字符嵌套指令
            inner_fence = None  # (char, len)
            colon_depth = 0
            while i < n:
                cur = lines[i]
                if inner_fence is not None:
                    ic, il = inner_fence
                    if re.match(rf"^[ \t]*{re.escape(ic)}{{{il},}}[ \t]*$", cur):
                        inner_fence = None
                    body.append(cur)
                    i += 1
                    continue

                # 检查是否匹配当前指令的闭合围栏
                if fchar == "`" and re.match(rf"^[ \t]*`{{{flen},}}[ \t]*$", cur):
                    i += 1
                    break
                if fchar == ":" and re.match(rf"^[ \t]*:{{{flen},}}[ \t]*$", cur):
                    if colon_depth == 0:
                        i += 1
                        break
                    colon_depth -= 1
                    body.append(cur)
                    i += 1
                    continue

                # 检查内部嵌套的围栏代码块或指令
                im = MYST_OPEN_RE.match(cur)
                if im:
                    if im.group(2)[0] == ":" and fchar == ":":
                        colon_depth += 1
                    elif im.group(2)[0] == "`":
                        inner_fence = ("`", len(im.group(2)))
                    body.append(cur)
                    i += 1
                    continue
                pm = PLAIN_FENCE_RE.match(cur)
                if pm:
                    inner_fence = (pm.group(1)[0], len(pm.group(1)))
                    body.append(cur)
                    i += 1
                    continue

                body.append(cur)
                i += 1

            out.append(_render_directive(dname, dtitle, body))
            continue

        pm = PLAIN_FENCE_RE.match(ln)
        if pm:
            in_plain_fence = True
            pf_char = pm.group(1)[0]
            pf_len = len(pm.group(1))
            out.append(ln)
            i += 1
            continue

        out.append(ln)
        i += 1

    return re.sub(r"\n{3,}", "\n\n", "\n".join(out))


def normalize_math(md):
    """在代码块外规范化 LaTeX：裸 align 包 $$ + aligned、行内 $$ 转 $、修相邻 $$、转义 \\#、修转义方括号。"""
    lines = md.splitlines()
    out = []
    i = 0
    n = len(lines)
    in_fence = False
    fchar = ""
    flen = 0
    in_math = False
    math_quote_prefix = ""

    def fix_inline_math(s):
        tokens = []
        def save_code(m):
            tokens.append(m.group(0))
            return f"\x00C{len(tokens)-1}\x00"
        s = re.sub(r"``[^`]*``|`[^`\n]*`", save_code, s)

        # lec07: 英文原文中的字面转义方括号 \[$1^{st}$ ...\] 会被 marked 误认作 \[...\] 块公式
        s = re.sub(r"\\\[(\$[^\[\]\n]+)\\\]", r"[\1]", s)
        # 去除不可见 U+2061 函数应用字符（KaTeX 无该字符字形度量）
        s = s.replace("\u2061", "")
        # 行内公式中的 \$ 会截断 markdown.ts 的 inlineMath 正则，改用 \text{\char36}
        s = re.sub(r"\$([^$\n]*?)\\\$([^$\n]*?)\$", lambda m: f"${m.group(1)}\\text{{\\char36}}{m.group(2)}$", s)
        # appendix-prob: \text{# of ...} 未转义 #
        s = s.replace(r"\text{# ", r"\text{\# ")
        # 相邻两个行内公式之间补空格，避免 $a$$b$ 粘连成 $$
        s = re.sub(r"(?<!\$)\$(?!\$)([^$\n]+?)(?<!\$)\$\$(?!\$)([^$\n]+?)(?<!\$)\$(?!\$)", r"$\1$ $\2$", s)
        s = re.sub(r"(?<!\$)\$(?!\$)([^$\n]+?)(?<!\$)\$\$(?!\$)([^$\n]+?)(?<!\$)\$(?!\$)", r"$\1$ $\2$", s)

        # 行内 $$...$$（非独占行）转为 $...$
        stripped = re.sub(r"^>\s*", "", s).strip()
        is_standalone = (
            stripped == "$$"
            or (stripped.startswith("$$") and stripped.endswith("$$") and len(stripped) > 4 and stripped.count("$$") == 2)
        )
        if "$$" in s and not is_standalone:
            s = re.sub(r"\$\$([^$\n]+?)\$\$", lambda m: f"${m.group(1).strip()}$", s)
        elif is_standalone and stripped != "$$":
            # 单行独占 $$...$$ 内修复 align / \#
            s = s.replace(r"\begin{align}", r"\begin{aligned}").replace(r"\end{align}", r"\end{aligned}")
            s = s.replace(r"\begin{align*}", r"\begin{aligned}").replace(r"\end{align*}", r"\end{aligned}")

        return re.sub(r"\x00C(\d+)\x00", lambda m: tokens[int(m.group(1))], s)

    while i < n:
        ln = lines[i]
        if not in_fence:
            fm = re.match(r"^ {0,3}(`{3,}|~{3,})", ln)
            if fm:
                in_fence = True
                fchar = fm.group(1)[0]
                flen = len(fm.group(1))
                out.append(ln)
                i += 1
                continue
        else:
            if re.match(rf"^ {{0,3}}{re.escape(fchar)}{{{flen},}}[ \t]*$", ln):
                in_fence = False
            out.append(ln)
            i += 1
            continue

        # 剥离可选 blockquote 前缀以便识别裸 \begin{align} 和多行 $$
        qm = re.match(r"^([ \t]*>[ \t]*)", ln)
        qpref = qm.group(1) if qm else ""
        rest = ln[len(qpref):]
        rst = rest.strip()

        if in_math:
            line_fixed = rest.replace(r"\begin{align*}", r"\begin{aligned}").replace(r"\end{align*}", r"\end{aligned}")
            line_fixed = line_fixed.replace(r"\begin{align}", r"\begin{aligned}").replace(r"\end{align}", r"\end{aligned}")
            line_fixed = line_fixed.replace(r"\text{# ", r"\text{\# ")
            line_fixed = line_fixed.replace(r"\\\\", r"\\")
            if rst.endswith("$$"):
                in_math = False
                if rst != "$$":
                    # 拆分结尾的 ...$$ 为两行，确保闭合 $$ 独占
                    body_part = line_fixed.rstrip()[:-2].rstrip()
                    out.append(qpref + body_part)
                    out.append(qpref + "$$")
                else:
                    out.append(qpref + "$$")
            else:
                out.append(qpref + line_fixed)
            i += 1
            continue

        # 多行 $$ 开始（独占 $$，或 $$ 开头但未在同行闭合）
        if rst.startswith("$$") and not (rst.endswith("$$") and len(rst) > 4 and rst.count("$$") == 2):
            if rst.count("$$") == 1:
                in_math = True
                math_quote_prefix = qpref
                if not qpref and out and out[-1].strip():
                    out.append("")
                tail = rst[2:].strip()
                out.append(qpref + "$$")
                if tail:
                    tail = tail.replace(r"\begin{align*}", r"\begin{aligned}").replace(r"\begin{align}", r"\begin{aligned}")
                    tail = tail.replace(r"\text{# ", r"\text{\# ").replace("\u2061", "")
                    out.append(qpref + tail)
                i += 1
                continue

        # 裸 \begin{align} / \begin{align*}（不在 $$ 内）
        bm = re.match(r"^\\begin\{(align\*?)\}", rst)
        if bm:
            env = bm.group(1)
            end_tag = f"\\end{{{env}}}"
            buf = [qpref + "$$"]
            while i < n:
                cln = lines[i]
                cqm = re.match(r"^([ \t]*>[ \t]*)", cln)
                cq = cqm.group(1) if cqm else qpref
                crest = cln[len(cqm.group(1)):] if cqm else cln
                cfix = crest.replace(f"\\begin{{{env}}}", r"\begin{aligned}").replace(end_tag, r"\end{aligned}")
                cfix = cfix.replace(r"\text{# ", r"\text{\# ").replace(r"\\\\", r"\\")
                buf.append(cq + cfix)
                i += 1
                if end_tag in crest:
                    break
            buf.append(qpref + "$$")
            # 确保顶层裸 align 前后有空行（不破坏 blockquote）
            if not qpref and out and out[-1].strip():
                out.append("")
            out.extend(buf)
            if not qpref and i < n and lines[i].strip():
                out.append("")
            continue

        out.append(fix_inline_math(ln))
        i += 1

    return re.sub(r"\n{3,}", "\n\n", "\n".join(out)) + "\n"


def dest_myst(md):
    md = FRONT_RE.sub("", md)
    md = _expand_myst_blocks(md)
    md = ROLE_RE.sub(r"\1", md)
    # Quarto 代码单元选项行（#| code-fold: true 等）：官方渲染时不可见，剥掉
    md = re.sub(r"(?m)^#\|[^\n]*\n", "", md)
    return md


def rewrite_images(md, item_id):
    """相对图片路径 → GitHub 官方源仓库原始地址（实测 305/305 均 HTTP 200）。"""
    repo_dir = NOTE_REPO_DIR.get(item_id, "")
    if item_id.startswith("appendix-"):
        base = RAW_BOOK_URL + repo_dir + "/"
    elif repo_dir:
        base = RAW_NOTES_URL + repo_dir + "/"
    else:
        base = RAW_NOTES_URL

    def norm_url(rel):
        rel = rel.strip().strip('"').strip("'")
        if re.match(r"^(?:https?://|#|/|data:)", rel, re.I):
            return rel
        full = os.path.normpath(os.path.join(repo_dir, rel)).replace("\\", "/")
        prefix = RAW_BOOK_URL if item_id.startswith("appendix-") else RAW_NOTES_URL
        return prefix + full

    md = re.sub(
        r"(!\[[^\]]*\]\()([^)\s]+(?:\.(?:png|gif|jpe?g|svg|webp)))(\))",
        lambda m: m.group(1) + norm_url(m.group(2)) + m.group(3),
        md,
        flags=re.I,
    )
    md = re.sub(
        r"""(<img\b[^>]*\bsrc\s*=\s*["'])([^"']+)(["'])""",
        lambda m: m.group(1) + norm_url(m.group(2)) + m.group(3),
        md,
        flags=re.I,
    )
    return md


def source_page(entry):
    """条目英文正文；note_kind: nb/nmd=官方课程笔记、booknb=教材笔记本。
    官方笔记本里的 MyST 语法（front matter、{dropdown}/{image}/{figure}/{note} 指令、{numref} 角色）
    转换成站内可渲染的形式；相对图片路径改写为官方源仓库绝对地址；规范化 LaTeX 公式。"""
    kind, note = entry[3], entry[4]
    item_id = entry[0]
    if kind == "nb":
        body = notebook_to_md(os.path.join(NOTES, note))
    elif kind == "booknb":
        body = notebook_to_md(os.path.join(BOOK, note))
    else:
        body = md_file_to_md(os.path.join(NOTES, note))
    return normalize_math(rewrite_images(dest_myst(body), item_id))



# ---------------------------------------------------------------- 讲座条目表
# (item_id, 中文标题, 英文标题, note_kind, 笔记文件, B站分P或None, YouTube id 或 None, 阅读链接, 学时)
# note_kind: nb=course-notes 笔记本 / nmd=course-notes markdown / booknb=教材笔记本

SLIDES = {
    1: "1tvVX7vcmqnCE5c0zhnYcZisJT9rJGWCAZVc3dkDf8ao", 2: "1q9X5hAa5G6GmQK-2JQ3X4HX8I6kENNnUba4KfYFz-HU",
    3: "1TgptasDE4pXxIsmzLNwnpAB5tko_sX3broKTfOyfM00", 4: "1Kw81EaYkNvpGxg_VEXeJU6HpRqfH1riH9a3-H63IAHs",
    5: "1BmgAdSDshU0OkgQBuSjwsP9c-6l0uVEyMa7KPrkOx0Q", 6: "1xuzlUUW02d5NyjdV98jVUxX3Y6bwTXqFkQabzd2b9sc",
    7: "1R-zIj0QEhYYUPvpPZNvAZGQ4eqffUhLrBWETTA1kBLY", 8: "1XjzMFMcTKiVk6b84JhLo70jAkclAdVTuHnX6YEpXxdo",
    9: "1x8XpBFZX9YkQcVIxN3zgxUdC5r2KWYxV-z1oKt-iBPA", 10: "1S4xs92gU4FiZSEOM5-nc4OAwLykgsi-GpqeRSf2cNpk",
    11: "1Q4Z9LRmr3G4u5q-Qkoe5N8ROpoSvNeeygIyI3TuDtfs", 12: "1BFoiNdzX3QPXpp9r3dvmq9_B2_52xwv_n6iEma65LyU",
    13: "12lPvciIzytoMhdmD8EYYxUF-FZ6sxpTIYoCN3YPOOzI", 14: "1r43RA8foiOB-CaNRs_vLlW2CU4c8aFd-9acjBZX1MqA",
    15: "1NnrAdMJJMcZweRpzYgGYUnDfkgfcE3wDzTK3s2yRPNE", 16: "1EbAWqeipC7vHlEdRvDJGe2HqSjgCjPwIVH2bamv3ajY",
    17: "1omDDT3fr_syDR27AF09NCxtEMidsxIzPPfyNSkFbWXk", 18: "1ipsK_NZXMDRpIGy71qPGR8EplrvCH37s_UgnfWPk5k0",
    19: "1X1XUhFIqhyjDZs6NNAMdE0wsyHhNP8bTNg1CQkG1N9A", 20: "1tlAJ1rWidZa0VXbFOKaAyJmRK-Evcb_bc66MV8nf1dQ",
    21: "1SUXBTdy8Z9YJPJri6HKkd5F0QNTCgs8qQ_Uigcytj4w", 22: "1H_QmY5hg6fjJCwDGwiWHcwEMdBTy7Z9HHdASR_pX26M",
    23: "1sVQYJPH1E4OAgKCxyRzGkliyUXxQkZ_ajMwKRZp7p9M", 24: "1NeNIM_UhQl96TCgMeN5g77yekeqBFyj9mb2lVab7VRw",
    25: "1SuB6wKpoR6j0xpiOcksRASbGUUgjf11_IgyrrOblqvw", 26: "15ZBasrM6qk2lH6WrDcYl1bL88C4ygbSoaJk1PR8rLig",
    27: "1h7MAaBQ-JQyoz_MklxIxj59VtZf8xPdo9JXSfpBWKFc",
}


S = "https://docs.google.com/presentation/d/%s/edit?usp=sharing"


def bk(ch, page):
    return BOOK_URL + "ch/%s/%s.html" % (ch, page)


LECTURES = [
    ("lec01", "第 1 讲：数据科学导论与生命周期", "Lecture 1: Course Overview and the Data Science Lifecycle",
     "nb", "introduction.ipynb", 1, "-y9dkhWO4W4",
     [("阅读：教材第 1 章 生命周期", bk("01", "lifecycle_intro")), ("阅读：教材第 1 章 生命周期环", bk("01", "lifecycle_cycle"))], 2),
    ("lec02", "第 2 讲：Pandas（一）", "Lecture 2: Pandas, Part I",
     "nb", "pandas_1.ipynb", 2, "oZDkd-Mww4A",
     [("阅读：教材第 6 章 子集选取", bk("06", "pandas_subsetting"))], 2),
    ("lec03", "第 3 讲：Pandas（二）", "Lecture 3: Pandas, Part II",
     "nb", "pandas_2.ipynb", 3, "aT-guSzynN0",
     [("阅读：教材第 6 章 聚合", bk("06", "pandas_aggregating")), ("阅读：教材第 6 章 连接", bk("06", "pandas_joining"))], 2),
    ("lec04", "第 4 讲：Pandas（三）", "Lecture 4: Pandas, Part III",
     "nb", "pandas_3.ipynb", 4, "9gZRYz6NgrM",
     [("阅读：教材第 6 章 变换", bk("06", "pandas_transforming")), ("阅读：教材第 6 章 其他表示", bk("06", "pandas_other_reps"))], 2),
    ("lec05", "第 5 讲：数据清洗与探索性数据分析", "Lecture 5: Data Wrangling and EDA",
     "nb", "eda.ipynb", 5, "rW3TzG_Sbs4",
     [("阅读：教材第 9 章 数据整理", bk("09", "wrangling_intro")), ("阅读：教材第 10 章 探索性数据分析", bk("10", "eda_intro"))], 3),
    ("lec06", "第 6 讲：文本清洗与正则表达式", "Lecture 6: Text Wrangling and Regex",
     "nb", "regex.ipynb", 6, "qTDtY-K79Co",
     [("阅读：教材第 13 章 字符串", bk("13", "text_strings")), ("阅读：教材第 13 章 正则表达式", bk("13", "text_regex"))], 2),
    ("lec07", "第 7 讲：数据可视化（一）", "Lecture 7: Visualization",
     "nb", "visualization_1.ipynb", 7, "ypecOkczrsI",
     [("阅读：教材第 11 章 可视化导论", bk("11", "viz_intro")), ("阅读：教材第 11 章 标度", bk("11", "viz_scale"))], 2),
    ("lec08", "第 8 讲：数据可视化（二）", "Lecture 8: Visualization II",
     "nb", "visualization_2.ipynb", 8, "xlbrVYzfNwE",
     [("阅读：教材第 11 章 对比", bk("11", "viz_comparisons")), ("阅读：教材第 11 章 语境", bk("11", "viz_context"))], 2),
    ("lec09", "第 9 讲：抽样", "Lecture 9: Sampling",
     "nb", "sampling.ipynb", 9, "_qtVXawdx6g",
     [("阅读：教材第 2 章 数据范围", bk("02", "data_scope_intro")), ("阅读：教材第 2 章 抽样方案", bk("02", "data_scope_protocols"))], 2),
    ("lec10", "第 10 讲：建模入门与简单线性回归", "Lecture 10: Intro to Modeling, SLR",
     "nb", "modeling_slr.ipynb", 10, "5w61aR3McHA",
     [("阅读：教材第 4 章 建模", bk("04", "modeling_intro")), ("阅读：教材第 4 章 简单模型", bk("04", "modeling_simple"))], 2),
    ("lec11", "第 11 讲：常数模型、损失函数与变换", "Lecture 11: Constant Model, Loss, and Transformations",
     "nb", "loss_transformations.ipynb", 11, "pqVz1wghzRM",
     [("阅读：教材第 4 章 损失函数", bk("04", "modeling_loss_functions"))], 2),
    ("lec12", "第 12 讲：普通最小二乘法（多元回归）", "Lecture 12: Ordinary Least Squares",
     "nb", "ols.ipynb", 12, "D0fSiNtu-kU",
     [("阅读：教材第 15 章 多元线性回归", bk("15", "linear_multi")), ("阅读：教材第 15 章 多元最小二乘", bk("15", "linear_multi_fit"))], 2),
    ("lec13", "第 13 讲：梯度下降", "Lecture 13: Gradient Descent",
     "nb", "gradient_descent.ipynb", 13, "7zv2KS1NAtA",
     [("阅读：教材第 20 章 梯度下降基础", bk("20", "gd_basics")), ("阅读：教材第 20 章 凸性", bk("20", "gd_convex"))], 2),
    ("lec14", "第 14 讲：Sklearn 与特征工程", "Lecture 14: Sklearn and Feature Engineering",
     "nb", "feature_engineering.ipynb", 14, "D0mVPSat4hQ",
     [("阅读：教材第 15 章 特征工程", bk("15", "linear_feature_eng")), ("阅读：教材第 15 章 分类特征", bk("15", "linear_categorical"))], 2),
    ("lec15", "第 15 讲：案例研究：房屋估价与公平性", "Lecture 15: Case Study—Fairness in Housing Appraisal",
     "nmd", "case_study_HCE.md", 15, "qk8eDD3vGLM",
     [("阅读：教材第 15 章 回归案例", bk("15", "linear_case"))], 2),
    ("lec16", "第 16 讲：交叉验证与正则化", "Lecture 16: Cross-Validation and Regularization",
     "nb", "cv_reg.ipynb", 16, "kJ8MUMnP6zU",
     [("阅读：教材第 16 章 训练测试误差", bk("16", "ms_train_test")), ("阅读：教材第 16 章 正则化", bk("16", "ms_regularization"))], 2),
    ("lec17", "第 17 讲：随机变量", "Lecture 17: Random Variables",
     "nmd", "probability_1.md", 17, "nWl305pGkz0",
     [("阅读：教材附录 A 概率论复习", BOOK_URL + "ch/a01/prob_review.html")], 2),
    ("lec18", "第 18 讲：估计量、偏差与方差", "Lecture 18: Estimators, Bias, and Variance",
     "nmd", "probability_2.md", 18, "W0KHAwpV9Cc",
     [("阅读：教材第 3 章 urn 模型", bk("03", "theory_urn")), ("阅读：教材第 3 章 选举", bk("03", "theory_election"))], 2),
    ("lec19", "第 19 讲：参数推断与自助法", "Lecture 19: Parameter Inference and the Bootstrap",
     "nb", "inference_causality.ipynb", 19, "CGvPKSEzmLo",
     [("阅读：教材第 17 章 自助法", bk("17", "inf_pred_gen_boot"))], 2),
    ("lec20", "第 20 讲：SQL（一）", "Lecture 20: SQL I",
     "nb", "sql_I.ipynb", 20, "uF8MKn2oTXI",
     [("阅读：教材第 7 章 SQL 子集选取", bk("07", "sql_subsetting"))], 2),
    ("lec21", "第 21 讲：SQL（二）", "Lecture 21: SQL II",
     "nb", "sql_II.ipynb", 21, "IkRLBgp3Nq0",
     [("阅读：教材第 7 章 SQL 聚合", bk("07", "sql_aggregating")), ("阅读：教材第 7 章 SQL 连接", bk("07", "sql_joining"))], 2),
    ("lec22", "第 22 讲：逻辑回归（一）", "Lecture 22: Logistic Regression I",
     "nb", "logistic_reg_1.ipynb", 22, "qzb7rrhmus8",
     [("阅读：教材第 19 章 分类", bk("19", "class_intro")), ("阅读：教材第 19 章 逻辑模型", bk("19", "class_log_model"))], 2),
    ("lec23", "第 23 讲：逻辑回归（二）与决策边界", "Lecture 23: Logistic Regression II and Decision Boundaries",
     "nb", "logistic_reg_2.ipynb", 23, "uNsxtzIulDw",
     [("阅读：教材第 19 章 交叉熵损失", bk("19", "class_loss")), ("阅读：教材第 19 章 决策规则", bk("19", "class_dr"))], 2),
    ("lec24", "第 24 讲：主成分分析（一）", "Lecture 24: PCA I",
     "nb", "pca_1.ipynb", None, "tIO-7j-OYoY",
     [("阅读：教材附录 B 向量空间复习", BOOK_URL + "ch/a02/vector_space_review.html")], 2),
    ("lec25", "第 25 讲：主成分分析（二）", "Lecture 25: PCA II",
     "nb", "pca_2.ipynb", None, "nvtl3sFwz_0",
     [("阅读：教材附录 B 向量空间复习", BOOK_URL + "ch/a02/vector_space_review.html")], 2),
    ("lec26", "第 26 讲：聚类", "Lecture 26: Clustering",
     "nmd", "clustering.md", 26, "qofmgrLvtMk",
     [], 2),
    ("lec27", "第 27 讲：大语言模型与课程总结（选学）", "Lecture 27: LLMs and Closing (Optional)",
     None, None, 27, "uC5TdsrhoiE",
     [], 2),
]

# 选学：2024 春季第 24 讲「决策树」（2025 春季课没有这一讲；B 站 2024 春季源有录像、官方笔记有全文）
EXTRA_LECTURES = [
    ("decision-tree", "选学：决策树（2024 春季第 24 讲）", "Decision Trees (Spring 2024 Lecture 24)",
     "nb", "decision_tree.ipynb", 24, None,
     [], 2),
]

# 选学附录：教材 Learning Data Science 的两篇数学复习
APPENDIX = [
    ("appendix-prob", "附录：概率论复习（教材）", "Appendix: Probability Review",
     "booknb", "ch__a01__prob_review.ipynb", None, None, [], 2),
    ("appendix-vector", "附录：向量空间复习（教材）", "Appendix: Vector Space Review",
     "booknb", "ch__a02__vector_space_review.ipynb", None, None, [], 2),
]

# ---------------------------------------------------------------- 练手题（改编自官方课程笔记/教材练习与讲义要点）
PRACTICE = {
    "lec01": [
        {"id": "q-lifecycle", "type": "choice", "origin": "official",
         "title": "数据科学生命周期",
         "prompt": "Data 100 用数据科学生命周期组织整门课。按官方笔记，生命周期环里「做完模型、得到结论」之后的下一步是什么？",
         "options": ["直接发布结论，流程结束", "回到提出的问题：用分析结果回答它，再评估是否要重新收集数据、再走一轮",
                     "把数据删掉", "换一个新题目，与原问题无关"],
         "answer": 1,
         "explain": "生命周期是环而不是直线：结论要回到最初的问题，很多时候据此再进入新一轮数据收集与分析（官方笔记 Introduction）。"},
        {"id": "q-lifecycle-infer", "type": "choice", "origin": "review",
         "title": "两种分析目标",
         "prompt": "官方笔记把生命周期里的分析分成几类。预测「明年房价」和回答「过去十年房价涨了多少、为什么」分别对应哪类？",
         "options": ["都是探索性数据分析", "前者是推断/解释，后者是预测", "前者是预测，后者是推断/解释", "都是预测"],
         "answer": 2,
         "explain": "预测关心还没发生的量；推断/解释用已收集的数据回答关于世界的问题（教材第 1 章 1.3 节）。"},
    ],
    "lec02": [
        {"id": "q-pd-loc", "type": "text", "origin": "official",
         "title": "loc 与 iloc（官方笔记练习）",
         "prompt": "pandas 里按**标签**选取行/列用哪个访问器？（写方法名，不带括号）",
         "answer": [".loc", "loc"],
         "explain": "`.loc` 按标签选取，`.iloc` 按整数位置选取（官方笔记 Pandas I；写 `loc` / `.loc` 都算对）。"},
        {"id": "q-pd-series-df", "type": "choice", "origin": "review",
         "title": "Series 与 DataFrame",
         "prompt": "关于 pandas 的 Series 和 DataFrame，哪个说法是对的？",
         "options": ["Series 是一维带标签数组，DataFrame 是二维表格（可看成共享索引的若干 Series 列）",
                     "Series 是二维的，DataFrame 是一维的", "两者只是同一个类的两个名字", "DataFrame 不能有列名"],
         "answer": 0,
         "explain": "Series = 一维带索引的数组；DataFrame = 行列都有标签的二维表，每一列是一个 Series（官方笔记 Pandas I）。"},
    ],
    "lec03": [
        {"id": "q-groupby", "type": "text", "origin": "official",
         "title": "分组聚合（官方笔记）",
         "prompt": "pandas 里「按某列的值分组、对每组求每行的特征统计」的组合方法名是什么？（写方法名，不带括号）",
         "answer": ["groupby"],
         "explain": "`df.groupby(col)` 返回分组对象，再接 `.agg`/`.mean` 等聚合（官方笔记 Pandas II）。"},
        {"id": "q-pd-join", "type": "choice", "origin": "review",
         "title": "pandas 合并",
         "prompt": "两个 DataFrame 想按共同的键列拼在一起，pandas 的函数是？",
         "options": ["pd.merge(df1, df2, on=\"key\")", "pd.glue(df1, df2)", "df1 + df2", "pd.stack(df1, df2)"],
         "answer": 0,
         "explain": "`pd.merge` 是 pandas 的连接操作，等价于 SQL 的 JOIN（官方笔记 Pandas II；SQL 一讲会对照讲）。"},
    ],
    "lec04": [
        {"id": "q-pd-pivot", "type": "choice", "origin": "official",
         "title": "透视表（官方笔记）",
         "prompt": "官方笔记里把「分组 + 透视」讲成两个过程。`pivot_table` 做的事情是什么？",
         "options": ["把长表转成宽表：一个分组变量做行索引、另一个做列，单元格里放聚合值",
                     "把宽表转成长表", "按行号排序", "删除缺失值"],
         "answer": 0,
         "explain": "groupby 产生长表（分组变量成一列）；pivot_table 产生宽表（两组变量分别做行列，是 groupby 的另一种摆法）。"},
        {"id": "q-time-series", "type": "choice", "origin": "review",
         "title": "时间序列的分组",
         "prompt": "对带时间戳的数据按「每星期」聚合，pandas 里最自然的做法是？",
         "options": ["手写循环逐行判断星期", "用 resample / DatetimeIndex + Grouper 按时间频率分组",
                     "把日期列删掉", "转成字符串再切前 10 个字符"],
         "answer": 1,
         "explain": "时间频率分组用 `df.resample(...)` 或 `Grouper(key=..., freq=...)`（官方笔记 Pandas III 时间序列一节）。"},
    ],
    "lec05": [
        {"id": "q-eda-gran", "type": "choice", "origin": "official",
         "title": "粒度（官方笔记 EDA）",
         "prompt": "EDA 检查数据时问「每一行代表什么」，这是在检查数据的什么性质？",
         "options": ["粒度（granularity）", "颜色", "文件大小", "主键的唯一性"],
         "answer": 0,
         "explain": "行代表一个人、一次就诊还是一天的汇总，直接决定能回答什么问题——粒度是 EDA 的第一问（官方笔记 EDA）。"},
        {"id": "q-eda-faith", "type": "choice", "origin": "review",
         "title": "数据保真度",
         "prompt": "发现数据里「2000 年前的部分年份 HIV 发病人数是 0」其实表示「缺失」，这属于 EDA 哪一步的问题？",
         "options": ["范围（scope）", "时间性（temporality）", "保真度（faithfulness）：值看起来合法但语义错误", "粒度"],
         "answer": 2,
         "explain": "保真度指数据能否如实反映世界：0 被当占位符、异常值、重复行、不一致编码都是保真度问题（官方笔记 EDA / 教材第 9 章）。"},
    ],
    "lec06": [
        {"id": "q-regex-caps", "type": "choice", "origin": "official",
         "title": "正则基础（官方笔记）",
         "prompt": "正则 `\\d{3}-\\d{4}` 匹配下列哪个字符串？",
         "options": ["555-1234", "5551234", "(555) 1234", "555-12"],
         "answer": 0,
         "explain": "`\\d` 匹配一个数字，`{3}` 重复三次，中间一个字面 `-`，再 4 个数字（官方笔记 Regex）。"},
        {"id": "q-regex-greedy", "type": "choice", "origin": "official",
         "title": "贪婪与非贪婪",
         "prompt": "正则 `<.+>` 应用在 `'<a><b>'` 上做 `re.search(...).group()`，贪婪版返回什么？",
         "options": ["<a>", "<a><b>", "a", "整个字符串去掉尖括号"],
         "answer": 1,
         "explain": "`.+` 贪婪，尽量多吃，所以一路匹配到最后一个 `>`，得到 `<a><b>`；要只到第一个 `>` 用非贪婪 `.+?`（官方笔记 Regex）。"},
    ],
    "lec07": [
        {"id": "q-viz-enc", "type": "choice", "origin": "official",
         "title": "编码（官方笔记）",
         "prompt": "把每个数据点画成 (x, y) 位置，这种编码通道属于哪一类？",
         "options": ["分位数", "位置编码（最精确的通道）", "排序", "分布"],
         "answer": 1,
         "explain": "位置编码是人眼判读最精确的通道；长度次之；角度/面积更差（官方笔记 Visualization I 的编码排序）。"},
        {"id": "q-viz-hist", "type": "choice", "origin": "review",
         "title": "直方图的 bin",
         "prompt": "直方图把连续数据切成区间计数。bin 宽度太大会发生什么？",
         "options": ["分布细节全被抹平，重要的峰谷看不见", "图会报错", "点太多", "纵轴一定变成密度"],
         "answer": 0,
         "explain": "bin 太大欠平滑、太小过拟合，都要试几档（官方笔记 Visualization I / 教材第 11 章）。"},
    ],
    "lec08": [
        {"id": "q-viz-scale", "type": "choice", "origin": "review",
         "title": "变换标度（官方案例）",
         "prompt": "1970 年美国收入对数图上被问到「多少收入时曲线预测到患病率 0」，用的是什么变换？",
         "options": ["对数变换后反解（10 的幂）", "线性外推", "平方根", "不用变换"],
         "answer": 0,
         "explain": "y 轴对数化后，把目标值在对数标度上读出、再 10^x 还原（官方笔记 Visualization II 的 1970 收入对数案例）。"},
        {"id": "q-viz-smooth", "type": "text", "origin": "review",
         "title": "平滑方法",
         "prompt": "在散点图上估计趋势线（不开参数模型）的常见平滑器是什么？（英文缩写或全称）",
         "answer": ["LOESS", "LOWESS", "loess"],
         "explain": "LOESS/LOWESS 局部加权回归：每个点用邻域内的点拟合低阶多项式，是官方可视化笔记里画平滑曲线用的方法。"},
    ],
    "lec09": [
        {"id": "q-srs", "type": "text", "origin": "official",
         "title": "简单随机抽样（官方笔记）",
         "prompt": "从 N 个个体里等概率、无放回地抽 n 个，这种抽样方案叫什么？（中文名）",
         "answer": ["简单随机抽样", "SRS", "简单随机样本"],
         "explain": "SRS：每个大小为 n 的子集被抽中的概率相同（官方笔记 Sampling）。"},
        {"id": "q-bias-ecdf", "type": "choice", "origin": "review",
         "title": "样本量与偏差",
         "prompt": "为什么大样本救不了有偏的抽样方案（官方用 1936 年《文学文摘》民调说明）？",
         "options": ["样本越大计算越慢", "偏差是系统性错位：再多样本也只是更精确地估计错的目标",
                     "大样本一定更贵", "样本大了方差会变大"],
         "answer": 1,
         "explain": "大样本降低方差，不消除偏差；《文学文摘》收到 240 万份回函仍大错，因为抽样框（订户、电话簿）根本偏向有钱人（官方笔记 Sampling / 教材第 2 章）。"},
    ],
    "lec10": [
        {"id": "q-model-def", "type": "choice", "origin": "official",
         "title": "什么是模型",
         "prompt": "官方笔记给模型的定义是什么？",
         "options": ["模型是现实的简化，用设定好的模式规则生成数据", "模型等于机器学习库", "模型必须用神经网络", "模型是数据库的表"],
         "answer": 0,
         "explain": "model = 现实的简化 + 生成数据的规则模式；回归、分类都是给这个框架选损失、选假设（官方笔记 Modeling）。"},
        {"id": "q-slr-slope", "type": "text", "origin": "review",
         "title": "最小二乘斜率",
         "prompt": "一元简单线性回归用最小化均方误差求参数，斜率的闭式解是 $\frac{\\text{Cov}(x, y)}{\\text{Var}(x)}$ 还是 $\frac{\\text{Var}(x)}{\\text{Cov}(x, y)}$？",
         "answer": ["Cov(x, y) / Var(x)", "协方差除以方差", "cov(x,y)/var(x)"],
         "explain": "$\\hat{\\theta}_1 = \\frac{\\text{Cov}(x,y)}{\\text{Var}(x)}$，$\\hat{\\theta}_0 = \\bar{y} - \\hat{\\theta}_1\\bar{x}$（官方笔记 SLR）。"},
    ],
    "lec11": [
        {"id": "q-loss-mae-med", "type": "choice", "origin": "official",
         "title": "MAE 与中位数（官方笔记核心结论）",
         "prompt": "常数模型 $\\hat{y} = c$ 下，最小化**平均绝对误差**（MAE）得到的最优常数 c 是什么？",
         "options": ["均值", "中位数", "众数", "0"],
         "answer": 1,
         "explain": "MAE 在中位数处最小、MSE 在均值处最小——这是官方笔记的核心对比（也解释了为什么缩尾后 MSE 模型变了而 MAE 模型没变）。"},
        {"id": "q-loss-robust", "type": "choice", "origin": "official",
         "title": "MSE 对离群点",
         "prompt": "官方笔记里把数据最大值换成 100 后重画损失曲线，结论是？",
         "options": ["MSE 的最优常数被拉向离群点，MAE 的几乎不动", "MAE 的最优常数被拉向离群点，MSE 的不动",
                     "两者都被拉走同样的量", "两者都不变"],
         "answer": 0,
         "explain": "平方损失对大误差罚得重，离群点把均值（MSE 最优）拉走；绝对损失对单点不敏感，中位数稳（官方笔记 Loss Functions）。"},
    ],
    "lec12": [
        {"id": "q-ols-design", "type": "text", "origin": "official",
         "title": "设计矩阵",
         "prompt": "多元线性回归 $\\hat{y} = X\\theta$ 里，$X$ 的每一行通常以什么开头（截距项）？",
         "answer": ["1", "常数 1", "one"],
         "explain": "第一列全为 1 对应截距 $\\theta_0$（官方笔记 OLS / 教材第 15 章）。"},
        {"id": "q-ols-normal", "type": "text", "origin": "official",
         "title": "正则方程",
         "prompt": "OLS 的闭式解是 $\\hat{\\theta} = (X^TX)^{-1}X^Ty$。当 $X^TX$ 不可逆（特征列共线）时会怎样？",
         "answer": ["无解或多解，矩阵不可逆，最小二乘解不唯一", "不可逆，解不唯一", "矩阵奇异，解不唯一"],
         "explain": "列共线 → $X^TX$ 奇异 → 参数有无穷多组同样损失最小的解；实践中要去掉共线列或加正则化（官方笔记 OLS）。"},
    ],
    "lec13": [
        {"id": "q-gd-update", "type": "text", "origin": "official",
         "title": "梯度下降更新式",
         "prompt": "梯度下降的参数更新式是 $\\theta := \\theta - \\alpha\\nabla_\\theta L$。式中的 $\\alpha$ 叫什么？",
         "answer": ["学习率", "步长", "learning rate"],
         "explain": "$\\alpha$ 是学习率（步长）：太小收敛慢，太大可能在谷底两侧来回震荡甚至发散（官方笔记 Gradient Descent）。"},
        {"id": "q-gd-convex", "type": "choice", "origin": "official",
         "title": "凸性（官方笔记）",
         "prompt": "官方笔记说凸损失函数对梯度下降有什么好处？",
         "options": ["任何局部极小都是全局极小，沿着负梯度走一定能到全局最优",
                     "不需要学习率", "一定一步收敛", "凸性让梯度不存在"],
         "answer": 0,
         "explain": "凸函数没有「假谷」；合适步长下 GD 收敛到全局最优。MSE 关于线性模型参数是凸的（官方笔记 GD：凸性一节）。"},
    ],
    "lec14": [
        {"id": "q-fe-onehot", "type": "choice", "origin": "official",
         "title": "独热编码",
         "prompt": "把取值为 {红, 绿, 蓝} 的分类特征给线性回归用，官方讲的处理办法是？",
         "options": ["直接把颜色换成 1/2/3", "独热编码：每个取值一列 0/1 指示列（去掉其中一列避免共线）",
                     "删掉这个特征", "取哈希"],
         "answer": 1,
         "explain": "1/2/3 会强加假的顺序；独热编码让每类有自己的系数，通常留 k-1 列防完全共线（官方笔记 Feature Engineering）。"},
        {"id": "q-fe-polynomial", "type": "text", "origin": "review",
         "title": "特征工程",
         "prompt": "线性模型怎么拟合弯曲的关系？给 x 升幂（加 $x^2$、$x^3$ 列）这个手法叫什么变换？",
         "answer": ["多项式变换", "polynomial", "多项式特征"],
         "explain": "多项式特征变换：对 x 幂次升阶，模型对这些新特征仍是线性的（官方笔记 Feature Engineering / 教材第 15 章 15.7 节）。"},
    ],
}

PRACTICE.update({
    "lec15": [
        {"id": "q-hce-fair", "type": "choice", "origin": "review",
         "title": "案例研究的教训",
         "prompt": "CCAO 房屋估价案例（官方第 15 讲）指出直接拿历史成交价训练模型可能带来什么社会问题？",
         "options": ["模型太慢", "历史数据里的系统性低估（如少数社区常年被低估）被模型延续甚至放大",
                     "代码无法部署", "特征太多画不出图"],
         "answer": 1,
         "explain": "模型会复制数据里的历史偏见：估价低 → 税低 → 社区投入少 → 更被低估。案例研究讨论了审计与公平性度量（官方案例研究讲义）。"},
    ],
    "lec16": [
        {"id": "q-cv-kfold", "type": "choice", "origin": "official",
         "title": "K 折交叉验证（官方笔记）",
         "prompt": "5 折交叉验证怎么做？",
         "options": ["把训练集分 5 份，轮流拿 1 份当验证集、其余 4 份训练，5 次误差取平均",
                     "把测试集分 5 份", "训练 5 个不同模型不分工", "随机抽 5 个点"],
         "answer": 0,
         "explain": "K 折 CV 让每个数据点都当过一次验证，超参数选择的方差更小（官方笔记 Cross-Validation and Regularization）。"},
        {"id": "q-ridge-lambda", "type": "choice", "origin": "official",
         "title": "岭回归与 Lasso（官方笔记）",
         "prompt": "岭回归和 Lasso 加的惩罚项分别是？",
         "options": ["都是 $\\sum\\theta_i^2$", "岭回归罚 $\\sum\\theta_i^2$（L2），Lasso 罚 $\\sum|\\theta_i|$（L1）",
                     "岭回归罚 L1，Lasso 罚 L2", "都不罚系数"],
         "answer": 1,
         "explain": "L2 平滑地缩系数、不做特征选择；L1 的尖点能把小系数压成 0，自带稀疏选择（官方笔记 Regularization）。"},
    ],
    "lec17": [
        {"id": "q-rv-iid", "type": "choice", "origin": "official",
         "title": "独立同分布（官方笔记）",
         "prompt": "官方用「抽票放回抽奖」引出随机变量。「独立同分布（i.i.d.）」要求样本满足什么？",
         "options": ["每个样本来自同一个分布，且互相不影响（知道一个不改变其他的分布）",
                     "样本必须正态分布", "样本必须互不相等", "样本必须无穷多"],
         "answer": 0,
         "explain": "i.i.d. = 同分布 + 相互独立，是大数定律和 CLT 的前提（官方笔记 Random Variables / 概率复习）。"},
        {"id": "q-clt", "type": "text", "origin": "official",
         "title": "中心极限定理",
         "prompt": "中心极限定理说：样本均值的分布随着 n 增大趋于什么分布？",
         "answer": ["正态分布", "normal", "高斯分布", "normal distribution"],
         "explain": "不管总体什么形状，$\\bar{X}_n$ 标准化后收敛到 $\\mathcal{N}(0,1)$——推断与置信区间都靠它（官方笔记 CLT 一节）。"},
    ],
    "lec18": [
        {"id": "q-est-mse", "type": "text", "origin": "official",
         "title": "风险分解（官方笔记核心公式）",
         "prompt": "估计量的风险（期望误差平方）可分解为「偏差² + ?」。第二项是什么？",
         "answer": ["方差", "variance", "Var"],
         "explain": "$\\text{Risk}(\\hat{\\theta}) = \\text{Bias}^2 + \\text{Var}$：偏差是系统性偏离，方差是随样本波动的幅度（官方笔记 Estimators, Bias, and Variance）。"},
        {"id": "q-est-tradeoff", "type": "choice", "origin": "official",
         "title": "偏差—方差权衡",
         "prompt": "模型越复杂（比如多项式次数越高），通常怎么变？",
         "options": ["偏差降、方差升：训练误差降、测试误差先降后升（过拟合）", "偏差升、方差降",
                     "偏差和方差都降", "偏差和方差都不变"],
         "answer": 0,
         "explain": "这就是 U 形测试误差曲线与模型选择的依据（官方笔记 / 教材第 16 章风险一节）。"},
    ],
    "lec19": [
        {"id": "q-boot-percent", "type": "choice", "origin": "official",
         "title": "自助法（Bootstrap）",
         "prompt": "百分位自助法（percentile bootstrap）求参数 95% 置信区间的步骤是？",
         "options": ["从样本有放回重采样 B 次，每次算统计量，取 B 个值的 2.5% 与 97.5% 分位点",
                     "把样本复制 B 份", "从正态总体重新抽样", "把数据排序取中间 95%"],
         "answer": 0,
         "explain": "重采样分布代替真抽样分布；对没有闭式解的统计量也适用（官方笔记 Inference 一讲）。"},
        {"id": "q-boot-ci-mean", "type": "text", "origin": "review",
         "title": "自助法的条件",
         "prompt": "自助法把样本当成什么来摸清统计量的波动？",
         "answer": ["总体", "把样本当成总体", "把样本视为总体"],
         "explain": "「样本是总体的画像」：从样本里有放回再抽，模拟「从总体再抽一次样本」的变异性（官方笔记 / 教材第 17 章）。"},
    ],
    "lec20": [
        {"id": "q-sql-select", "type": "text", "origin": "official",
         "title": "SQL 查询结构（官方笔记）",
         "prompt": "SQL 查询里各子句的书写顺序：`SELECT … FROM … WHERE … GROUP BY … HAVING … __ __`，最后两个子句是？（两个词，按顺序，空格分隔）",
         "answer": ["ORDER BY LIMIT", "order by limit"],
         "explain": "`ORDER BY` 排序、`LIMIT` 截取前若干行（官方笔记 SQL I 的子句顺序图）。"},
        {"id": "q-sql-where-having", "type": "choice", "origin": "official",
         "title": "WHERE 与 HAVING",
         "prompt": "要过滤**聚合之后**的组（如「只看平均分 > 80 的班级」），该用哪个子句？",
         "options": ["WHERE", "HAVING", "GROUP BY", "LIMIT"],
         "answer": 1,
         "explain": "WHERE 在分组前对行过滤；HAVING 对 GROUP BY 产生的组过滤（官方笔记 SQL I/II）。"},
    ],
    "lec21": [
        {"id": "q-sql-join", "type": "choice", "origin": "official",
         "title": "连接类型",
         "prompt": "想保留左表全部行、右表没有匹配就填 NULL，用哪种连接？",
         "options": ["INNER JOIN", "LEFT JOIN", "CROSS JOIN", "UNION"],
         "answer": 1,
         "explain": "LEFT (OUTER) JOIN 保左表全行；INNER 只留两边都匹配的（官方笔记 SQL II）。"},
        {"id": "q-sql-null", "type": "choice", "origin": "review",
         "title": "NULL 的比较",
         "prompt": "`WHERE x <> 5` 会返回 x 为 NULL 的行吗？",
         "options": ["会", "不会：NULL 与任何值比较都是未知（unknown），NULL 行要靠 IS NULL 筛",
                     "取决于数据库版本", "只在 MySQL 里会"],
         "answer": 1,
         "explain": "三值逻辑：NULL 比较 = NULL；`WHERE` 只保留真（TRUE），所以要用 `IS NULL` / `IS NOT NULL`（官方笔记 SQL I 的 NULL 一节）。"},
    ],
    "lec22": [
        {"id": "q-log-sigmoid", "type": "text", "origin": "official",
         "title": "Sigmoid 函数",
         "prompt": "逻辑回归把线性得分映射到 $(0,1)$ 概率的函数 $\\sigma(t) = \\frac{1}{1+e^{-t}}$ 叫什么函数？",
         "answer": ["sigmoid", "S 形函数", "逻辑函数", "logistic"],
         "explain": "sigmoid/logistic 函数把实数压进 (0,1)（官方笔记 Logistic Regression I）。"},
        {"id": "q-log-why", "type": "choice", "origin": "official",
         "title": "为什么用交叉熵",
         "prompt": "逻辑回归用交叉熵损失而不是均方误差的原因是？",
         "options": ["MSE 对 0/1 标签不是凸的，交叉熵关于参数是凸的",
                     "MSE 算起来更慢", "交叉熵不需要学习率", "没有原因，纯偏好"],
         "answer": 0,
         "explain": "对 sigmoid 输出套 MSE 会得到非凸损失、优化难；负对数似然（交叉熵）凸且梯度形式简洁 $\\sigma(X\\theta)-y$（官方笔记 Logistic Regression）。"},
    ],
    "lec23": [
        {"id": "q-clf-threshold", "type": "choice", "origin": "official",
         "title": "决策边界与阈值",
         "prompt": "逻辑回归输出概率 0/1 时通常取 $\\sigma(X\\theta) \\ge 0.5$。把阈值从 0.5 调到 0.9 会怎样？",
         "options": ["判为正类的更谨慎：查准率一般升高、查全率下降", "查全率升高", "查准率和查全率都升", "没有影响"],
         "answer": 0,
         "explain": "阈值控制查准/查全的折中：调高阈值砍掉边缘的正预测（官方笔记 Logistic Regression II 的决策规则一节）。"},
        {"id": "q-clf-linear", "type": "choice", "origin": "review",
         "title": "逻辑回归的边界",
         "prompt": "逻辑回归在特征空间里的决策边界是什么形状？",
         "options": ["线性（超平面）", "永远是曲线", "与特征数无关", "随机"],
         "answer": 0,
         "explain": "边界 $\\sigma(X\\theta)=0.5$ 即 $X\\theta=0$，是线性的；弯曲边界要靠特征工程（多项式项）。"},
    ],
    "lec24": [
        {"id": "q-pca-idea", "type": "choice", "origin": "official",
         "title": "PCA 的目标",
         "prompt": "主成分分析（PCA）找的第一主成分是什么？",
         "options": ["数据方差最大的方向（数据中心化后投影散布最大的单位向量）",
                     "均值最大的方向", "把两列对调的变换", "离群点最多的方向"],
         "answer": 0,
         "explain": "第一主成分 = 中心化后使投影方差最大的方向；第二主成分与之正交，依此类推（官方笔记 PCA I）。"},
        {"id": "q-pca-matrix", "type": "text", "origin": "official",
         "title": "PCA 的矩阵工具",
         "prompt": "把中心化数据的协方差矩阵做特征分解，得到主成分。协方差矩阵$X^TX$（的比例项）的特征向量就是什么？（中文短语）",
         "answer": ["主成分方向", "主成分", "载荷向量", "主轴"],
         "explain": "协方差矩阵的特征向量给主方向、特征值给各方向方差；SVD 是等价算法（官方笔记 PCA I/II）。"},
    ],
    "lec25": [
        {"id": "q-pca-svd", "type": "choice", "origin": "official",
         "title": "用 SVD 做 PCA",
         "prompt": "对中心化数据矩阵 X 做 SVD：$X = U\\Sigma V^T$。主成分加载（loading）在哪个矩阵里？",
         "options": ["$V$（右奇异向量）", "$U$（左奇异向量）", "$\\Sigma$ 的对角线", "$V^T$ 的行号"],
         "answer": 0,
         "explain": "$V$ 的列是主方向；$\\Sigma$ 的奇异值平方给出各成分的方差（官方笔记 PCA II）。"},
        {"id": "q-pca-std", "type": "choice", "origin": "review",
         "title": "PCA 之前要做什么",
         "prompt": "各列量纲差很多（美元、岁、平方米）时，直接做 PCA 会有什么问题？",
         "options": ["方差最大的方向被量纲大的列霸占，结果没有意义——要先标准化各列",
                     "没有问题", "PCA 会自动标准化", "只要行数够多就行"],
         "answer": 0,
         "explain": "PCA 看方差，方差随单位缩放；量纲不一的表要先 z-score 标准化再 PCA（官方笔记 PCA 实践部分）。"},
    ],
    "lec26": [
        {"id": "q-kmeans-step", "type": "choice", "origin": "official",
         "title": "K-means 交替步（官方笔记）",
         "prompt": "K-means 每轮迭代做哪两步？",
         "options": ["① 把每个点分给最近的中心；② 把每个中心移到它成员的均值", "① 随机重抽中心；② 排序",
                     "① 标准化；② 投影", "① 删离群点；② 重算均值"],
         "answer": 0,
         "explain": "「分配—更新」两步交替直到不动点；每轮损失（到中心的平方距离和）单调不增（官方笔记 Clustering）。"},
        {"id": "q-kmeans-init", "type": "choice", "origin": "official",
         "title": "初始化与局部最优",
         "prompt": "K-means 结果依赖初始中心，官方笔记缓解这个问题的做法是？",
         "options": ["多次随机初始化取损失最小的一次（如 k-means++ 的远点抽样）", "不用缓解",
                     "永远用全零初始化", "把 K 设成样本数"],
         "answer": 0,
         "explain": "K-means 只保证收敛到局部最优；多次重启 / k-means++ 初始化是标准做法（官方笔记 Clustering）。"},
    ],
    "lec27": [
        {"id": "q-llm-token", "type": "choice", "origin": "review",
         "title": "大语言模型的输入",
         "prompt": "大语言模型（LLM）把文本先切成的单位叫什么？",
         "options": ["token（词元）", "像素", "字节", "进程"],
         "answer": 0,
         "explain": "文本先分词（tokenization）成 token 序列，模型逐个预测下一个 token（讲座 27 概览）。"},
    ],
    "decision-tree": [
        {"id": "q-dt-entropy", "type": "text", "origin": "official",
         "title": "决策树的分裂准则",
         "prompt": "决策树选分裂变量时常最大化信息增益，其基础量度是什么？（名词）",
         "answer": ["熵", "entropy", "信息熵"],
         "explain": "信息增益 = 分裂前的熵 − 分裂后子节点熵的加权平均；也可用基尼系数（官方决策树笔记）。"},
        {"id": "q-dt-overfit", "type": "choice", "origin": "review",
         "title": "决策树的过拟合",
         "prompt": "不加限制的单棵决策树把训练集分到每片叶子一个点，会发生什么？训练误差是多少？",
         "options": ["0，但测试误差大：经典的过拟合", "也是最大值", "不变", "树会停止生长"],
         "answer": 0,
         "explain": "树可以无限细分 memorize 训练集；要靠最大深度、最小叶样本数等超参数或随机森林来控制（官方决策树笔记）。"},
    ],
    "appendix-prob": [
        {"id": "q-prob-bayes", "type": "text", "origin": "official",
         "title": "贝叶斯公式（教材附录）",
         "prompt": "$P(A\\mid B) = \\frac{P(B\\mid A)P(A)}{P(B)}$ 叫什么公式？",
         "answer": ["贝叶斯公式", "贝叶斯定理", "Bayes"],
         "explain": "由条件概率定义直接推出；教材附录 A 用它做医疗检测等经典例题。"},
    ],
    "appendix-vector": [
        {"id": "q-vec-orth", "type": "choice", "origin": "official",
         "title": "正交（教材附录 B）",
         "prompt": "两个向量正交（垂直）的代数条件是什么？",
         "options": ["内积（点积）为 0", "长度相等", "至少一个为零向量", "坐标逐项相等"],
         "answer": 0,
         "explain": "$u \\cdot v = 0$ 即正交；PCA 的各主成分正是两两正交的方向（教材附录 B）。"},
    ],
})

# ---------------------------------------------------------------- 作业条目（OJ 作业包，题目见 content/oj/assignments/data100/）
HOMEWORKS = [
    # (item_id, module 归属, 标题, 学时)
    ("hw01", "unit-2", "作业 1：数据清洗与正则表达式（纯 Python）", 4),
    ("hw03", "unit-4", "作业 3：最小二乘、梯度下降与正则化（纯 Python）", 5),
    ("hw02", "unit-5", "作业 2：SQL 数据分析（SQLite）", 4),
    ("hw04", "unit-6", "作业 4：逻辑回归与分类评估（纯 Python）", 5),
    ("hw05", "unit-6", "作业 5：主成分分析与聚类（纯 Python）", 4),
]

UNIT_TITLES = {
    "start": "开始之前",
    "unit-1": "第一单元：数据科学生命周期",
    "unit-2": "第二单元：Pandas 与数据整理",
    "unit-3": "第三单元：可视化与抽样",
    "unit-4": "第四单元：建模与回归",
    "unit-5": "第五单元：推断与 SQL",
    "unit-6": "第六单元：分类与无监督学习",
    "appendix": "附录（选学）",
    "final": "结课考核",
}


# 官方笔记在 ds100.org/course-notes 的部署路径（按 sp25 课表 Note 链接核对）
NOTE_URL = {
    "lec01": "intro_lec/introduction.html", "lec02": "pandas_1/pandas_1.html", "lec03": "pandas_2/pandas_2.html",
    "lec04": "pandas_3/pandas_3.html", "lec05": "eda/eda.html", "lec06": "regex/regex.html",
    "lec07": "visualization_1/visualization_1.html", "lec08": "visualization_2/visualization_2.html",
    "lec09": "sampling/sampling.html", "lec10": "modeling_slr/modeling_slr.html",
    "lec11": "constant_model_loss_transformations/loss_transformations.html", "lec12": "ols/ols.html",
    "lec13": "gradient_descent/gradient_descent.html", "lec14": "feature_engineering/feature_engineering.html",
    "lec15": "case_study_HCE/case_study_HCE.html", "lec16": "cv_regularization/cv_reg.html",
    "lec17": "probability_1/probability_1.html", "lec18": "probability_2/probability_2.html",
    "lec19": "inference_causality/inference_causality.html", "lec20": "sql_I/sql_I.html",
    "lec21": "sql_II/sql_II.html", "lec22": "logistic_regression_1/logistic_reg_1.html",
    "lec23": "logistic_regression_2/logistic_reg_2.html", "lec24": "pca_1/pca_1.html",
    "lec25": "pca_2/pca_2.html", "lec26": "clustering/clustering.html",
    "decision-tree": "_decision_tree/decision_tree.html",
}


def lecture_item(entry, no):
    item_id, zh, en, kind, note, bili, yt, reading, periods = entry
    videos = []
    if bili:
        videos.append({"kind": "video", "label": "讲座录像 · Data 100 2024 春（B 站，中英字幕）", "url": BILI + str(bili)})
    if yt:
        videos.append({"kind": "video", "label": "官方录像 · Data 100 2025 春 第 %d 讲（YouTube）" % no, "url": YT + yt})
    links = []
    if no and no in SLIDES:
        links.append({"kind": "slides", "label": "官方幻灯片（2025 春）", "url": S % SLIDES[no]})
    if item_id in NOTE_URL:
        links.append({"kind": "notes", "label": "官方课程笔记（英文原文）", "url": NOTES_URL + NOTE_URL[item_id]})
    links += [{"kind": "textbook", "label": lab, "url": u} for lab, u in reading]
    return {
        "id": item_id, "kind": "lecture", "title": zh, "periods": periods,
        "pages": [{"id": item_id, "title": zh}],
        "videos": videos, "links": links, "practice": PRACTICE.get(item_id, []),
    }


def build_course():
    old = json.load(open(os.path.join(OUT, "course.json"), encoding="utf8"))

    modules = []
    start = {
        "id": "start", "title": UNIT_TITLES["start"],
        "items": [{
            "id": "guide", "kind": "reading", "title": "学习指南：怎样走完这门课", "periods": 1,
            "pages": [{"id": "guide", "title": "学习指南：怎样走完这门课"}],
            "videos": [], "links": [], "practice": [],
        }],
    }
    modules.append(start)

    def unit(uid, items):
        return {"id": uid, "title": UNIT_TITLES[uid], "items": items}

    mods = {}
    mods["unit-1"] = []
    mods["unit-2"] = []
    mods["unit-3"] = []
    mods["unit-4"] = []
    mods["unit-5"] = []
    mods["unit-6"] = []
    for no, entry in enumerate(LECTURES, 1):
        it = lecture_item(entry, no)
        if entry[0] == "lec27":
            it["optional"] = True
        uid = {"lec01": "unit-1", "lec02": "unit-2", "lec03": "unit-2", "lec04": "unit-2", "lec05": "unit-2",
               "lec06": "unit-2", "lec07": "unit-3", "lec08": "unit-3", "lec09": "unit-3",
               "lec10": "unit-4", "lec11": "unit-4", "lec12": "unit-4", "lec13": "unit-4", "lec14": "unit-4",
               "lec15": "unit-4", "lec16": "unit-4", "lec17": "unit-5", "lec18": "unit-5", "lec19": "unit-5",
               "lec20": "unit-5", "lec21": "unit-5", "lec22": "unit-6", "lec23": "unit-6", "lec24": "unit-6",
               "lec25": "unit-6", "lec26": "unit-6", "lec27": "unit-6"}[entry[0]]
        mods[uid].append(it)

    # 决策树（选学）
    dt = lecture_item(EXTRA_LECTURES[0], None)
    dt["optional"] = True
    mods["unit-6"].append(dt)

    # 作业条目
    for hw_id, uid, title, periods in HOMEWORKS:
        mods[uid].append({
            "id": hw_id, "kind": "assignment", "title": title, "periods": periods,
            "pages": [{"id": hw_id, "title": title}],
            "videos": [], "links": [], "practice": [],
        })

    # 附录（选学）
    appendix_items = []
    for entry in APPENDIX:
        it = lecture_item(entry, None)
        it["optional"] = True
        appendix_items.append(it)

    for uid in ("unit-1", "unit-2", "unit-3", "unit-4", "unit-5", "unit-6"):
        modules.append(unit(uid, mods[uid]))
    modules.append(unit("appendix", appendix_items))
    modules.append(unit("final", [{
        "id": "exam-final", "kind": "exam", "title": "结课限时考核（改编自官方复习材料）", "periods": 3,
        "pages": [{"id": "exam-final", "title": "考核说明"}],
        "videos": [], "links": [], "practice": [],
    }]))

    course = {
        "format": "hiana-course@1",
        "slug": "data100",
        "title": "UCB Data 100：数据科学原理与技术（Principles and Techniques of Data Science）",
        "titleEn": "UCB Data 100: Principles and Techniques of Data Science",
        "category": old.get("category", "数据科学"),
        "provider": old.get("provider", "UC Berkeley"),
        "instructors": ["Narges Norouzi", "Josh Grossman"],
        "language": old.get("language", "Python"),
        "prerequisites": old.get("prerequisites", "Data8, CS61A，线性代数"),
        "difficulty": old.get("difficulty", 3),
        "hours": old.get("hours", "80 小时"),
        "summary": old.get("summary", ""),
        "tags": old.get("tags", []),
        "license": (
            "介绍文字 © csdiy.wiki，MIT 许可；讲义为 UC Berkeley Data 100 官方课程笔记与教材原文"
            "（ds100.org/course-notes、learningds.org，© UC Berkeley 数据科学课程组，CC BY-NC-ND 4.0），"
            "中文翻译 海纳协会（非官方机器翻译，仅供本校学习）；视频：官方 YouTube 录像与 B 站中英字幕转载"
        ),
        "intro": old.get("intro", {}),
        "links": [
            {"kind": "website", "label": "课程网站（2025 春存档）", "url": "https://ds100.org/sp25/"},
            {"kind": "textbook", "label": "官方教材 Learning Data Science", "url": "https://learningds.org/"},
            {"kind": "notes", "label": "官方课程笔记", "url": "https://ds100.org/course-notes/"},
            {"kind": "repo", "label": "课程资料仓库（GitHub）", "url": "https://github.com/DS-100"},
        ],
        "modules": modules,
    }
    return course


HANDWRITTEN = ["guide", "exam-final", "hw01", "hw02", "hw03", "hw04", "hw05", "lec27"]


def main():
    check_only = "--check" in sys.argv
    course = build_course()

    n_items = sum(len(m["items"]) for m in course["modules"])
    n_pr = sum(len(it.get("practice", [])) for m in course["modules"] for it in m["items"])
    print("对账：%d 模块 / %d 条目 / 练手题 %d 道" % (len(course["modules"]), n_items, n_pr))
    if check_only:
        return

    os.makedirs(OUT, exist_ok=True)

    # 英文原文页：官方课程笔记 / 教材笔记本汇编
    for entry in LECTURES + EXTRA_LECTURES + APPENDIX:
        item_id, zh, en, kind, note, bili, yt, reading, periods = entry
        if item_id in HANDWRITTEN or not note:
            continue
        body = source_page(entry)
        with open(os.path.join(OUT, item_id + ".en.md"), "w", encoding="utf8") as f:
            f.write(EN_DISCLAIMER + "\n" + body)

    # 手写双语页（学习指南、考核说明、作业说明、第 27 讲导读）
    for name in HANDWRITTEN:
        for lang in (".md", ".en.md"):
            src = os.path.join(HERE, name + lang)
            if not os.path.exists(src):
                raise SystemExit("缺手写页：%s" % src)
            shutil.copy(src, os.path.join(OUT, name + lang))

    with open(os.path.join(OUT, "course.json"), "w", encoding="utf8") as f:
        json.dump(course, f, ensure_ascii=False, indent=1)

    n_videos = sum(len(it.get("videos", [])) for m in course["modules"] for it in m["items"])
    print("data100 重建完成：%d 模块 / %d 条目 / 练手题 %d 道 / 视频源 %d 个"
          % (len(course["modules"]), n_items, n_pr, n_videos))


if __name__ == "__main__":
    main()
