"""把官方作业/项目页面（.staging/course-cache/cs61b/pages/*.html 的 main-content）转成 Markdown 英文草稿，
与 scripts/courses/cs61b/{hw,proj}/<id>.md 的中文翻译同结构（供 align.py 逐块对齐后微调）。

用法（在仓库根目录）：
    python3 scripts/courses/cs61b/pages_en.py            # 干跑：报告
    python3 scripts/courses/cs61b/pages_en.py --write   # 写出 <id>.en.md 草稿（覆盖已有 .en.md 会跳过，除非 --force）

说明：草稿只保证「结构和官方页面对得上」；和中文页逐块对齐（补出处说明行、补本站补充段、修标题层级）
由后续人工/子代理用 scripts/courses/cs61b/align.py 核对完成。
"""

import os
import re
import sys
from html.parser import HTMLParser

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "../../.."))
PAGES = os.path.join(ROOT, ".staging/course-cache/cs61b/pages")

# 页面 id → (html 文件名, 中文源文件相对路径)
PAGES_MAP = {
    "hw01": "hw01", "hw02": "hw02", "hw03": "hw03", "hw04": "hw04",
    "hw06": "hw06", "hw08": "hw08", "hw09": "hw09",
    "proj0": "proj0", "proj1": "proj1", "proj2": "proj2", "proj3": "proj3",
    "proj4": "proj4", "proj4a": "proj4a", "proj4b": "proj4b", "proj4c": "proj4c",
    "proj4d": "proj4d", "proj4-data": "proj4-data", "proj4-testing": "proj4-testing",
    "proj4-bonus": "proj4-bonus-features",
    "proj5": "proj5", "proj5a": "proj5a", "proj5b": "proj5b", "proj5c": "proj5c",
    "proj5-ambition": "proj5-ambition", "proj5-bugs": "proj5-bugs",
    "proj5-checkoff": "proj5-checkoff", "proj5-partnerships": "proj5-partnerships",
}


def text_of(html):
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", html)).strip()


def slug(s):
    s = s.lower()
    s = re.sub(r"[^a-z0-9\s-]", "", s)
    return re.sub(r"\s+", "-", s.strip())


class Md(HTMLParser):
    """把 main-content 的 HTML 转成 Markdown。只处理常见标签，没见过的标签当透明。"""

    BLOCK_SKIP = {"script", "style", "svg", "nav"}
    KEEP_RAW = {"details"}

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.out = []          # 输出行缓冲
        self.skip_depth = 0    # 在被跳过的标签里
        self.raw_stack = []    # details 等原样保留的标签
        self.raw_buf = []
        self.para = []         # 当前段落的内联文本
        self.list_stack = []   # [(ul|ol, 缩进)]
        self.pre = None
        self.pre_buf = []
        self.table = None
        self.quote_depth = 0
        self.a_href = None

    # ---------- 内联 ----------
    def inline(self, s):
        return s

    def flush_para(self):
        text = "".join(self.para).strip()
        self.para = []
        if not text or text == "`":
            return
        text = re.sub(r"\s+", " ", text)
        if self.list_stack:
            # 列表项里的文本：交给 li 收集（li 结束时拼行）
            self._li_text += text
            return
        if self.quote_depth:
            self.out.append(["> " * self.quote_depth + text])
        else:
            self.out.append([text])

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag in self.BLOCK_SKIP:
            self.skip_depth += 1
            return
        if self.skip_depth:
            return
        if self.raw_stack:
            self.raw_buf.append(self.get_starttag_text())
            return
        if tag == "details":
            self.flush_para()
            self.raw_stack.append(tag)
            self.raw_buf.append(self.get_starttag_text())
            return
        if tag in ("h1", "h2", "h3", "h4", "h5", "h6"):
            self.flush_para()
            self.para.append("#" * int(tag[1]) + " ")
            self._in_heading = True
            return
        if tag == "p":
            if self.list_stack or self.quote_depth:
                # 列表项/引用里的 <p> 是软换行，不当新段落
                self.para.append(" ")
                return
            self.flush_para()
            return
        if tag == "pre":
            self.flush_para()
            self.pre = a.get("class", "")
            self.pre_buf = []
            return
        if tag in ("ul", "ol"):
            self.flush_para()
            self.list_stack.append((tag, len(self.list_stack) * 2 + (2 if self.quote_depth else 0)))
            self._li_text = ""
            return
        if tag == "li":
            self._li_text = ""
            return
        if tag == "table":
            self.flush_para()
            self.table = []
            return
        if tag == "blockquote":
            self.flush_para()
            self.quote_depth += 1
            return
        if tag == "hr":
            self.flush_para()
            self.out.append(["---"])
            return
        if tag == "br":
            self.para.append("\n")
            return
        if tag == "img":
            src = a.get("src", "")
            alt = a.get("alt", "")
            if self.list_stack:
                self._li_text += f"![{alt}]({src})"
            else:
                self.para.append(f"![{alt}]({src})")
            return
        if tag == "a":
            self.a_href = a.get("href", "")
            if self.a_href and not self.a_href.startswith("#"):
                self.para.append("[")
            return
        if tag in ("strong", "b"):
            self.para.append("**")
        if tag in ("em", "i"):
            self.para.append("*")
        if tag == "code":
            self.para.append("`")
        if tag == "summary":
            self.para.append("**")

    def handle_endtag(self, tag):
        if tag in self.BLOCK_SKIP:
            self.skip_depth = max(0, self.skip_depth - 1)
            return
        if self.skip_depth:
            return
        if self.raw_stack:
            if tag in self.raw_stack:
                self.raw_buf.append(f"</{tag}>")
                while self.raw_stack and self.raw_stack[-1] != tag:
                    self.raw_stack.pop()
                self.raw_stack.pop()
                raw = "".join(self.raw_buf)
                self.raw_buf = []
                # 压缩 details 的空白
                raw = re.sub(r"\n\s*\n(\s*\n)+", "\n\n", raw)
                self.out.append([raw])
            else:
                self.raw_buf.append(f"</{tag}>")
            return
        if tag in ("h1", "h2", "h3", "h4", "h5", "h6"):
            self._in_heading = False
            self.flush_para()
            return
        if tag == "p":
            self.flush_para()
            return
        if tag == "pre":
            code = "".join(self.pre_buf)
            code = code.rstrip("\n")
            lang = "java" if "language-java" in (self.pre or "") else ""
            self.out.append([f"```{lang}", code, "```"])
            self.pre = None
            return
        if tag in ("ul", "ol"):
            if self.list_stack:
                self.list_stack.pop()
            if not self.list_stack:
                self.out.append([])  # 列表后空行
            return
        if tag == "li":
            kind, ind = self.list_stack[-1] if self.list_stack else ("ul", 0)
            marker = "-" if kind == "ul" else "1."
            t = getattr(self, "_li_text", "")
            if self.quote_depth:
                self.out.append(["> " * self.quote_depth + " " * ind + marker + " " + t.strip()])
            else:
                self.out.append([" " * ind + marker + " " + t.strip()])
            return
        if tag == "table":
            rows = self.table or []
            self.table = None
            if rows:
                head = rows[0]
                self.out.append(["| " + " | ".join(head) + " |",
                                 "|" + "|".join([" --- " for _ in head]) + "|"] +
                                ["| " + " | ".join(r) + " |" for r in rows[1:]])
                self.out.append([])
            return
        if tag == "tr":
            if self.table is not None:
                self.table.append([c.strip() for c in getattr(self, "_row", [])])
                self._row = []
            return
        if tag in ("td", "th"):
            row = getattr(self, "_row", None) or []
            row.append("".join(self.para).strip())
            self._row = row
            self.para = []
            return
        if tag == "blockquote":
            self.flush_para()
            self.quote_depth = max(0, self.quote_depth - 1)
            if not self.quote_depth:
                self.out.append([])
            return
        if tag == "a":
            href = self.a_href
            self.a_href = None
            if href and not href.startswith("#"):
                self.para.append(f"]({href})")
            return
        if tag in ("strong", "b"):
            self.para.append("**")
        if tag in ("em", "i"):
            self.para.append("*")
        if tag == "code":
            self.para.append("`")
        if tag == "summary":
            self.para.append("**")
        if tag in ("div", "figure", "span", "ul", "li"):
            self.flush_para()

    def handle_data(self, data):
        if self.skip_depth:
            return
        if self.raw_stack:
            self.raw_buf.append(data)
            return
        if self.pre is not None:
            self.pre_buf.append(data)
            return
        if self.list_stack and not self.para:
            self._li_text = getattr(self, "_li_text", "") + data
            return
        self.para.append(data)

    def handle_startendtag(self, tag, attrs):
        if tag == "br":
            self.para.append("\n")
            return
        if tag == "img":
            a = dict(attrs)
            self.para.append(f"![{a.get('alt', '')}]({a.get('src', '')})")
            return
        if tag == "hr":
            self.out.append(["---"])


