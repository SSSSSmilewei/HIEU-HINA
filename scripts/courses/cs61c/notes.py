"""把官方 course-notes（MyST Markdown）转成站内讲义页。

官方笔记是 Jupyter Book 2（MyST）项目。实际用到的语法和站内转换：
- ::: 指令与 ``` 围栏式指令：note/tip/hint/warning 等提示框 → 引用块；
  exercise/solution → 官方练习，解答折叠成 <details>（同 MIT 18.06 译注页）；
- ```{code} c → ```c；```{math} … ``` 和 :::{math} → $$…$$；
- figure/image：图片改指 notes.cs61c.org 上的原图，说明文字斜体；figure 里嵌的
  iframe（Google Slides / YouTube）转成链接（站内 DOMPurify 不放行 iframe）；
- iframe → 「官方讲座视频」链接行；
- grid / card / tab-set 等布局容器 → 拍平成上下排列；tab-item 标题变粗体行；
  card 的 ^^^ 标题分隔行丢弃；list-table → Markdown 表格；
- {embed} #目标：站内解析不了跨文件嵌入，换成指向官方笔记页的链接行；
- (label)= 目标行、:label:/:class: 等指令选项 → 丢弃；
- @交叉引用 → 去掉 @，保留 id 供对照原文；
- <!-- … --> 多行注释原样保留（输出时也不可见）。

内容保持原文（© CS61C 课程组，CC BY-NC-ND 4.0，不得改写）；只做格式转换。
"""

import os
import re

NOTES_SITE = "https://notes.cs61c.org/content/"
LABELS = {"note": "注", "tip": "提示", "hint": "提示", "warning": "注意", "attention": "注意", "caution": "注意",
          "danger": "警告", "error": "错误", "important": "重要", "seealso": "另见", "admonition": "注",
          "epigraph": "引文", "blockquote": "引文"}
CALLOUTS = set(LABELS)
TRANSPARENT = {"grid", "grid-item", "grid-item-card", "card", "columns", "column",
               "container", "table", "content", "cell", "item", "tab-set"}  # 布局容器：拍平
SWALLOW = {"embed"}  # 跨文件嵌入：内容吞掉，给一个指向原文的链接
FENCE_CODE = {"code", "code-cell", "exec", "output", "console"}
COLLECT = {"figure", "iframe", "image", "list-table", "math"}  # 内容收着，关闭时统一输出
OPEN_RE = re.compile(r"^(\s*)(:::+)\s*\{([\w-]+)\}?\s*(.*)$")
OPT_RE = re.compile(r"^:(\w+):\s*(.*)$")
FENCE_RE = re.compile(r"^\s*(```+|~~~+)")
FENCE_OPEN_RE = re.compile(r"^\s*(```+|~~~+)\s*\{([\w-]+)\}?\s*(.*)$")
TARGET_RE = re.compile(r"^\([A-Za-z0-9_\-]+\)=\s*$")


