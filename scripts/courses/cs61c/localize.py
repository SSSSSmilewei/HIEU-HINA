"""把 CS61C 讲义里的官网图片搬到站内，并把章内交叉引用改成能点的链接（2026-12-24）。

官网图片地址（notes.cs61c.org/content/…/images/…）直接打开返回的是网页，不是图片，讲义里全部显示不出来。
图片取自官方仓库 61c-teach/course-notes（CC BY-NC-ND 4.0），只转存成 WebP，不裁剪、不改内容。

用法（仓库根目录；重跑 build.py 之后再跑一次，可以重复执行）：
    git clone --depth 1 https://github.com/61c-teach/course-notes <目录>
    python3 -I scripts/courses/cs61c/localize.py <目录>

做的事：
- 图片：存到 content/courses/cs61c/assets/，链接改成 /learn/cs61c/assets/<文件>；
- [文字](#sec-xxx)：站内没有这些标签，按官方仓库里标签的位置找到对应小节，改成「讲次页面#小节标题」；
- ![说明](#fig-xxx)、![说明](#tab-xxx)：前面章节的图表再放一次。插图换成原图，表格改成指到原表的链接；
- 相对路径的 PDF、工具页：改成官方仓库 / 官网的完整地址。
"""

import glob
import os
import posixpath
import re
import sys
import unicodedata
from concurrent.futures import ThreadPoolExecutor
from io import BytesIO

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../.."))
COURSE = os.path.join(ROOT, "content/courses/cs61c")
SITE = "https://notes.cs61c.org/"
REPO = "https://github.com/61c-teach/course-notes/blob/main/"
FENCE = re.compile(r"^\s*(```+|~~~+)")


def outside_fences(text):
    """逐行给出 (行首位置, 行)，跳过代码块。"""
    pos, fence = 0, None
    for line in text.split("\n"):
        m = FENCE.match(line)
        if m:
            if fence is None:
                fence = m.group(1)[:3]
            elif m.group(1).startswith(fence):
                fence = None
        elif fence is None:
            yield pos, line
        pos += len(line) + 1


def heading_id(text):
    """和 src/client/markdown.ts 的 headingId 一致。"""
    t = re.sub(r"\$[^$]+\$|<[^>]+>|\\\(.*?\\\)", "", text)
    t = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", t).lower()
    t = re.sub(r"(?<!\w)_([^_]+)_(?!\w)", r"\1", t)
    t = "".join(c for c in t if unicodedata.category(c)[0] in "LN" or c.isspace() or c in "_-")
    return re.sub(r"\s+", "-", t.strip()) or "section"


def page_headings(path):
    """[(级别, 标题, 锚点)]，重名的锚点加 -1、-2，和渲染器一致。"""
    out, seen = [], {}
    for _, line in outside_fences(open(path, encoding="utf8").read()):
        m = re.match(r"^(#{1,6})\s+(.+?)\s*#*$", line)
        if m:
            i = heading_id(m.group(2))
            n = seen.get(i, 0)
            seen[i] = n + 1
            out.append((len(m.group(1)), m.group(2), f"{i}-{n}" if n else i))
    return out


def label_index(notes):
    """标签 → (文件标题, 小节标题或 None)。标在小节前面的指那个小节，标在图表上的指它所在的小节。"""
    labels, topics, home = {}, {}, {}
    for f in sorted(glob.glob(os.path.join(notes, "content/**/*.md"), recursive=True)):
        s = open(f, encoding="utf8").read()
        m = re.search(r'^title:\s*"?(.*?)"?\s*$', s[:2000], re.M)
        title = m.group(1) if m else ""
        body = re.match(r"^---\n.*?\n---\n", s, re.S)
        front = body.end() if body else 0
        heads = [(p, re.sub(r"^#+\s+", "", l).strip()) for p, l in outside_fences(s) if p >= front and re.match(r"^#{1,6}\s", l)]
        rel = os.path.relpath(f, os.path.join(notes, "content"))
        topics.setdefault(posixpath.splitext(rel)[0], (title, None))
        if rel.endswith("index.md"):
            topics.setdefault(posixpath.dirname(rel), (title, None))
        for m in re.finditer(r'^\(([\w-]+)\)=\s*$|^\s*:?(?:label|name):\s*"?([\w-]+)|"label":\s*"([\w-]+)"', s, re.M):
            name = m.group(1) or m.group(2) or m.group(3)
            after = next((h for h in heads if h[0] >= m.end()), None)
            before = next((h for h in reversed(heads) if h[0] < m.start()), None)
            hit = after if m.group(1) and after and not s[m.end() : after[0]].strip() else before
            labels.setdefault(name, (title, hit[1] if hit else None))
            home.setdefault(name, f"{SITE}content/{posixpath.splitext(rel)[0]}#{name}")
    return labels, topics, home


def figure_index(notes):
    """插图标签 → 图片的官网地址。讲义里有些地方是把前面章节的插图再放一次，写的是标签。"""
    out = {}
    for f in glob.glob(os.path.join(notes, "content/**/*.md"), recursive=True):
        s = open(f, encoding="utf8").read()
        for m in re.finditer(r"^:{3,}\s*\{figure\}\s*(\S+)\s*\n((?:\s*:[\w-]+:.*\n)*)", s, re.M):
            lab = re.search(r"^\s*:(?:label|name):\s*(\S+)", m.group(2), re.M)
            if lab and not m.group(1).startswith("#"):
                path = posixpath.normpath(posixpath.join(posixpath.relpath(posixpath.dirname(f), notes), m.group(1)))
                out.setdefault(lab.group(1), SITE + path)
    return out


