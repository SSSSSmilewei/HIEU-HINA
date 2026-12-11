"""生成 content/courses/cs61a/（课程包 + 讲义页：中文 <页 id>.md、英文对照 <页 id>.en.md）。

用法（在仓库根目录）：python3 scripts/courses/cs61a/build.py

数据来源（下载后缓存在 .staging/course-cache/cs61a/，不进仓库）：
- 课表：CS61A 2026 春季课程网站的存档镜像 github.com/lr2933/cs61a-spring-2026（index.html）。
- 讲义（中文）：教材 Composing Programs（John DeNero，CC BY-NC-SA）的中文翻译
  github.com/csfive/composing-programs-zh，固定在下面的提交 ZH_SHA。
- 讲义（英文）：www.composingprograms.com 官方页面（HTML 转成 Markdown）。英文页的代码块
  按中文译文同样的划分合并，让两种正文逐段对齐——前端「中英对照」按标题和相同代码块做锚点，
  把英文原文和中文译文按「上一段英文、下一段落中文」渲染。
- 自编讲义：本目录 notes/lecNN.md（中文）与 notes/lecNN.en.md（英文），教材没有对应小节的几讲。
- 题目说明：本目录 assignments/<条目 id>.md 与 <条目 id>.en.md（实验 / 作业 / 讨论课 / 项目的
  站内说明页；没有对应文件的条目用 overview() 模板生成）。
- 练手题：本目录 practice/。

课程包的基本信息、中文介绍沿用 content/courses/cs61a/course.json 里已有的内容。
"""
import json, os, re, sys, urllib.parse, urllib.request
from html.parser import HTMLParser

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "../../.."))
OUT = os.path.join(ROOT, "content/courses/cs61a")
CACHE = os.path.join(ROOT, ".staging/course-cache/cs61a")
sys.path.insert(0, HERE)

MIRROR = "lr2933/cs61a-spring-2026"
SITE = "https://lr2933.github.io/cs61a-spring-2026/"
ZH_REPO = "csfive/composing-programs-zh"
ZH_SHA = "8943e57c5e890da12f373d109d40fd9beea14271"
BILI = "BV1sy411z7nA"  # 【CS61A 精翻双语】2024，与 2026 春季是同一套 John DeNero 录制的视频
EN_SITE = "https://www.composingprograms.com/"

DISCLAIMER_ZH = "本站译文为非官方翻译，仅限本校非商业学习交流使用，版权归原作者所有。"
DISCLAIMER_EN = ("The Chinese translation shown alongside is unofficial and used for non-commercial "
                 "study within our school only; all rights belong to the original author.")


def fetch(url, name):
    os.makedirs(CACHE, exist_ok=True)
    path = os.path.join(CACHE, name)
    if not os.path.exists(path):
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=60) as r:
            data = r.read()
        with open(path, "wb") as f:
            f.write(data)
    return open(path, encoding="utf8", errors="ignore").read()


def raw(path, name):
    return fetch(f"https://raw.githubusercontent.com/{MIRROR}/HEAD/{path}", name)


def L(kind, label, url):
    return {"kind": kind, "label": label[:80], "url": url}


# ---------------------------------------------------------------- 教材翻译

def zh_section(chap, sec):
    return fetch(f"https://raw.githubusercontent.com/{ZH_REPO}/{ZH_SHA}/sicp/{chap}/{sec}.md", f"zh-{chap}-{sec}.md")


def tutor_block(m):
    src = m.group(1)
    code = urllib.parse.unquote(re.search(r"#code=([^&]*)", src).group(1))
    enc = urllib.parse.quote(code, safe="")
    link = f"https://pythontutor.com/visualize.html#code={enc}&cumulative=true&curInstr=0&mode=display&origin=opt-frontend.js&py=3&rawInputLstJSON=%5B%5D"
    return f"```py\n{code.rstrip()}\n```\n\n[在 Python Tutor 中逐步运行这段代码，查看环境图]({link})"


def tutor_link_en(code):
    enc = urllib.parse.quote(code, safe="")
    link = f"https://pythontutor.com/visualize.html#code={enc}&cumulative=true&curInstr=0&mode=display&origin=opt-frontend.js&py=3&rawInputLstJSON=%5B%5D"
    return f"[Step through this code in Python Tutor to see the environment diagram]({link})"


def clean(md):
    md = re.sub(r"::: details INFO\s*\n.*?\n:::\s*\n", "", md, flags=re.S)
    md = re.sub(r"<iframe[^>]*?src=\"([^\"]+)\"[^>]*>\s*</iframe>", tutor_block, md)
    md = re.sub(r"\]\(/sicp/([^)]+)\)", lambda m: f"](https://cdn.jsdelivr.net/gh/{ZH_REPO}@{ZH_SHA}/sicp/public/sicp/{m.group(1)})", md)
    return md.strip() + "\n"


# ---------------------------------------------------------------- 教材英文原文（composingprograms.com → Markdown）

EN_PAGE = {
    (1, 1): "11-getting-started", (1, 2): "12-elements-of-programming", (1, 3): "13-defining-new-functions", (1, 4): "14-designing-functions",
    (1, 5): "15-control", (1, 6): "16-higher-order-functions", (1, 7): "17-recursive-functions", (2, 1): "21-introduction",
    (2, 2): "22-data-abstraction", (2, 3): "23-sequences", (2, 4): "24-mutable-data", (2, 5): "25-object-oriented-programming",
    (2, 6): "26-implementing-classes-and-objects", (2, 7): "27-object-abstraction", (2, 8): "28-efficiency", (2, 9): "29-recursive-objects",
    (3, 1): "31-introduction", (3, 2): "32-functional-programming", (3, 3): "33-exceptions", (3, 4): "34-interpreters-for-languages-with-combination",
    (3, 5): "35-interpreters-for-languages-with-abstraction", (4, 1): "41-introduction", (4, 2): "42-implicit-sequences", (4, 3): "43-declarative-programming",
}