def convert(text, topic):
    """一个 MyST 文件 → 站内 Markdown。topic：笔记目录名（解析图片相对路径用）。"""
    out = []
    stack = []   # 每层：{"colons": n, "name": str, "arg": str, "lines": list, "fence": bool}
    fence = None      # 当前未闭合的普通代码围栏符号
    fence_opts = False  # ```{code} 开头后跟着的 :选项: 行还没吐完
    fence_math = None  # 非 None 时是 ```{math} 收集中的 LaTeX 行
    comment = False
    for line in text.split("\n"):
        # HTML 多行注释：原样保留，不解析里面任何语法
        if comment:
            out.append(line)
            if "-->" in line:
                comment = False
            continue
        if "<!--" in line and "-->" not in line:
            comment = True
            out.append(line)
            continue
        # ```{math} 收集中
        if fence_math is not None:
            if FENCE_RE.match(line):
                out += ["$$"] + [l for l in fence_math if not OPT_RE.match(l.strip())] + ["$$"]
                fence_math = None
            else:
                fence_math.append(line)
            continue
        # 普通代码围栏内
        if fence is not None:
            if fence_opts and OPT_RE.match(line.strip()):
                continue  # 代码块的 :linenos:、:sync: 等选项
            fence_opts = False
            if TARGET_RE.match(line.strip()):
                continue
            out.append(line)
            if line.strip().startswith(fence) and set(line.strip()) <= {"`", "~"}:
                fence = None
            continue
        bare = FENCE_RE.match(line)
        bare_close = bare and set(line.strip()) <= {"`", "~"}
        # 围栏式指令（```{note} … ```）的关闭行
        if stack and stack[-1]["fence"] and bare_close:
            d = stack.pop()
            if d["name"] in CALLOUTS:
                out.append("")
            continue
        in_collector = stack and stack[-1]["name"] in COLLECT
        # 围栏开行
        if bare and not in_collector:
            fm = FENCE_OPEN_RE.match(line)
            if fm and fm.group(2):
                kind = fm.group(2)
                arg = (fm.group(3) or "").strip()
                if kind in FENCE_CODE:
                    fence = fm.group(1)[:3]
                    fence_opts = True
                    out.append(f"{fm.group(1)[:3]}{arg}")
                elif kind == "math":
                    fence_math = []
                else:  # ```{note} 标题 …… ```：围栏式指令
                    stack.append({"colons": 3, "name": kind, "arg": arg, "lines": [], "fence": True})
                    if kind in CALLOUTS:
                        out += ["", f"> **{LABELS[kind]}**" + (f"：{_at_ref(arg)}" if arg else "")]
                    elif kind in SWALLOW:
                        out += ["", f"> 此处官方笔记嵌入了另一节的内容（{arg or kind}），站内不重复收录，见课程笔记原文：<{NOTES_SITE + topic + '/'}>"]
                continue
            fence = bare.group(1)[:3]
            fence_opts = False
            out.append(line)
            continue
        # (label)= 目标行
        if TARGET_RE.match(line.strip()) and not in_collector:
            continue
        # ::: 关闭行
        m = re.match(r"^\s*(:::+)\s*$", line)
        if m and stack:
            c = len(m.group(1))
            while stack and stack[-1]["colons"] > c and not stack[-1]["fence"]:
                _close(out, stack.pop(), topic)
            if stack and stack[-1]["colons"] <= c and not stack[-1]["fence"]:
                _close(out, stack.pop(), topic)
            continue
        # ::: 开启行
        m = OPEN_RE.match(line)
        if m:
            name, arg = m.group(3), (m.group(4) or "").strip()
            stack.append({"colons": len(m.group(2)), "name": name, "arg": arg, "lines": [], "fence": False})
            if name in TRANSPARENT:
                pass
            elif name == "tab-item":
                out += ["", f"**【{_at_ref(arg) or '另一分支'}】**", ""]
            elif name in CALLOUTS:
                out += ["", f"> **{LABELS[name]}**" + (f"：{_at_ref(arg)}" if arg else "")]
            elif name == "exercise":
                out += ["", "**官方练习（先自己想一想，再展开解答对照）**"]
            elif name == "solution":
                out += ["", "<details>", "<summary>官方解答（英文）</summary>", ""]
            elif name == "code":
                out += ["", f"```{arg}", ""]  # :::{code} c 指令形式：当普通代码块
            elif name in COLLECT:
                pass  # 选项和标题在关闭时输出
            elif name in SWALLOW:
                out += ["", f"> 此处官方笔记嵌入了另一节的内容（{arg or name}），站内不重复收录，见课程笔记原文：<{NOTES_SITE + topic + '/'}>"]
            else:
                out.append(line)  # 不认识的指令：开行原样保留，内容照常透传
            continue
        # 收集器（figure / iframe / image / list-table / math）的内容
        if in_collector:
            stack[-1]["lines"].append(line)
            continue
        # 指令选项行（提示框的 :class: dropdown 等）丢弃
        if stack and OPT_RE.match(line.strip()):
            continue
        # card 的 ^^^ 标题分隔行
        if line.strip() == "^^^":
            continue
        if stack:
            top = {s["name"] for s in stack}
            if top & SWALLOW:
                continue  # embed 的原始内容吞掉
            if top & CALLOUTS and not (top & ({"exercise", "solution"} | COLLECT)):
                out.append("> " + _at_ref(line) if line.strip() else ">")
                continue
            out.append(_at_ref(line))
            continue
        out.append(_at_ref(line))
    while stack:
        _close(out, stack.pop(), topic)
    return "\n".join(out).strip("\n")


def _at_ref(line):
    """MyST 交叉引用 @xyz → xyz（站内解析不了目标，保留 id 供对照原文）。"""
    return re.sub(r"@([A-Za-z][A-Za-z0-9_\-]+)", r"\1", line)


