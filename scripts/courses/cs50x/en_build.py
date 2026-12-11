#!/usr/bin/env python3
"""CS50x 讲义英文原文构建。

数据流：
  .staging/cs50x-en/raw2026/<pageId>.html   哈佛 CS50x 2026 官方页面（cs50.harvard.edu/x/...，手动 curl 抓取）
  content/courses/cs50x/<pageId>.md         已有中文讲义（结构与官方页面一一对应，是页面结构的基准）
  → content/courses/cs50x/<pageId>.en.md     英文原文，标题层级、代码块、段落与中文 1:1 对齐

做法：官方 HTML 转成 markdown，再与中文 .md 各自拆块（splitMdBlocks 的 Python 移植），
以标题为锚、代码块为次级锚逐段配对；英文块按中文块的顺序输出，块数与中文完全一致。
页面差异（官方 11 月后新增段落、中文特有的说明）在 report 里逐页列出，由人工核对。

版权：讲义 © Harvard CS50，CC BY-NC-SA 4.0；本脚本只做结构转换和搬运，不改动原文文字。
"""
import os
import re
import sys
import html as H
from html.parser import HTMLParser
from urllib.parse import urljoin

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
RAW = os.path.join(ROOT, ".staging/cs50x-en/raw2026")
ZH_DIR = os.path.join(ROOT, "content/courses/cs50x")
REPORT = os.path.join(ROOT, ".staging/cs50x-en/report.txt")

BASE = "https://cs50.harvard.edu/x/"

# pageId → 官方路径（用于链接重写和相对地址补全）
PAGES = {}
for i in list(range(11)) + ["ai"]:
    PAGES[f"notes-{i}"] = f"/notes/{i}/"
PAGES["project"] = "/project/"
PAGES.update({
    "pset-0": "/psets/0/", "pset-0-scratch": "/psets/0/scratch/",
    "pset-1": "/psets/1/", "pset-1-world": "/psets/1/world/", "pset-1-me": "/psets/1/me/",
    "pset-1-mario-less": "/psets/1/mario/less/", "pset-1-mario-more": "/psets/1/mario/more/",
    "pset-1-cash": "/psets/1/cash/", "pset-1-credit": "/psets/1/credit/",
    "pset-2": "/psets/2/", "pset-2-scrabble": "/psets/2/scrabble/", "pset-2-readability": "/psets/2/readability/",
    "pset-2-caesar": "/psets/2/caesar/", "pset-2-substitution": "/psets/2/substitution/",
    "pset-3": "/psets/3/", "pset-3-sort": "/psets/3/sort/", "pset-3-plurality": "/psets/3/plurality/",
    "pset-3-runoff": "/psets/3/runoff/", "pset-3-tideman": "/psets/3/tideman/",
    "pset-4": "/psets/4/", "pset-4-volume": "/psets/4/volume/", "pset-4-filter-less": "/psets/4/filter/less/",
    "pset-4-filter-more": "/psets/4/filter/more/", "pset-4-recover": "/psets/4/recover/",
    "pset-5": "/psets/5/", "pset-5-inheritance": "/psets/5/inheritance/", "pset-5-speller": "/psets/5/speller/",
    "pset-6": "/psets/6/", "pset-6-hello": "/psets/6/hello/", "pset-6-mario-less": "/psets/6/mario/less/",
    "pset-6-mario-more": "/psets/6/mario/more/", "pset-6-cash": "/psets/6/cash/", "pset-6-credit": "/psets/6/credit/",
    "pset-6-readability": "/psets/6/readability/", "pset-6-dna": "/psets/6/dna/",
    "pset-7": "/psets/7/", "pset-7-songs": "/psets/7/songs/", "pset-7-movies": "/psets/7/movies/",
    "pset-7-fiftyville": "/psets/7/fiftyville/",
    "pset-8": "/psets/8/", "pset-8-trivia": "/psets/8/trivia/", "pset-8-homepage": "/psets/8/homepage/",
    "pset-9": "/psets/9/", "pset-9-birthdays": "/psets/9/birthdays/", "pset-9-finance": "/psets/9/finance/",
})
PATH_TO_PAGE = {v: k for k, v in PAGES.items()}
# notes 页的 pset 链接基准不同（/x/notes/N/ 下没有相对 pset 链接，但保险起见统一处理）