class EnBook(HTMLParser):
    """composingprograms.com 正文区（inner-content）→ Markdown 块序列。

    跳过 <script>（在线演示的轨迹数据）和视频嵌入；<div class="example"> 是官方的
    Python Tutor 在线演示，正文代码原样保留；<pre> 里的不间断空格是 docutils 给
    doctest 续行加的标记，去掉后就是原始代码。
    """

    def __init__(self, base):
        super().__init__(convert_charrefs=True)
        self.base = base
        self.out = []
        self.skip = 0                 # script / style 里
        self.pre = 0                  # <pre> 高亮代码
        self.example = 0             # <div class="example"> 在线演示
        self.buf = []                 # 代码缓冲
        self.para = None              # 段落缓冲
        self.list_stack = []
        self.a = None
        self.b = self.i = 0
        self.table = None
        self.row = None
        self.cell = None

    # ---- 段落文字（行内标记） ----
    def inline_flush(self):
        if self.para is not None:
            self.out.append(("p", self.para.strip()))
            self.para = None

    def code_flush(self, kind):
        code = "".join(self.buf)
        code = code.replace("\xa0", "")
        code = re.sub(r"\n+$", "", code) + "\n"
        self.out.append((kind, code))

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        cls = a.get("class") or ""
        if tag in ("script", "style"):
            self.skip += 1
            return
        if self.skip:
            return
        if tag == "div" and "example" in cls.split():
            self.inline_flush()
            self.example += 1
            self.buf = []
            return
        if tag == "pre":
            self.inline_flush()
            self.pre += 1
            self.buf = []
            return
        if tag in ("h1", "h2", "h3", "h4"):
            self.inline_flush()
            return
        if tag == "p":
            self.inline_flush()
            self.para = ""
            return
        if tag == "blockquote":
            self.inline_flush()
            self.para = "> "
            return
        if tag in ("ul", "ol"):
            self.inline_flush()
            self.list_stack.append([tag, 0])
            self.para = ""
            return
        if tag == "li":
            kind = self.list_stack[-1] if self.list_stack else ["ul", 0]
            kind[1] += 1
            self.para = self.para or ""
            self.para += "\n" + "  " * (len(self.list_stack) - 1) + ("- " if kind[0] == "ul" else f"{kind[1]}. ")
            return
        if tag == "table":
            self.inline_flush()
            self.table = []
            return
        if tag == "tr" and self.table is not None:
            self.row = []
            return
        if tag in ("td", "th") and self.row is not None:
            self.cell = ""
            return
        if tag == "strong" or tag == "b":
            self.b += 1
            self._p("**")
        elif tag == "em" or tag == "i":
            self.i += 1
            self._p("*")
        elif tag in ("code", "tt"):
            self._p("`")
        elif tag == "a":
            href = a.get("href") or ""
            if href and not href.startswith(("http", "#", "mailto")):
                href = urllib.parse.urljoin(self.base, href)
            self.a = [href, ""]
            self._p("[")
        elif tag == "img":
            src = a.get("src") or ""
            if src and not src.startswith("http"):
                src = urllib.parse.urljoin(self.base, src)
            self._p(f"![{a.get('alt') or ''}]({src})")

    def handle_endtag(self, tag):
        if tag in ("script", "style"):
            self.skip -= 1
            return
        if self.skip:
            return
        if tag == "div":
            if self.example:
                self.code_flush("example")
                self.example -= 1
                self.buf = []
            return
        if tag == "pre":
            if self.pre:
                self.code_flush("code")
                self.pre -= 1
                self.buf = []
            return
        if tag == "h1":
            self.para = None  # 章标题丢弃
            return
        if tag == "h2":
            self.out.append(("h2", self._head()))
            return
        if tag == "h3":
            self.out.append(("h3", self._head()))
            return
        if tag == "h4":
            self.out.append(("h4", self._head()))
            return
        if tag in ("p", "blockquote"):
            self.inline_flush()
            return
        if tag in ("ul", "ol"):
            if self.list_stack:
                self.list_stack.pop()
            return
        if tag in ("td", "th") and self.cell is not None:
            self.row.append(self.cell.strip())
            self.cell = None
            return
        if tag == "tr" and self.row is not None:
            self.table.append(self.row)
            self.row = None
            return
        if tag == "table" and self.table is not None:
            rows = self.table
            if rows:
                head = rows[0]
                lines = ["| " + " | ".join(head) + " |", "|" + "|".join("---" for _ in head) + "|"]
                for r in rows[1:]:
                    lines.append("| " + " | ".join(r) + " |")
                self.out.append(("p", "\n".join(lines)))
            self.table = None
            return
        if tag == "strong" or tag == "b":
            self._p("**")
        elif tag == "em" or tag == "i":
            self._p("*")
        elif tag in ("code", "tt"):
            self._p("`")
        elif tag == "a":
            href, text = (self.a or ["", ""])
            self.a = None
            self._p(f"]({href})" if href else "]")

    def handle_data(self, data):
        if self.skip:
            return
        if self.pre or self.example:
            self.buf.append(data)
            return
        self._p(data)

    def _p(self, s):
        if self.cell is not None:
            self.cell += s
            return
        if self.para is None:
            self.para = ""
        self.para += s

    def _head(self):
        # 收集标题文字：段落缓冲里刚积累的就是标题内容
        t = (self.para or "").strip()
        self.para = None
        return t

    def text(self):
        self.inline_flush()
        md = []
        for kind, txt in self.out:
            if kind in ("code", "example"):
                md.append(f"```{_guess_lang(txt)}\n{txt}```\n")
                if kind == "example":
                    md.append(tutor_link_en(txt) + "\n")
                continue
            t = txt.replace("\xa0", " ")
            # 段落里 HTML 的硬换行拼成一行（保留列表、引用的换行）
            lines = t.split("\n")
            joined = [lines[0]]
            for l in lines[1:]:
                joined.append(("\n" + l) if re.match(r"\s*(?:[-*+]\s|\d+\.\s|>|\|)", l) else " " + l)
            t = re.sub(r"[ \t]{2,}", " ", "".join(joined)).strip()
            t = re.sub(r"\n{3,}", "\n\n", t)
            if kind == "h2":
                md.append(f"# {t}\n")
            elif kind == "h3":
                md.append(f"## {t}\n")
            elif kind == "h4":
                md.append(f"### {t}\n")
            elif t:
                md.append(t + "\n")
        s = "\n".join(md)
        return s.strip() + "\n"