def _close(out, d, topic):
    name = d["name"]
    if name in ("figure", "image"):
        opts, caption = {}, []
        for l in d["lines"]:
            m = OPT_RE.match(l.strip())
            if m and not caption:
                opts[m.group(1)] = m.group(2).strip().strip('"')
            else:
                caption.append(l.strip())
        src = d["arg"]
        if src and not src.startswith("http"):
            src = NOTES_SITE + topic + "/" + src
        embeds = re.findall(r"\{iframe\}\s*(\S+)", "\n".join(caption))
        caption = [_at_ref(c) for c in caption if not re.match(r"^(:\w+:|:::|```)", c)]
        out.append("")
        if src:
            out.append(f"![{opts.get('alt', '')}]({src})")
        for url in embeds:
            if "docs.google.com" in url:
                out += ["", f"> 📊 官方讲义幻灯片（Google Slides）：<{url}>"]
            else:
                out += ["", f"> 🎥 官方讲座视频（YouTube）：<{url}>"]
        cap = " ".join(c for c in caption if c)
        if cap:
            out += ["", f"*{cap}*"]
        out.append("")
    elif name == "iframe":
        opts = {}
        for l in d["lines"]:
            m = OPT_RE.match(l.strip())
            if m:
                opts[m.group(1)] = m.group(2).strip().strip('"')
        url = d["arg"]
        title = opts.get("title", "相关讲座视频")
        out += [f"> 🎥 官方讲座视频（YouTube）：《{title}》<{url}>", ""]
    elif name == "math":
        body = [l for l in d["lines"] if not OPT_RE.match(l.strip())]
        out += ["$$"] + body + ["$$"]
    elif name == "code":
        out += ["", "```"]
    elif name == "list-table":
        _emit_list_table(out, d)
    elif name in CALLOUTS:
        out.append("")
    elif name == "solution":
        out += ["", "</details>"]
    # exercise / 布局容器 / embed / 未知指令：关闭行不输出


def _emit_list_table(out, d):
    rows, row = [], None
    header_rows = 0
    for l in d["lines"]:
        s = l.strip()
        m = OPT_RE.match(s)
        if m and row is None:
            if m.group(1) == "header-rows":
                header_rows = int(m.group(2) or 0)
            continue
        if s.startswith("* - "):
            if row is not None:
                rows.append(row)
            row = [_at_ref(s[4:])]
        elif s.startswith("- ") and row is not None:
            row.append(_at_ref(s[2:]))
        elif s.startswith("*") or s.startswith("-"):
            continue
    if row is not None:
        rows.append(row)
    if not rows:
        return
    width = max(len(r) for r in rows)
    rows = [r + [""] * (width - len(r)) for r in rows]

    def esc(c):
        return c.replace("|", "\\|")

    out.append("")
    if d["arg"]:
        out += [f"*{d['arg']}*", ""]
    if header_rows >= 1:
        head, body = rows[0], rows[1:]
    else:
        head, body = [""] * width, rows
    out.append("| " + " | ".join(esc(c) for c in head) + " |")
    out.append("|" + "---|" * width)
    for r in body:
        out.append("| " + " | ".join(esc(c) for c in r) + " |")
    out.append("")


def convert_file(path, topic):
    """读一个 MyST 文件，返回 (标题, 站内 Markdown)。标题取自 frontmatter。"""
    text = open(path, encoding="utf8").read()
    title = ""
    m = re.match(r"^---\n(.*?)\n---\n", text, re.S)
    if m:
        mt = re.search(r'^title:\s*"?(.*?)"?\s*$', m.group(1), re.M)
        if mt:
            title = mt.group(1)
        text = text[m.end():]
    return title, convert(text, topic)


def demote_headings(body):
    """小节标题降一级：## → ###（因为拼接后每个子页前面会加 `## 标题`）。"""
    out, fence = [], None
    for line in body.split("\n"):
        m = FENCE_RE.match(line)
        if fence is None and m:
            fence = m.group(1)[:3]
            out.append(line)
            continue
        if fence is not None:
            out.append(line)
            if line.strip().startswith(fence) and set(line.strip()) <= {"`", "~"}:
                fence = None
            continue
        out.append("#" + line if re.match(r"^#{1,5}\s", line) else line)
    return "\n".join(out)


def chapter(files, cache_dir):
    """把一个主题的多个 MyST 文件按官方 toc 顺序拼成一页站内讲义。

    files：仓库里 content/ 开头的路径（官方 toc 顺序）；每个文件前加 `## 标题`。
    缓存里没有 content/ 这一层。
    """
    parts = []
    for rel in files:
        path = os.path.join(cache_dir, rel.removeprefix("content/"))
        if not os.path.exists(path):
            continue
        topic = rel.removeprefix("content/").split("/")[0]
        title, body = convert_file(path, topic)
        body = demote_headings(body)
        parts.append((f"## {title}" if title else "") + ("\n\n" + body if body else ""))
    return "\n\n".join(p for p in parts if p.strip()).strip("\n")