VOID = {"img", "br", "hr", "input", "meta", "link", "source", "wbr"}
SKIP_SUBTREE = {"script", "style", "nav", "aside", "header", "footer"}


class Node:
    __slots__ = ("tag", "attrs", "kids", "text")

    def __init__(self, tag, attrs=None):
        self.tag = tag
        self.attrs = attrs or {}
        self.kids = []
        self.text = ""


class Tree(HTMLParser):
    """把 main 内容解析成小 DOM。svg 先替换成占位文本，这里只处理常规标签。"""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.root = Node("root")
        self.stack = [self.root]
        self.skip_depth = 0

    def handle_starttag(self, tag, attrs):
        if self.skip_depth:
            if tag not in VOID:
                self.skip_depth += 1
            return
        if tag in SKIP_SUBTREE:
            self.skip_depth = 1
            return
        node = Node(tag, {k: v for k, v in attrs if v is not None})
        self.stack[-1].kids.append(node)
        if tag not in VOID:
            self.stack.append(node)

    def handle_startendtag(self, tag, attrs):
        if self.skip_depth or tag in SKIP_SUBTREE:
            return
        self.stack[-1].kids.append(Node(tag, {k: v for k, v in attrs if v is not None}))

    def handle_endtag(self, tag):
        if self.skip_depth:
            if tag in SKIP_SUBTREE:
                self.skip_depth -= 1
            elif tag not in VOID:
                pass
            return
        for i in range(len(self.stack) - 1, 0, -1):
            if self.stack[i].tag == tag:
                del self.stack[i:]
                return

    def handle_data(self, data):
        if self.skip_depth:
            return
        self.stack[-1].kids.append(Node(None, {"text": data}))

    def handle_comment(self, data):
        if self.skip_depth:
            return
        # 官方页面的图片题注以 HTML 注释存在（<!-- Big O Notation Chart -->），中文版把它们翻成了可见文字行
        self.stack[-1].kids.append(Node(None, {"text": data.strip()}))


def parse_main(page_html):
    m = re.search(r"<main\b[^>]*>(.*?)</main>", page_html, re.S)
    body = m.group(1) if m else page_html
    # svg 整段抽出来占位，保持原文（内部的注释一并带走）
    svgs = []

    def grab(mm):
        svgs.append(mm.group(0))
        return f"\n@@SVG{len(svgs) - 1}@@\n"

    body = re.sub(r"<svg\b.*?</svg>", grab, body, flags=re.S)
    tree = Tree()
    tree.feed(body)
    tree.close()
    return tree.root, svgs


# ---------------- inline 转换 ----------------

def unescape(s):
    return H.unescape(s)


def rewrite_link(page_url, href):
    absu = urljoin(page_url, href)
    path = absu.split("#")[0]
    if absu.startswith("https://cs50.harvard.edu/"):
        # 站内链接：/x/… 与 /x/2026/… 都归一到 /x/… 再查本站页面表
        m = re.match(r"https://cs50\.harvard\.edu(?:/x(?:/\d{4})?)?(/.*)", path)
        if m and m.group(1) in PATH_TO_PAGE:
            return "/courses/cs50x/learn/" + PATH_TO_PAGE[m.group(1)]
    return absu