def en_html(chap, sec):
    name = EN_PAGE[(chap, sec)]
    h = fetch(f"{EN_SITE}pages/{name}.html", f"en-{chap}-{sec}.html")
    h = re.sub(r'<div[^>]*class="youtube"[^>]*>.*?</div>\s*', "", h, flags=re.S)  # 页内嵌的视频播放器不要
    i = h.find('<div class="inner-content"')
    j = h.rfind('<div class="wrap">')
    p = EnBook(f"{EN_SITE}pages/{name}.html")
    p.feed(h[i:j if j > i else len(h)])
    return p.text()


# ------------------------------------------------- 英文代码块按中文的划分合并

CODE_RE = re.compile(r"```([^\n`]*)\n(.*?)```", re.S)

_STR_RE = re.compile(r"'''[\s\S]*?'''|\"\"\"[\s\S]*?\"\"\"|'[^'\n]*'|\"[^\"\n]*\"")


def _norm(s):
    return re.sub(r"\s+", "", s)


def _skel(s):
    """比较两段代码「骨架」是否相同：去掉空白、字符串内容（译文常把文档字符串翻成中文）和注释。"""
    return _norm(_STR_RE.sub("", re.sub(r"#[^\n]*", "", s)))


def _pieces(md):
    """一小节 Markdown → [("text", meta, content) | ("code", meta, content)]。"""
    out, pos = [], 0
    for m in CODE_RE.finditer(md):
        if m.start() > pos:
            out.append(("text", "", md[pos:m.start()]))
        out.append(("code", m.group(1).strip(), m.group(2)))
        pos = m.end()
    out.append(("text", "", md[pos:]))
    return [p for p in out if p[2].strip() or p[0] == "code"]


def _guess_lang(code):
    if ">>> " in code or code.startswith("def ") or code.startswith("class "):
        return "py"
    if "(define " in code or code.startswith("("):
        return "scheme"
    if re.search(r"\b(SELECT|CREATE TABLE|INSERT|WHERE|ORDER BY)\b", code):
        return "sql"
    return ""


def en_align_sub(en_sub, zh_sub):
    """一小节的英文正文：把连续的英文代码块按中文代码块的划分合并成同样的块数。
    中文的一个代码块 = 英文连续若干个代码块（内容去掉全部空白后相同）时，把这几块
    合成一块，语言标注沿用中文块——这样「中英对照」渲染时两种正文的小节内块数一致、
    逐段一一配对。对不上的块原样保留。"""
    enp = _pieces(en_sub)
    zh_codes = [(m, c) for k, m, c in _pieces(zh_sub) if k == "code"]
    znorm = [_skel(c) for _, c in zh_codes]
    out, ei, zi, zmatched = [], 0, 0, []
    while ei < len(enp):
        kind, meta, content = enp[ei]
        if kind == "text":
            out.append((kind, meta, content))
            ei += 1
            continue
        if zi >= len(znorm):
            # 中文译文没收官方页面里重复嵌入的同一个在线演示（英文页同一段代码按步骤重复出现多遍）：
            # 与刚配上的中文块骨架相同的英文块连同它后面的 Python Tutor 链接一起略去
            if zmatched and zmatched[-1] == _skel(content):
                if ei + 1 < len(enp) and enp[ei + 1][0] == "text" and enp[ei + 1][2].strip() == tutor_link_en(content).strip():
                    ei += 1
                ei += 1
                continue
            out.append((kind, meta, content))
            ei += 1
            continue
        target = znorm[zi]
        if target == _skel(content):
            out.append(("code", zh_codes[zi][0], content))
            zmatched.append(target)
            ei += 1
            zi += 1
            continue
        # 尝试把连续几个英文块拼成中文的这一块（中间只允许空白）
        grp = [content]
        jj = ei + 1
        ok = False
        while jj < len(enp):
            k2, m2, c2 = enp[jj]
            if k2 == "code":
                grp.append(c2)
                if _skel("".join(grp)) == target:
                    ok = True
                    break
                if len(_skel("".join(grp))) > len(target):
                    break
                jj += 1
            elif c2.strip():
                break
            else:
                jj += 1
        if ok:
            merged = "\n".join(g.rstrip("\n") for g in grp) + "\n"
            out.append(("code", zh_codes[zi][0], merged))
            zmatched.append(target)
            ei = jj + 1
            zi += 1
            continue
        # 拼不出来：如果下一个英文块正好是中文这块的开头，说明当前英文块是多出来的
        if ei + 1 < len(enp) and enp[ei + 1][0] == "code" and target == _norm(enp[ei + 1][2]):
            out.append((kind, meta, content))
            ei += 1
            continue
        # 否则放弃中文这块（改过缩进或注释），保留英文块
        out.append((kind, meta, content))
        ei += 1
        zi += 1
    md = ""
    for kind, meta, content in out:
        if kind == "text":
            md += content.strip() + "\n\n"
        else:
            lang = meta or _guess_lang(content)
            md += f"```{lang}\n{content}```\n\n"
    return md.strip() + "\n"


def split_en(md):
    """英文教材页 → (标题行之前的引言, [(小节编号, 小节全文 markdown)])，划分与中文一致。"""
    parts = re.split(r"(?m)^(?=## \d+\.\d+\.\d+ )", md)
    head, subs = parts[0], []
    for p in parts[1:]:
        num = re.match(r"## (\d+\.\d+\.\d+)", p).group(1)
        subs.append((num, p))
    return head, subs