def html_to_md(path):
    s = open(path, encoding="utf8").read()
    i = s.find('id="main-content"')
    i = s.find(">", i) + 1
    j = s.find("<footer", i)
    body = s[i:j]
    # 相对链接补全成官方绝对地址
    body = body.replace('href="/', 'href="https://sp26.datastructur.es/')
    body = body.replace('src="/', 'src="https://sp26.datastructur.es/')
    # 去掉页内目录 nav
    body = re.sub(r"<nav\b.*?</nav>", "", body, flags=re.S)
    body = re.sub(r"<a[^>]*class=\"anchor-heading\".*?</a>", "", body, flags=re.S)
    p = Md()
    p.feed(body)
    lines = []
    for chunk in p.out:
        lines.extend(chunk)
        lines.append("")
    md = "\n".join(lines)
    md = re.sub(r"\n{3,}", "\n\n", md).strip("\n")
    # 行内残余标签清掉（svg 之类的漏网）
    md = re.sub(r"</?(?!details|summary|/details|p\b|code\b)[a-z]+[^>]*>", lambda m: m.group(0) if m.group(0).startswith("<details") or m.group(0).startswith("</details") or "<summary" in m.group(0) or "</summary" in m.group(0) else "", md)
    return md


def main():
    write = "--write" in sys.argv
    force = "--force" in sys.argv
    for pid, html in sorted(PAGES_MAP.items()):
        src = os.path.join(PAGES, html + ".html")
        if not os.path.exists(src):
            print(f"{pid}: ✗ 没有缓存页面 {html}.html")
            continue
        sub = "hw" if pid.startswith("hw") else "proj"
        zh_path = os.path.join(HERE, sub, pid + ".md")
        en_path = os.path.join(HERE, sub, pid + ".en.md")
        if not os.path.exists(zh_path):
            print(f"{pid}: ✗ 没有中文页 {sub}/{pid}.md")
            continue
        if os.path.exists(en_path) and not force:
            print(f"{pid}: 已有 .en.md，跳过（--force 覆盖）")
            continue
        md = html_to_md(src)
        if write:
            open(en_path, "w", encoding="utf8").write(md + "\n")
        print(f"{pid}: {len(md)} 字符 → {sub}/{pid}.en.md" + ("（写出）" if write else ""))


if __name__ == "__main__":
    main()