def inline(nodes, page_url, out):
    """节点列表 → 行内 markdown 文本。"""
    parts = []
    for n in nodes:
        if n.tag is None:
            parts.append(n.attrs["text"])
            continue
        t = n.tag
        if t == "em":
            parts.append(f"<em>{inline(n.kids, page_url, out)}</em>")
        elif t == "i":
            inner = inline(n.kids, page_url, out)
            if inner.strip():
                parts.append(f"<em>{inner}</em>")
        elif t == "strong":
            parts.append(f"<strong>{inline(n.kids, page_url, out)}</strong>")
        elif t == "b":
            parts.append(f"<strong>{inline(n.kids, page_url, out)}</strong>")
        elif t in ("sub", "sup"):
            parts.append(f"<{t}>{inline(n.kids, page_url, out)}</{t}>")
        elif t == "code":
            parts.append("`" + inline(n.kids, page_url, out) + "`")
        elif t == "span" and n.attrs.get("style"):
            continue  # 带样式的 span 是装饰（彩色数字块等），不进正文
        elif t == "a":
            href = n.attrs.get("href", "")
            label = inline(n.kids, page_url, out)
            if "img" in "".join(k.tag or "" for k in n.kids):
                parts.append(inline(n.kids, page_url, out))
            elif href.startswith("#") or not href:
                parts.append(label)
            else:
                parts.append(f"[{label}]({rewrite_link(page_url, href)})")
        elif t == "img":
            src = urljoin(page_url, n.attrs.get("src", ""))
            alt = n.attrs.get("alt", "")
            parts.append(f"![{alt}]({src})")
        elif t == "br":
            parts.append("\n")
        elif t in ("span", "small", "div", "p", "td", "th", "li", "ul", "summary", "mark", "u", "s"):
            parts.append(inline(n.kids, page_url, out))
        elif t == "svg-placeholder":
            parts.append(n.attrs["text"])
        else:
            parts.append(inline(n.kids, page_url, out))
    return "".join(parts).replace("\u00a0", " ")


def cell_text(n, page_url):
    return inline([n], page_url, None).strip().replace("|", "\\|")


def convert_table(node, page_url, indent=""):
    rows = []
    head = None
    for kid in node.kids:
        if kid.tag in ("thead", "tbody", "tfoot"):
            for tr in kid.kids:
                if tr.tag != "tr":
                    continue
                cells = [cell_text(c, page_url) for c in tr.kids if c.tag in ("td", "th")]
                if kid.tag == "thead" and head is None:
                    head = cells
                else:
                    rows.append(cells)
        elif kid.tag == "tr":
            cells = [cell_text(c, page_url) for c in kid.kids if c.tag in ("td", "th")]
            if head is None:
                head = cells
            else:
                rows.append(cells)
    if not head:
        return ""
    width = max([len(head)] + [len(r) for r in rows])
    head = head + [""] * (width - len(head))
    lines = ["| " + " | ".join(head) + " |", "|" + "---|" * width]
    for r in rows:
        r = r + [""] * (width - len(r))
        lines.append("| " + " | ".join(r) + " |")
    pad = indent
    return "\n".join(pad + ln if ln else ln for ln in lines)


def code_text(node):
    """pre/code 子树 → 纯文本代码（从最深的 pre/code 节点收集，避免包装 div 的标签间空白混进来）。"""
    inner = node
    while inner.tag in ("div", "pre"):
        nxt = next((k for k in inner.kids if k.tag in ("div", "pre", "code")), None)
        if nxt is None:
            break
        inner = nxt
    parts = []

    def walk(n):
        if n.tag is None:
            parts.append(n.attrs["text"])
            return
        for k in n.kids:
            walk(k)

    walk(inner)
    return "".join(parts)


FENCE_LANG_KEEP = {"mermaid", "scratch"}


def convert_code_div(node, page_url):
    """代码块：div.language-X…（高亮形态）或裸 pre>code.language-X（scratch 用这种）。"""
    lang = ""
    cls = node.attrs.get("class", "")
    m = re.search(r"language-([\w-]+)", cls)
    if m:
        lang = m.group(1)
    if node.tag == "pre":
        for kid in node.kids:
            if kid.tag == "code":
                m2 = re.search(r"language-([\w-]+)", kid.attrs.get("class", ""))
                if m2:
                    lang = m2.group(1)
    text = code_text(node)
    text = text.rstrip("\n")
    fence_lang = lang if lang in FENCE_LANG_KEEP else ""
    return f"```{fence_lang}\n{text}\n```"