def book_page(chap, sec, subs=None):
    """教材第 chap.sec 节（subs 为空表示整节；否则只取这些小节，引言只在含第一个小节时保留）。
    返回 (页面 id, 页面标题, 中文正文, 英文正文)。"""
    md = clean(zh_section(chap, sec))
    title = re.match(r"# (.+)", md).group(1).strip()
    head, parts = split_sections(md)
    head = re.sub(r"^# .+\n", "", head).strip()
    name = re.sub(r"^\d+\.\d+\s*", "", title)
    en_md = en_html(chap, sec)
    en_title = re.match(r"# (.+)", en_md).group(1).strip()
    en_name = re.sub(r"^\d+\.\d+\s*", "", en_title)
    en_head, en_parts = split_en(re.sub(r"^# .+\n", "", en_md).strip())
    if subs:
        nums = [f"{chap}.{sec}.{n}" for n in subs]
        chosen = [p for n, p in parts if n in nums]
        assert len(chosen) == len(nums), (chap, sec, subs)
        body = ((head + "\n\n") if subs[0] == 1 else "") + "\n".join(chosen)
        en_chosen = dict(en_parts)
        en_body = "\n".join(en_align_sub(en_chosen[n], p) for n, p in zip(nums, chosen) if n in en_chosen)
        if subs[0] == 1 and en_head.strip():
            en_body = en_head.strip() + "\n\n" + en_body
        rng = f"{nums[0]}" if len(nums) == 1 else f"{nums[0]}–{nums[-1]}"
        page_title, pid = f"{rng} {name}", f"cp-{chap}-{sec}-{subs[0]}"
        h1 = f"# {rng} {name}"
        en_h1 = f"# {rng} {en_name}"
    else:
        body = head + "\n\n" + "\n".join(p for _, p in parts)
        en_body = "\n".join(en_align_sub(p, q) for (_, p), (_, q) in zip(en_parts, parts))
        if en_head.strip():
            en_body = en_head.strip() + "\n\n" + en_body
        page_title, pid, h1 = title, f"cp-{chap}-{sec}", f"# {title}"
        en_h1 = f"# {en_title}"
    en_url = f"{EN_SITE}pages/{EN_PAGE[(chap, sec)]}.html"
    zh_url = f"https://composingprograms.netlify.app/{chap}/{sec}"
    note = (f"> 本页是 CS61A 教材 Composing Programs 第 {chap}.{sec} 节的中文翻译。"
            f"原文：[{EN_PAGE[(chap, sec)]}]({en_url})（John DeNero，CC BY-NC-SA 许可）；"
            f"译文来源：[csfive/composing-programs-zh]({zh_url})。{DISCLAIMER_ZH}\n")
    note_en = (f"> This page is the original text of section {chap}.{sec} of the CS61A textbook "
               f"*Composing Programs*: [{EN_PAGE[(chap, sec)]}]({en_url}) (John DeNero, CC BY-NC-SA). "
               f"{DISCLAIMER_EN}\n")
    return pid, page_title[:80], f"{h1}\n\n{note}\n{body.strip()}\n", f"{en_h1}\n\n{note_en}\n{en_body.strip()}\n"


def split_sections(md):
    """→ (标题行之前的引言, [(小节编号, 小节全文)])"""
    parts = re.split(r"(?m)^(?=## \d+\.\d+\.\d+ )", md)
    head, subs = parts[0], []
    for p in parts[1:]:
        num = re.match(r"## (\d+\.\d+\.\d+)", p).group(1)
        subs.append((num, p))
    return head, subs


# ---------------------------------------------------------------- 每一讲

# 讲次 → (中文标题, 教材页面[(章, 节, 小节列表或 None)], 哔哩哔哩分集号)
LECTURES = {
    1: ("欢迎", [(1, 1, None)], 1),
    2: ("函数", [(1, 2, None), (1, 3, None)], 2),
    3: ("控制", [(1, 4, None), (1, 5, None)], 3),
    4: ("高阶函数", [(1, 6, [1, 2, 3, 4, 5])], 4),
    5: ("环境", [(1, 6, [6, 7, 8])], 5),
    6: ("函数抽象", [], 7),
    7: ("函数举例", [(1, 6, [9])], 8),
    8: ("Quest 复习", [], None),
    9: ("递归", [(1, 7, [1, 2, 3])], 9),
    10: ("树形递归", [(1, 7, [4, 5])], 10),
    11: ("序列", [(2, 1, None), (2, 3, [1, 2, 3])], 11),
    12: ("容器", [(2, 3, [4, 5])], 12),
    13: ("数据抽象", [(2, 2, None)], 13),
    14: ("树", [(2, 3, [6])], 14),
    15: ("可变性", [(2, 4, [1, 2, 3, 4, 5, 6])], 15),
    16: ("迭代器", [(4, 1, None), (4, 2, [1, 2, 3, 4])], 16),
    17: ("生成器", [(4, 2, [5, 6, 7, 8, 9, 10])], 17),
    18: ("对象", [(2, 5, [1, 2, 3])], 18),
    19: ("属性", [(2, 5, [4])], 19),
    20: ("继承", [(2, 5, [5, 6, 7, 8])], 20),
    21: ("表示", [(2, 7, None), (2, 6, None)], 21),
    22: ("组合", [(2, 3, [7]), (2, 9, [1, 2])], 22),
    23: ("分解", [(2, 9, [3]), (2, 4, [7, 8, 9])], 24),
    24: ("效率", [(2, 8, None)], 23),
    25: ("期中复习", [], 25),
    26: ("Scheme", [(3, 1, None), (3, 2, [1, 2])], 26),
    27: ("Scheme 列表", [(3, 2, [3, 4, 5])], 27),
    28: ("计算器", [(3, 3, None), (3, 4, None)], 28),
    29: ("解释器", [(3, 5, None)], 29),
    30: ("程序即数据", [], 31),
    31: ("宏", [], 32),
    32: ("SQL", [(4, 3, [1, 2])], 33),
    33: ("表", [(4, 3, [3, 4])], 34),
    34: ("聚合", [(4, 3, [5, 6])], 35),
    35: ("数据库", [], 36),
    36: ("趣味编程（选学）", [], None),
    37: ("设计函数", [], None),
    38: ("总结", [], 37),  # 官方这一讲没有公开录像；2024 年春季的《Final Examples》是同一位讲师的同一类总结讲
}