def main(notes):
    from PIL import Image

    os.makedirs(os.path.join(COURSE, "assets"), exist_ok=True)
    labels, topics, home = label_index(notes)
    figures = figure_index(notes)
    pages = {}
    for f in sorted(glob.glob(os.path.join(COURSE, "lec*.en.md"))):
        pid = os.path.basename(f)[:-6]
        en, zh = page_headings(f), page_headings(f[:-6] + ".md")
        if [h[0] for h in en] != [h[0] for h in zh]:
            raise SystemExit(f"{pid}：中英文标题层级对不上")
        pages[pid] = (en, zh)

    def locate(target, lang, here):
        """(文件标题, 小节标题) → 站内地址；找不到给 None。先找本页，再找别的讲次。"""
        title, sec = target
        for pid in sorted(pages, key=lambda p: (p != here, p)):
            en, zh = pages[pid]
            for i, h in enumerate(en):
                if h[0] != 2 or h[1] != title:
                    continue
                at = i
                if sec:
                    for j in range(i + 1, len(en)):
                        if en[j][0] <= 2:
                            break
                        if en[j][1].rstrip("# ") == sec.rstrip("# "):
                            at = j
                            break
                a = (en if lang == "en" else zh)[at][2]
                return f"#{a}" if pid == here else f"/courses/cs61c/learn/{pid}#{a}"
        return None

    images, unknown, done = {}, set(), 0

    def image(url):
        path = posixpath.normpath(url[len(SITE) :])
        src = os.path.join(notes, path)
        if not os.path.isfile(src):
            unknown.add(url)
            return url
        base = path.removeprefix("content/").replace("/images/", "-").replace("/", "-")
        name = base if base.endswith(".svg") else os.path.splitext(base)[0] + ".webp"
        if images.setdefault(name, src) != src:
            raise SystemExit(f"图片重名：{name}")
        return f"/learn/cs61c/assets/{name}"

    for f in sorted(glob.glob(os.path.join(COURSE, "*.md"))):
        pid = os.path.basename(f).split(".")[0]
        lang = "en" if f.endswith(".en.md") else "zh"
        own = {h[2] for h in page_headings(f)}
        text = old = open(f, encoding="utf8").read()

        def link(m):
            nonlocal done
            url = m.group(1)
            if url[1:] in own:
                return m.group(0)  # 上次已经改好的本页小节
            if url.startswith("../resources/"):
                new = REPO + "content/" + url[3:]
            elif url.startswith("../../tools/"):
                new = SITE + url[6:].removesuffix(".md")
            else:
                key = url.removeprefix(SITE + "content/") if url.startswith(SITE) else url
                topic, _, label = key.partition("#")
                label = label or (topic if topic.rstrip("=") in labels and "/" not in topic else "")
                target = labels.get(label.rstrip("=")) if label else topics.get(topic.rstrip("/"))
                new = locate(target, lang, pid) if target else None
                if not new:
                    # 站内没有收录的章节（指令速查表等）：指到官方笔记
                    new = home.get(label.rstrip("="))
                    if not new or url.startswith("http"):
                        if not url.startswith("http"):
                            unknown.add(url)
                        return m.group(0)
            done += 1
            return m.group(0).replace(url, new, 1)

        def embed(m):
            """图片语法里写的是标签：插图换成原图；表格没有图，改成指到那张表的链接。"""
            alt, label = m.group(1), m.group(3)
            if label in figures:
                return f"![{alt}]({figures[label]})"
            return f"[{'图表见：' if lang == 'zh' else 'See: '}{alt}]({m.group(2)})"

        text = re.sub(r"!\[([^\]]*)\]\(((?:" + re.escape(SITE) + r"content/[^\s)#]*)?#([\w-]+))\)", embed, text)
        text = re.sub(re.escape(SITE) + r"[^\s)\"'>]+\.(?:png|jpe?g|svg|gif)", lambda m: image(m.group(0)), text)
        ref = r"(?:#[\w-]+|\.\./[^\s)]+|(?:sec|tab|fig|code)-[\w=-]+|" + re.escape(SITE) + r"content/[^\s)]*)"
        text = re.sub(r"\]\((" + ref + r")(?=[\s)])", link, text)
        if text != old:
            open(f, "w", encoding="utf8").write(text)

    def save(item):
        name, src = item
        dst = os.path.join(COURSE, "assets", name)
        if name.endswith(".svg"):
            data = open(src, "rb").read()
        else:
            im = Image.open(src)
            im = im.convert("RGBA" if im.mode in ("RGBA", "LA", "P") else "RGB")
            blobs = []
            for opt in ({"lossless": True}, {"quality": 88}):
                b = BytesIO()
                im.save(b, "WEBP", method=4, **opt)
                blobs.append(b.getvalue())
            data = min(blobs, key=len)
        open(dst, "wb").write(data)
        return len(data)

    with ThreadPoolExecutor(8) as ex:
        total = sum(ex.map(save, images.items()))
    print(f"图片 {len(images)} 张（{total / 1e6:.1f} MB），改好链接 {done} 处；没有对上的 {len(unknown)}：{sorted(unknown)[:40]}")


if __name__ == "__main__":
    main(os.path.abspath(sys.argv[1]))