def inline_run(nodes, page_url):
    """节点列表里连续的行内内容 → 文本（遇到块级标签就停）。"""
    parts = []
    for n in nodes:
        if n.tag is None:
            parts.append(n.attrs["text"])
            continue
        if n.tag in ("p", "div", "table", "ul", "ol", "details", "figure", "svg"):
            break
        parts.append(inline([n], page_url, None))
    return "".join(parts).strip()


INLINE_ONLY = {"em", "i", "strong", "b", "sub", "sup", "code", "a", "img", "span", "small", "mark", "u", "s", "br"}


def li_first_line(li, page_url):
    """li 的条目行：跳过开头空白，取第一个行内段（p 包着或裸行内），遇到块级孩子就停。"""
    kids = [k for k in li.kids if not (k.tag is None and not k.attrs.get("text", "").strip())]
    if kids and kids[0].tag == "p" and all(
        k.tag is None or k.tag in INLINE_ONLY for k in kids[0].kids
    ):
        return inline(kids[0].kids, page_url, None).strip()
    return inline_run(kids, page_url)


def convert_list(node, page_url, indent=""):
    ordered = node.tag == "ol"
    out = []
    num = 0
    for li in node.kids:
        if li.tag == "li":
            num += 1
            marker = f"{num}. " if ordered else "- "
            pad = indent + " " * len(marker)
            rest = []
            seen_block = False
            for kid in li.kids:
                if kid.tag is None:
                    if re.search(r"@@SVG\d+@@", kid.attrs.get("text", "")):
                        seen_block = True
                        rest.append(pad + kid.attrs["text"].strip())
                    continue
                if kid.tag == "p":
                    if not seen_block:
                        seen_block = True
                        continue  # 第一个 p 已并入条目行
                    rest.append("\n".join(wrap_indent(inline(kid.kids, page_url, None).strip(), pad)))
                elif kid.tag == "ul" or kid.tag == "ol":
                    seen_block = True
                    rest.append(convert_list(kid, page_url, pad))
                elif kid.tag == "div" and "highlighter-rouge" in kid.attrs.get("class", ""):
                    seen_block = True
                    code = convert_code_div(kid, page_url)
                    rest.append("\n".join(pad + ln if ln.strip() else "" for ln in code.split("\n")))
                elif kid.tag == "pre":
                    seen_block = True
                    code = convert_code_div(kid, page_url)
                    rest.append("\n".join(pad + ln if ln.strip() else "" for ln in code.split("\n")))
                elif kid.tag == "table":
                    seen_block = True
                    rest.append(convert_table(kid, page_url, pad))
                elif kid.tag in INLINE_ONLY:
                    if seen_block:
                        rest.append(pad + inline([kid], page_url, None).strip())
                    continue
                else:
                    seen_block = True
                    txt = inline([kid], page_url, None).strip()
                    if txt:
                        rest.append("\n".join(pad + ln if ln.strip() else "" for ln in txt.split("\n")))
            line = indent + marker + (li_first_line(li, page_url) or "")
            if rest and out:
                out.append("")
            out.append(line)
            for r in rest:
                out.append("")
                out.append(r)
        elif li.tag in ("ul", "ol"):
            out.append(convert_list(li, page_url, indent + "  "))
    return "\n".join(out).rstrip()


def wrap_indent(text, pad):
    return [pad + ln if ln.strip() else "" for ln in text.split("\n")]


def convert_details(node, page_url):
    summary = ""
    body_nodes = []
    for kid in node.kids:
        if kid.tag == "summary":
            summary = inline(kid.kids, page_url, None).strip()
        elif kid.tag is not None or (kid.attrs.get("text", "").strip()):
            body_nodes.append(kid)
    inner = convert_blocks(body_nodes, page_url)
    return f'<details markdown="1"><summary>{summary}</summary>\n\n{inner}\n\n</details>'