def lecture(n, en, official_video, slides, extra_links):
    zh, book, bili = LECTURES[n]
    iid = f"lec{n:02d}"
    pages, bodies, bodies_en = [], {}, {}
    for chap, sec, subs in book:
        pid, title, body, body_en = book_page(chap, sec, subs)
        pages.append({"id": pid, "title": title})
        bodies[pid] = body
        bodies_en[pid] = body_en
    own = os.path.join(HERE, "notes", f"{iid}.md")
    own_en = os.path.join(HERE, "notes", f"{iid}.en.md")
    if os.path.exists(own):
        pages.insert(0, {"id": iid, "title": "讲义"})
        bodies[iid] = open(own, encoding="utf8").read()
        bodies_en[iid] = open(own_en, encoding="utf8").read() if os.path.exists(own_en) else ""
    videos = []
    if bili:
        videos.append(L("video", "哔哩哔哩：中英双语字幕（2024 版，同一位讲师）", f"https://www.bilibili.com/video/{BILI}/?p={bili}"))
    if official_video:
        videos.append(L("video", "YouTube：官方视频（John DeNero）", official_video))
    links = []
    if slides:
        links.append(L("slides", "幻灯片（官方，英文）", slides))
    links += extra_links
    for chap, sec, _ in book:
        links.append(L("textbook", f"教材原文 {chap}.{sec} 节（英文）", f"{EN_SITE}pages/{EN_PAGE[(chap, sec)]}.html"))
    it = {"id": iid, "kind": "lecture", "title": f"第 {n} 讲：{zh}", "periods": 2, "pages": pages, "videos": videos, "links": links, "practice": []}
    if "Optional" in en or "可选" in zh or "选学" in zh:
        it["optional"] = True
    return it, bodies, bodies_en


# ---------------------------------------------------------------- 课表

EXAM = """# {title}

> 本页由海纳协会编写。{DISCLAIMER_ZH}

自学者参加不了官方考试，可以用往年试题自测：

1. 打开官方的往年试题页面（[Resources]({url})，页面下方也有链接），选一份对应的往年试卷。官方提供 PDF 试卷和参考答案，有些学期还有讲解视频。
2. **限时**完成：Quest 约 1 小时，期中考试 2 小时，期末考试 3 小时。和正式考试一样，只允许带一张自己写的笔记纸。
3. 对照参考答案批改，把做错的题按主题记下来，回到对应的讲义和练手题复习。

考试范围和复习方法见第 8 讲（Quest 复习）、第 25 讲（期中复习）和第 38 讲（总结）的讲义。
"""

EXAM_EN = """# {title_en}

> This page is written by the HINAA (海纳协会). {DISCLAIMER_EN}

Self-learners cannot take the official exams, but you can self-test with past exams:

1. Open the official past-exams page ([Resources]({url}); the link is also at the bottom of this page) and pick a matching past exam. PDFs and solutions are provided, and some semesters also have walkthrough videos.
2. Complete it **within the time limit**: about 1 hour for the Quest, 2 hours for the midterm, 3 hours for the final. As in the real exam, you may bring one sheet of your own handwritten notes.
3. Grade yourself against the official solutions, note the topics of the problems you missed, and go back to the corresponding lecture notes and practice problems.

The exam scope and review advice are in the notes for Lecture 8 (Quest Review), Lecture 25 (Midterm Review), and Lecture 38 (Conclusion).
"""

HW11 = """# 作业 11：收尾

> 本页由海纳协会编写。

官方的最后一次作业（HW 11: Finale）是学期末的几份课程反馈问卷，以及为 Scheme 递归艺术作品投票，只对选课学生开放，自学者可以跳过。想看看官方作业页长什么样，见页面下方的链接。

## 学完之后做什么

1. **回顾四个项目**。Hog、Cats、Ants、Scheme 解释器都在自己的仓库里，挑一个重新读一遍自己写的代码，想想哪里现在可以写得更清楚。
2. **整理自己的笔记**。期末考试允许带一张自己写的笔记纸，整理的过程本身就是复习。
3. **自测期末**。从官方 Resources 页面选一份往年的期末试卷，限时 3 小时完成，再对照答案批改（见「期末考试」条目）。
4. **想一想接下来学什么**：第 38 讲的讲义列出了 CS61 系列的后续课程。
"""

HW11_EN = """# Homework 11: Finale

> This page is written by the HINAA (海纳协会).

The official final homework (HW 11: Finale) consists of end-of-semester surveys and voting for the Scheme recursive-art contest entries; it is only open to enrolled students, so self-learners may skip it. See the link at the bottom of this page for the official assignment page.

## What to do after finishing the course

1. **Revisit the four projects.** Hog, Cats, Ants, and your Scheme interpreter all live in your repository. Pick one and re-read the code you wrote; think about what you could now express more clearly.
2. **Organize your notes.** The final exam allows one sheet of your own handwritten notes, and making that sheet is itself excellent review.
3. **Self-test the final.** Pick a past final from the official Resources page, complete it within 3 hours, and grade it against the solutions (see the Final exam item).
4. **Think about what to learn next** — the notes for Lecture 38 list the follow-up courses in the CS61 series.
"""

ZIP_ROOT = f"https://raw.githubusercontent.com/{MIRROR}/HEAD/"


def zip_of(iid):
    m = re.fullmatch(r"(lab|hw)(\d\d)", iid)
    if m:
        return f"{ZIP_ROOT}{m.group(1)}/{iid}/{iid}.zip"
    m = re.fullmatch(r"proj-(hog|cats|ants|scheme)", iid)
    if m:
        return f"{ZIP_ROOT}proj/{m.group(1)}/{m.group(1)}.zip"
    return None


def practice_title(q):
    """练手题在「要做什么」页列表里显示的标题：有 title 用 title；没有时取提示的第一句，在句号或代码处截断。"""
    t = q.get("title")
    if t:
        return t
    line = q["prompt"].split("\n")[0]
    line = re.sub(r"[*_`]", "", line)
    cut = re.search(r"^[^。「」：:]{2,32}[。：:]|[`（(]", line)
    return (line[:cut.start()] if cut else line[:30]).strip()


def overview(it):
    """实验、作业、讨论课的「要做什么」页：说明站内练手题和本地做法（海纳协会编写）。"""
    kind = {"lab": "实验", "assignment": "作业", "section": "讨论课"}[it["kind"]]
    titles = [practice_title(q) for q in it["practice"]]
    lines = [f"# {it['title']}", "", "> 本页由海纳协会编写，说明这次" + kind + "在站内怎样完成。题目改编自官方材料，官方原文见页面下方的链接。" + DISCLAIMER_ZH, "",
             "## 这次要做什么", "", f"这次{kind}的题目已经改编成页面下方的 {len(titles)} 道练手题，可以直接在浏览器里作答：", ""]
    lines += [f"{i + 1}. {t}" for i, t in enumerate(titles)]
    langs = {q.get("lang") for q in it["practice"] if q["type"] == "code"}
    lines += ["", "代码题在浏览器里运行：写完函数后点「运行测试」，测试会逐行执行调用表达式，并和参考答案的输出比较。" if "python" in langs else "",
              "SQL 题在浏览器里运行：写出 SELECT 查询，结果会和参考答案的查询结果比较。" if "sql" in langs else ""]
    if it["kind"] == "section":
        lines += ["", "## 怎么用", "", "讨论课原本是小组在纸上完成的练习。建议先自己在纸上想清楚思路，再到练手题里写代码验证。官方的题目和参考答案见页面下方的链接；参考答案请在认真想过之后再看。"]
    else:
        z = zip_of(it["id"])
        name = z.rsplit("/", 1)[1][:-4] if z else ""
        lines += ["", "## 用官方起始代码在本地做（可选）", "",
                  f"1. 下载起始代码 [{name}.zip]({z})，解压到一个文件夹里。" if z else "1. 到官方原文页面下载起始代码。",
                  f"2. 在这个文件夹里打开终端，补全起始文件里标着 `YOUR CODE HERE` 的部分。",
                  f"3. 运行 `python3 ok -q 题目名 --local` 测试某一题，运行 `python3 ok --score --local` 查看全部得分。自学者没有伯克利的账号，命令后面要加上 `--local`，也不需要提交。",
                  "", "## 参考答案", "", "官方参考答案见页面下方的链接。建议做完、或者认真想过之后再看。"]
    return "\n".join(l for l in lines if l is not None).replace("\n\n\n", "\n\n") + "\n"


def overview_en(it):
    """overview() 的英文对照页。练手题本身是中文的，列表沿用中文标题。"""
    kind = {"lab": "lab", "assignment": "homework", "section": "discussion"}[it["kind"]]
    kind_zh = {"lab": "实验", "assignment": "作业", "section": "讨论课"}[it["kind"]]
    titles = [practice_title(q) for q in it["practice"]]
    lines = [f"# {it['title']}", "", f"> This page is written by the HINAA (海纳协会) to explain how to complete this {kind} on our site. "
             f"The problems are adapted from the official {kind_zh} materials; see the links below for the originals. {DISCLAIMER_EN}", "",
             "## What to do", "", f"The problems of this {kind} have been adapted into the {len(titles)} practice problems shown below, "
             "which you can answer directly in the browser (the practice problems themselves are in Chinese):", ""]
    lines += [f"{i + 1}. {t}" for i, t in enumerate(titles)]
    langs = {q.get("lang") for q in it["practice"] if q["type"] == "code"}
    lines += ["", "Code problems run in the browser: fill in the function, press 「运行测试」 (run tests), and each test call is executed and compared with the reference output." if "python" in langs else "",
              "SQL problems run in the browser: write a SELECT query, and its result is compared with the reference query's result." if "sql" in langs else ""]
    if it["kind"] == "section":
        lines += ["", "## How to use it", "", "Discussions were originally paper-and-pencil exercises done in small groups. Sketch your approach on paper first, then verify it in the practice problems. The official worksheet and solutions are linked below; look at the solutions only after a serious attempt."]
    else:
        z = zip_of(it["id"])
        name = z.rsplit("/", 1)[1][:-4] if z else ""
        lines += ["", "## Doing it locally with the official starter code (optional)", "",
                  f"1. Download the starter code [{name}.zip]({z}) and unzip it into a folder." if z else "1. Download the starter code from the official page linked below.",
                  "2. Open a terminal in that folder and fill in the parts marked `YOUR CODE HERE`.",
                  "3. Run `python3 ok -q <problem name> --local` to test one problem, or `python3 ok --score --local` for the total score. Self-learners have no Berkeley account, so add `--local` and skip the submission.",
                  "", "## Solutions", "", "The official solutions are linked below. Look at them only after a serious attempt."]
    return "\n".join(l for l in lines if l is not None).replace("\n\n\n", "\n\n") + "\n"


class Rows(HTMLParser):
    def __init__(self):
        super().__init__()
        self.rows, self.row, self.cell, self.a, self.skip = [], None, None, None, 0

    def handle_starttag(self, tag, attrs):
        if tag in ("script", "style"):
            self.skip += 1
        elif tag == "tr":
            self.row = []
        elif tag in ("td", "th") and self.row is not None:
            self.cell = []
        elif tag == "a" and self.cell is not None:
            self.a = [dict(attrs).get("href") or "", ""]

    def handle_endtag(self, tag):
        if tag in ("script", "style"):
            self.skip -= 1
        elif tag == "a" and self.a is not None:
            self.cell.append(("a", re.sub(r"\s+", " ", self.a[1]).strip(), self.a[0]))
            self.a = None
        elif tag in ("td", "th") and self.cell is not None:
            self.row.append(self.cell)
            self.cell = None
        elif tag == "tr" and self.row is not None:
            self.rows.append(self.row)
            self.row = None

    def handle_data(self, data):
        if self.skip or self.cell is None:
            return
        if self.a is not None:
            self.a[1] += data
        elif data.strip():
            self.cell.append(("t", re.sub(r"\s+", " ", data).strip()))