def convert_blocks(nodes, page_url):
    """顶层节点列表 → markdown 文本（块与块之间空行）。"""
    out = []
    for n in nodes:
        if n.tag is None:
            txt = n.attrs.get("text", "").strip()
            if txt:
                out.append(txt)
            continue
        t = n.tag
        if t in ("h1", "h2", "h3", "h4", "h5", "h6"):
            level = int(t[1])
            out.append("#" * level + " " + inline(n.kids, page_url, None).strip())
        elif t == "p":
            txt = inline(n.kids, page_url, None).strip()
            if txt:
                out.append(txt)
        elif t in ("ul", "ol"):
            if n.attrs.get("id") == "markdown-toc":
                continue
            out.append(convert_list(n, page_url))
        elif t == "div":
            cls = n.attrs.get("class", "")
            if "highlighter-rouge" in cls:
                out.append(convert_code_div(n, page_url))
            elif "alert" in cls:
                # 课程公告 / 诚信提醒：中文版渲染成引用块
                inner = convert_blocks(n.kids, page_url)
                quoted = "\n>\n".join(
                    "\n".join("> " + ln if ln.strip() else ">" for ln in part.split("\n"))
                    for part in inner.split("\n\n")
                    if part.strip()
                )
                out.append(quoted)
            elif "mermaid" in cls:
                out.append(convert_code_div(n, page_url))
            else:
                txt = convert_blocks(n.kids, page_url)
                if txt.strip():
                    out.append(txt)
        elif t == "pre":
            out.append("```\n" + code_text(n).rstrip("\n") + "\n```")
        elif t == "table":
            out.append(convert_table(n, page_url))
        elif t == "details":
            out.append(convert_details(n, page_url))
        elif t == "iframe":
            src = n.attrs.get("src", "")
            if src:
                out.append(f"[{src}]({src})")
        elif t == "hr":
            out.append("---")
        elif t == "figure":
            out.append(convert_blocks(n.kids, page_url))
        elif t == "figcaption":
            txt = inline(n.kids, page_url, None).strip()
            if txt:
                out.append(txt)
        else:
            txt = inline([n], page_url, None).strip()
            if txt:
                out.append(txt)
    return "\n\n".join(out)


SVG_RE = re.compile(r"@@SVG(\d+)@@")


def restore_svg(text, svgs):
    def sub(mm):
        raw = svgs[int(mm.group(1))]
        return f'<div class="figure">{raw}</div>'

    # 占位符独立成块时替换成 div.figure；夹在段落里的直接内联
    return re.sub(r"(?m)^\s*@@SVG(\d+)@@\s*$", lambda m: f'<div class="figure">{svgs[int(m.group(1))]}</div>', text)