TERMS = {
    "Getting Started": "入门准备", "Functions": "函数", "Control": "控制", "Environment Diagrams": "环境图",
    "Higher-Order Functions": "高阶函数", "Lambda Expressions": "lambda 表达式", "Recursion": "递归",
    "Tree Recursion": "树形递归", "Python Lists": "Python 列表", "Sequences": "序列", "Data Abstraction": "数据抽象",
    "Trees": "树", "Iterators": "迭代器", "Mutability": "可变性", "Generators": "生成器", "OOP": "面向对象编程",
    "Object-Oriented Programming": "面向对象编程", "Inheritance": "继承", "Linked Lists": "链表", "Mutable Trees": "可变的树",
    "Scheme": "Scheme", "Scheme Lists": "Scheme 列表", "Interpreters": "解释器", "Programs as Data": "程序即数据", "Macros": "宏",
    "SQL": "SQL", "Finale": "收尾",
}
WEEKS = {1: "欢迎、函数", 2: "控制、高阶函数、环境", 3: "函数抽象与函数举例", 4: "递归、树形递归", 5: "序列、容器", 6: "数据抽象、树、可变性",
         7: "迭代器、生成器、对象", 8: "属性、继承、表示", 9: "组合、分解、效率", 11: "期中考试、Scheme", 12: "Scheme 列表、计算器、解释器",
         13: "程序即数据、宏、SQL", 14: "表、聚合、数据库", 15: "设计函数与总结", 17: "期末考试"}
PROJECTS = {
    "Hog": ("proj-hog", "项目 1：Hog（掷骰子游戏）", 10),
    "Cats": ("proj-cats", "项目 2：Cats（打字测速与自动纠错）", 12),
    "Ants": ("proj-ants", "项目 3：Ants（蚂蚁大战蜜蜂）", 16),
    "Scheme": ("proj-scheme", "项目 4：Scheme 解释器", 20),
}
EXAM_TITLES_EN = {"exam-quest": "Quiz (Quest)", "exam-midterm": "Midterm Exam", "exam-final": "Final Exam"}


def zh_topic(s):
    return "、".join(TERMS.get(t.strip(), t.strip()) for t in s.split(","))


def build():
    import practice as P  # noqa: E402

    index = raw("index.html", "index.html")
    p = Rows()
    p.feed(index)
    weeks, bodies, bodies_en, week = {}, {}, {}, 0
    url = lambda u: urllib.parse.urljoin(SITE, u.strip())
    seen = set()
    for row in p.rows:
        if row and row[0] and row[0][0][0] == "t" and re.fullmatch(r"\d+", row[0][0][1]):
            week = int(row[0][0][1])
        items = weeks.setdefault(week, [])
        for cell in row:
            ctx, lec = None, None
            toks = list(cell)
            # 讲座：一个单元格里是「N. 标题」加若干链接
            first = toks[0] if toks else None
            if first and first[0] == "t" and re.match(r"\d+\. ", first[1]):
                n, en = int(first[1].split(".")[0]), first[1].split(". ", 1)[1].strip()
                video = next((url(t[2]) for t in toks if t[0] == "a" and t[1] == "Videos"), None)
                slides = next((url(t[2]) for t in toks if t[0] == "a" and t[1].startswith("Slides")), None)
                extra = [L("other", f"课堂演示代码 {t[1]}", url(t[2])) for t in toks if t[0] == "a" and re.search(r"\.(py|scm|sql)$", t[1])]
                extra += [L("other", "Type Hints（类型注解）阅读材料（官方，英文）", url(t[2])) for t in toks if t[0] == "a" and t[1] == "Type Hints Reading"]
                it, b, b_en = lecture(n, en, video, slides, extra)
                items.append(it)
                bodies.update(b)
                bodies_en.update(b_en)
                continue
            for tok in toks:
                text = tok[1]
                if tok[0] == "t":
                    kind = "midterm" if text.startswith("Midterm (") else "final" if text.startswith("Final (") else "quest" if "Quest (" in text else None
                    if kind and kind not in seen:
                        seen.add(kind)
                        title = {"midterm": "期中考试", "final": "期末考试", "quest": "小测验（Quest）"}[kind]
                        items.append({"id": f"exam-{kind}", "kind": "exam", "title": title, "periods": 3, "pages": [], "videos": [],
                                      "links": [L("exams", "往年试题与解答（官方 Resources 页面）", url("resources.html"))], "practice": []})
                    continue
                href = url(tok[2])
                m = re.match(r"(Lab|Disc|HW) (\d+): (.+)", text)
                if m:
                    k, n, topic = m.group(1), int(m.group(2)), m.group(3)
                    kind, name, per = {"Lab": ("lab", "实验", 3), "Disc": ("section", "讨论课", 2), "HW": ("assignment", "作业", 4)}[k]
                    ctx = {"id": f"{k.lower()}{n:02d}", "kind": kind, "title": f"{name} {n}：{zh_topic(topic)}", "periods": per, "pages": [],
                           "videos": [], "links": [L("labs" if k == "Lab" else "assignments" if k == "HW" else "notes", f"官方原文：{text}", href)], "practice": []}
                    items.append(ctx)
                elif text in PROJECTS and text not in seen:
                    seen.add(text)
                    pid, title, per = PROJECTS[text]
                    ctx = {"id": pid, "kind": "project", "title": title, "periods": per, "pages": [], "videos": [],
                           "links": [L("assignments", f"官方原文：{text} 项目说明", href)], "practice": []}
                    items.append(ctx)
                elif text == "(Optional) Scheme Contest":
                    ctx = {"id": "proj-scheme-contest", "kind": "project", "title": "Scheme 递归艺术比赛（选做）", "periods": 4, "optional": True,
                           "pages": [], "videos": [], "links": [L("assignments", "官方原文：Scheme Contest", href), L("other", "往届作品（Scheme Gallery）", url("proj/scheme_gallery.html"))], "practice": []}
                    items.append(ctx)
                elif text == "Solutions" and items and items[-1]["kind"] in ("lab", "section", "assignment"):
                    items[-1]["links"].append(L("other", "官方参考答案（英文）", href))
                elif text in ("Video", "Getting Started Videos") and items and items[-1]["kind"] in ("lab", "section", "assignment", "project"):
                    items[-1]["videos"].append(L("video", "官方讲解视频（YouTube）" if text == "Video" else "项目入门讲解视频（YouTube）", href))

    # 题目说明、练手题（中文正文用 assignments/<id>.md 或 overview() 模板；英文对照用 <id>.en.md 或 overview_en()）
    for its in weeks.values():
        for it in its:
            it["practice"] = P.PRACTICE.get(it["id"], [])
            f = os.path.join(HERE, "assignments", f"{it['id']}.md")
            f_en = os.path.join(HERE, "assignments", f"{it['id']}.en.md")
            body, body_en = None, ""
            if os.path.exists(f):
                body = open(f, encoding="utf8").read()
                body_en = open(f_en, encoding="utf8").read() if os.path.exists(f_en) else ""
            elif it["kind"] in ("lab", "assignment", "section") and it["practice"]:
                body = overview(it)
                body_en = overview_en(it)
            elif it["kind"] == "exam":
                body = EXAM.format(title=it["title"], url=url("resources.html"), DISCLAIMER_ZH=DISCLAIMER_ZH)
                body_en = EXAM_EN.format(title_en=EXAM_TITLES_EN[it["id"]], url=url("resources.html"), DISCLAIMER_EN=DISCLAIMER_EN)
            elif it["id"] == "hw11":
                it["optional"] = True
                body = HW11
                body_en = HW11_EN
            else:
                body = None
            if body:
                it["pages"] = [{"id": it["id"], "title": "要做什么"}] + it["pages"]
                bodies[it["id"]] = body
                if body_en:
                    bodies_en[it["id"]] = body_en
            z = zip_of(it["id"])
            if z:
                it["links"].insert(0, L("assignments", f"起始代码 {z.rsplit('/', 1)[1]}（GitHub）", z))

    mods = []
    for w in sorted(weeks):
        if weeks[w]:
            mods.append({"id": f"week-{w}", "title": f"第 {w} 周：{WEEKS[w]}", "items": weeks[w]})
    guide = {"id": "guide", "kind": "reading", "title": "开始之前：这门课怎么学", "periods": 1, "pages": [{"id": "guide", "title": "学习指南"}],
             "videos": [], "links": [L("website", "2026 春季学期课程网站（存档）", SITE), L("textbook", "教材 Composing Programs（英文）", "https://www.composingprograms.com/"),
                                     L("translation", "教材中文翻译（csfive）", "https://composingprograms.netlify.app/"),
                                     L("other", "Python Tutor：在线画环境图", "https://pythontutor.com/cp/composingprograms.html")], "practice": []}
    bodies["guide"] = open(os.path.join(HERE, "guide.md"), encoding="utf8").read()
    bodies_en["guide"] = open(os.path.join(HERE, "guide.en.md"), encoding="utf8").read()
    mods.insert(0, {"id": "start", "title": "开始之前", "items": [guide]})
    return mods, bodies, bodies_en


def main():
    mods, bodies, bodies_en = build()
    c = json.load(open(os.path.join(OUT, "course.json"), encoding="utf8"))
    c["instructors"] = ["Dan Garcia", "Manuel A Sabin"]
    c["license"] = ("讲义译自教材 Composing Programs（© John DeNero，CC BY-NC-SA），中文译文来自 csfive/composing-programs-zh；"
                    "题目说明与练手题据 UC Berkeley CS61A 2026 春季的官方材料改写，版权归原课程组；其余文字 © 海纳协会。"
                    "所有译文为非官方翻译，仅限本校非商业学习交流使用，版权归原作者所有。")
    keep = [l for l in c["links"] if "2026 春季" not in l["label"]]
    c["links"] = [L("website", "网站 · 2026 春季（站内课程内容按这一学期整理）", SITE), L("translation", "教材中文翻译 · csfive", "https://composingprograms.netlify.app/")] + \
                 [l for l in keep if "composingprograms.netlify.app" not in l["url"]]
    c["modules"] = mods
    for f in os.listdir(OUT):
        if f.endswith(".md") and not f.endswith(".en.md"):
            if f[:-3] not in bodies:
                os.remove(os.path.join(OUT, f))
        elif f.endswith(".en.md"):
            if f[:-6] not in bodies:
                os.remove(os.path.join(OUT, f))
    used = [p["id"] for m in mods for it in m["items"] for p in it["pages"]]
    assert len(used) == len(set(used)) and set(used) == set(bodies), set(used) ^ set(bodies)
    missing_en = [pid for pid in used if pid not in bodies_en or not bodies_en[pid].strip()]
    assert not missing_en, f"缺英文对照页：{missing_en}"
    for pid, body in bodies.items():
        open(os.path.join(OUT, pid + ".md"), "w", encoding="utf8").write(body)
    for pid, body in bodies_en.items():
        if pid in used:
            open(os.path.join(OUT, pid + ".en.md"), "w", encoding="utf8").write(body)
    open(os.path.join(OUT, "course.json"), "w", encoding="utf8").write(json.dumps(c, ensure_ascii=False, indent=1) + "\n")
    items = [it for m in mods for it in m["items"]]
    print("模块", len(mods), "条目", len(items), "页面", len(used), "（中英对照", len(used), "）",
          "无正文条目", [it["id"] for it in items if not it["pages"]],
          "练手题", sum(len(it["practice"]) for it in items))


if __name__ == "__main__":
    main()