def html_to_md(page_id, page_html):
    page_url = BASE + PAGES[page_id].lstrip("/")
    root, svgs = parse_main(page_html)
    # 主内容（跳过 root 下的纯文本节点）
    nodes = [k for k in root.kids]
    text = convert_blocks(nodes, page_url)
    # 占位符还原（包括列表缩进里的）
    def sub(mm):
        return f'<div class="figure">{svgs[int(mm.group(1))]}</div>'

    text = re.sub(r"@@SVG(\d+)@@", sub, text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip() + "\n"


# ---------------- splitMdBlocks 的 Python 移植（src/client/bilingual.ts） ----------------

FENCE_RE = re.compile(r"^ {0,3}(`{3,}|~{3,})")
HEADING_RE = re.compile(r"^ {0,3}(#{1,6})\s+")
HR_RE = re.compile(r"^ {0,3}(?:[-*_]\s*){3,}$")
LIST_RE = re.compile(r"^ {0,3}(?:[-*+]|\d+[.)])\s+")
TABLE_RE = re.compile(r"^ {0,3}\|.*\|")


class Block:
    def __init__(self, kind, text, depth=None):
        self.kind = kind
        self.text = text
        self.depth = depth

    def __repr__(self):
        return f"<{self.kind} {self.text[:40]!r}>"


def split_md_blocks(md):
    lines = md.replace("\r\n", "\n").replace("\r", "\n").split("\n")
    blocks = []
    i = 0
    n = len(lines)

    def blank(x):
        return not x.strip()

    while i < n:
        line = lines[i]
        if blank(line):
            i += 1
            continue
        fence = FENCE_RE.match(line)
        if fence:
            ch = fence.group(1)[0]
            ln = len(fence.group(1))
            close = re.compile(r"^ {0,3}" + ch + "{" + str(ln) + ",}[ \t]*$")
            buf = [line]
            i += 1
            while i < n:
                buf.append(lines[i])
                if close.match(lines[i]):
                    i += 1
                    break
                i += 1
            blocks.append(Block("code", "\n".join(buf)))
            continue
        if re.match(r"^ {0,3}\$\$", line):
            buf = [line]
            single = re.match(r"^ {0,3}\$\$.+\$\$[ \t]*$", line) and len(line.strip()) > 2
            i += 1
            if not single:
                while i < n:
                    buf.append(lines[i])
                    if re.search(r"\$\$[ \t]*$", lines[i]):
                        i += 1
                        break
                    i += 1
            blocks.append(Block("math", "\n".join(buf)))
            continue
        if re.match(r"^ {0,3}\\\[\s*$", line):
            buf = [line]
            i += 1
            while i < n:
                buf.append(lines[i])
                if re.search(r"\\\][ \t]*$", lines[i]):
                    i += 1
                    break
                i += 1
            blocks.append(Block("math", "\n".join(buf)))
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
            blocks.append(Block("details", "\n".join(buf)))
            continue
        h = HEADING_RE.match(line)
        if h:
            blocks.append(Block("heading", line, len(h.group(1))))
            i += 1
            continue
        if HR_RE.match(line):
            blocks.append(Block("hr", line))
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
            blocks.append(Block("quote", "\n".join(buf)))
            continue
        if TABLE_RE.match(line) and i + 1 < n and re.match(r"^ {0,3}\|?[\s:-]+\|", lines[i + 1]):
            buf = [line]
            i += 1
            while i < n and lines[i].strip() and "|" in lines[i]:
                buf.append(lines[i])
                i += 1
            blocks.append(Block("table", "\n".join(buf)))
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
            blocks.append(Block("list", "\n".join(buf)))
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
                or re.match(r"^ {0,3}\\\[\s*$", cur)
                or re.match(r"^ {0,3}<details\b", cur, re.I)
                or LIST_RE.match(cur)
                or (TABLE_RE.match(cur) and i + 1 < n and re.match(r"^ {0,3}\|?[\s:-]+\|", lines[i + 1]))
            ):
                break
            buf.append(cur)
            i += 1
        blocks.append(Block("paragraph", "\n".join(buf)))
    return blocks


# ---------------- 对齐 ----------------

def norm_code(s):
    """代码块比对：忽略行尾空白（中文版代码块缩进 2 格，空白行是「  」）和首尾空行。"""
    lines = [ln.rstrip() for ln in s.replace("\r\n", "\n").split("\n")]
    while lines and not lines[0].strip():
        lines.pop(0)
    while lines and not lines[-1].strip():
        lines.pop()
    return "\n".join(lines)


# 中文版比官方原文多出的译者说明段，给它们配上对应的英文（按中文块文字前缀匹配）
ZH_EXTRA_EN = {
    "notes-4": [
        (
            "（`&` 给出存储在内存中的某个东西的地址",
            "(`&` provides the address of something stored in memory; `*` instructs the compiler to go to a location in memory.)",
        ),
    ],
}


def align(zh_blocks, en_blocks, page_id, report):
    """按标题 LCS 配对段落，输出与 zh_blocks 等长的英文块列表。"""
    zh_heads = [(i, b.depth) for i, b in enumerate(zh_blocks) if b.kind == "heading"]
    en_heads = [(i, b.depth) for i, b in enumerate(en_blocks) if b.kind == "heading"]
    m, k = len(zh_heads), len(en_heads)
    dp = [[0] * (k + 1) for _ in range(m + 1)]
    for i in range(m - 1, -1, -1):
        for j in range(k - 1, -1, -1):
            if zh_heads[i][1] == en_heads[j][1]:
                dp[i][j] = dp[i + 1][j + 1] + 1
            else:
                dp[i][j] = max(dp[i + 1][j], dp[i][j + 1])
    matched = []
    i = j = 0
    while i < m and j < k:
        if zh_heads[i][1] == en_heads[j][1] and dp[i][j] == dp[i + 1][j + 1] + 1:
            matched.append((zh_heads[i][0], en_heads[j][0]))
            i += 1
            j += 1
        elif dp[i + 1][j] >= dp[i][j + 1]:
            i += 1
        else:
            j += 1
    if m != k or len(matched) != m:
        report.append(f"  [warn] 标题数不一致：中文 {m} 个 / 英文 {k} 个（按 LCS 配对 {len(matched)} 个）")

    out: list[str] = [""] * len(zh_blocks)
    filled = [False] * len(zh_blocks)

    def set_out(idx, text):
        out[idx] = text
        filled[idx] = True

    prev_z = 0
    prev_e = 0
    for zi, ei in matched:
        pair_span(zh_blocks[prev_z:zi], en_blocks[prev_e:ei], out, filled, prev_z, report)
        set_out(zi, en_blocks[ei].text)
        prev_z = zi + 1
        prev_e = ei + 1
    pair_span(zh_blocks[prev_z:], en_blocks[prev_e:], out, filled, prev_z, report)
    for prefix, en_text in ZH_EXTRA_EN.get(page_id, []):
        for idx in range(len(out)):
            if not filled[idx] and zh_blocks[idx].text.strip().startswith(prefix):
                out[idx] = en_text
                filled[idx] = True
    for idx in range(len(out)):
        if not filled[idx]:
            report.append(f"  [miss] 块 {idx}（{zh_blocks[idx].kind}）没有英文对应：{zh_blocks[idx].text[:60]!r}")
    return out


def pair_span(zhs, ens, out, filled, base, report):
    if not zhs and not ens:
        return
    if not ens:
        return  # 全部在 miss 里报告
    if not zhs:
        report.append(f"  [extra] 英文多出 {len(ens)} 块（并入相邻段）")
        extra = "\n\n".join(b.text for b in ens)
        for pos in range(base - 1, -1, -1):
            if filled[pos]:
                out[pos] = out[pos] + "\n\n" + extra
                return
        for pos in range(base, len(out)):
            if not filled[pos]:
                filled[pos] = True
                out[pos] = extra
                return
        return
    # 代码块做锚
    anchors = []
    ej = 0
    for ei in range(len(ens)):
        eb = ens[ei]
        if eb.kind in ("code", "math"):
            for jj in range(ej, len(zhs)):
                if zhs[jj].kind == eb.kind and norm_code(zhs[jj].text) == norm_code(eb.text):
                    anchors.append((ei, jj))
                    ej = jj + 1
                    break
    pz = pe = 0
    for ae, az in anchors:
        pair_run(zhs[pz:az], ens[pe:ae], out, filled, base + pz, report)
        out[base + az] = ens[ae].text
        filled[base + az] = True
        pz, pe = az + 1, ae + 1
    pair_run(zhs[pz:], ens[pe:], out, filled, base + pz, report)


def pair_run(zhs, ens, out, filled, base, report):
    """锚点之间的普通块：按块类型（list/paragraph/table/quote/…）各自按顺序配对——
    中文比英文多出的块留空（miss 报告，多为译者补充段），英文多出的块用单个换行
    并进前一个同类型块，保证重新拆块时块数、类型都与中文一致。"""
    if not zhs:
        if ens:
            report.append(f"  [extra] 英文多出 {len(ens)} 块：{' / '.join(b.kind for b in ens)}")
            extra = "\n".join(" ".join(b.text.split()) for b in ens)
            for pos in range(base - 1, -1, -1):
                if filled[pos]:
                    out[pos] = out[pos] + "\n" + extra
                    return
        return
    if not ens:
        return
    kinds_zh = [b.kind for b in zhs]
    kinds_en = [b.kind for b in ens]
    nzh, nen = len(zhs), len(ens)
    if nen == nzh and kinds_zh == kinds_en:
        for g in range(nzh):
            out[base + g] = ens[g].text
            filled[base + g] = True
        return
    # 类型感知配对
    matched_en = set()
    for kind in ["paragraph", "list", "table", "quote", "details", "hr", "heading"]:
        zi = [i for i in range(nzh) if zhs[i].kind == kind]
        ei = [i for i in range(nen) if ens[i].kind == kind]
        for a, b in zip(zi, ei):
            out[base + a] = ens[b].text
            filled[base + a] = True
            matched_en.add(b)
    leftovers = [b for i, b in enumerate(ens) if i not in matched_en]
    if len(ens) > len(zhs):
        report.append(f"  [merge] 英文 {nen} 块并成 {nzh} 块（kinds en={kinds_en} zh={kinds_zh}）")
    else:
        report.append(f"  [merge] 中文 {nzh} 块、英文只有 {nen} 块（kinds zh={kinds_zh} en={kinds_en}）")
    # 英文多出来的块并进它前面最近的已配对块（只在 span 内向后找；找不到就在全页里找）
    for block in leftovers:
        idx = next((i for i, b in enumerate(ens) if b is block), 0)
        placed = False
        for pos in range(base + idx - 1, base - 1, -1):
            slot = pos - base
            if 0 <= slot < nzh and filled[slot]:
                out[slot] = out[slot] + "\n" + " ".join(block.text.split())
                placed = True
                break
        if not placed:
            for pos in range(base - 1, -1, -1):
                if filled[pos]:
                    out[pos] = out[pos] + "\n" + " ".join(block.text.split())
                    placed = True
                    break
        if not placed:
            report.append(f"  [extra-unplaced] 英文块没找到归宿：{block.kind} {block.text[:50]!r}")


def main():
    only = sys.argv[1:] if len(sys.argv) > 1 else sorted(PAGES)
    rep = []
    total = 0
    for page_id in only:
        zh_path = os.path.join(ZH_DIR, page_id + ".md")
        html_path = os.path.join(RAW, page_id + ".html")
        if not os.path.exists(zh_path):
            rep.append(f"{page_id}: 没有中文 .md，跳过")
            continue
        if not os.path.exists(html_path):
            rep.append(f"{page_id}: 没有官方 HTML，跳过")
            continue
        zh_md = open(zh_path, encoding="utf-8").read()
        page_html = open(html_path, encoding="utf-8").read()
        en_md = html_to_md(page_id, page_html)
        zh_blocks = split_md_blocks(zh_md)
        en_blocks = split_md_blocks(en_md)
        page_rep = []
        out = align(zh_blocks, en_blocks, page_id, page_rep)
        result = "\n\n".join(out)
        result = re.sub(r"\n{3,}", "\n\n", result).strip() + "\n"
        out_path = os.path.join(ZH_DIR, page_id + ".en.md")
        with open(out_path, "w", encoding="utf-8") as f:
            f.write(result)
        total += 1
        if page_rep:
            rep.append(f"== {page_id}（zh {len(zh_blocks)} 块 / en {len(en_blocks)} 块）")
            rep.extend(page_rep)
        # 自检：en.md 重新拆块，块数必须与中文一致
        check = split_md_blocks(result)
        if len(check) != len(zh_blocks):
            rep.append(f"  [FAIL] {page_id}: 输出块数 {len(check)} != 中文 {len(zh_blocks)}")
        else:
            for a, b in zip(zh_blocks, check):
                if a.kind != b.kind:
                    rep.append(f"  [kind] {page_id}: 块类型不一致 zh={a.kind} en={b.kind}: {a.text[:50]!r}")
                    break
    with open(REPORT, "w", encoding="utf-8") as f:
        f.write("\n".join(rep) + "\n")
    print(f"生成 {total} 个 .en.md；报告 {REPORT}")
    print("\n".join(rep[:60]))


if __name__ == "__main__":
    main()
