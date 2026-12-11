"""从官方 sp26-gitbook 生成教材各章的英文页面 chNN.en.md（与 book/chNN.md 中文翻译逐段对齐）。

用法（在仓库根目录）：
    python3 scripts/courses/cs61b/book_en.py            # 干跑：只报告
    python3 scripts/courses/cs61b/book_en.py --write   # 写出 book/chNN.en.md

数据来源：.staging/course-cache/cs61b/gitbook-sp26/（Berkeley-CS61B/sp26-gitbook 克隆，缓存不进仓库）。

对齐策略（标题层级以中文页为准，逐个按顺序配对）：
- SUMMARY.md 给出每章的文件顺序；目录章的 README.md 是章首页（`# N. Title`），子文件按序拼接。
- 英文原文的标题层级和中文页不一致时（单文件章用 #### 当小节、目录章的 `# N.M`、setext 下划线标题），
  按中文页的层级重新输出成 ATX 标题。
- 连续两个标题、后者和前者去掉编号后完全相同（gitbook 的写作残留，如 16.2 的重复标题）时，删掉后一个。
- ch03a/b、ch29a/b：中文把一章拆成两页，英文在同样的小节边界上拆开，后半页补一个 H1 和出处说明。
- 生成的是 gitbook 原始语法（图片相对路径、{% hint %}、$$ 公式都保留），build.py 的 gitbook() 在构建时
  对中英两页做同一套转换；这里只做：去 YAML front-matter、去标题里的 <a> 锚点、去孤立的硬换行 `\\`、
  按中文页调标题层级。
- 每页 H1 后放一行出处说明，和中文页同位置的译者免责声明一一对应。
"""

import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "../../.."))
BOOK = os.path.join(ROOT, ".staging/course-cache/cs61b/gitbook-sp26")
OUT = os.path.join(HERE, "book")

NOTE_EN = ("> This page is the original English text from the official CS61B textbook "
           "(Berkeley-CS61B/sp26-gitbook), shown alongside the Chinese translation for bilingual reading.")


def load_summary():
    """SUMMARY.md → [(章号, 章标题, [文件相对路径])]。缩进的子条目（1.1、8.2 …）追加到上一章。"""
    s = open(os.path.join(BOOK, "SUMMARY.md"), encoding="utf8").read()
    chapters = []
    for line in s.split("\n"):
        m = re.match(r"^\s*\* \[(\d+(?:\.\d+)?)(?:[.]\s)?\s*(.+?)\]\(([^)]+)\)$", line)
        if not m:
            continue
        first = m.group(1).split(".")[0]
        num, title, rel = int(first), m.group(2).strip(), m.group(3)
        if chapters and chapters[-1][0] == num:
            chapters[-1][2].append(rel)
        else:
            chapters.append((num, title, [rel]))
    return {c[0]: c for c in chapters}


def strip_front_matter(md):
    return re.sub(r"\A---\n.*?\n---\n+", "", md, flags=re.S)


def strip_anchors(md):
    return re.sub(r"\s*<a href=\"#[^\"]*\"[^>]*></a>", "", md)


def clean(md):
    """front-matter、锚点、孤立的硬换行 `\\`（前后都是空行时）都去掉。"""
    md = strip_anchors(strip_front_matter(md))
    md = re.sub(r"\n\\\\\n", "\n\n", md)
    return md.strip("\n")


def titles_match(a, b):
    """两个标题去掉「N.M 」编号前缀后是否相同（忽略大小写）。"""
    strip = lambda t: re.sub(r"^\d+(\.\d+)?\s*", "", t).strip().lower()
    return strip(a) == strip(b) and strip(a) != ""


def headings(md):
    """[(级别, 起始行号)]。支持 ATX（#）和 setext（下一行 = 或 -）；围栏代码块里不算。"""
    out, fence = [], False
    lines = md.split("\n")
    for i, line in enumerate(lines):
        if re.match(r"^ {0,3}(`{3,}|~{3,})", line):
            fence = not fence
            continue
        if fence:
            continue
        m = re.match(r"^(#{1,6}) ", line)
        if m:
            out.append((len(m.group(1)), i))
            continue
        sm = re.match(r"^(=+|-+)\s*$", line)
        if sm and 0 < i and lines[i - 1].strip() and not re.match(r"^(#{1,6} |$)", lines[i - 1]) \
                and not re.match(r"^(=+|-+)\s*$", lines[i - 1]):
            out.append((1 if sm.group(1)[0] == "=" else 2, i - 1))
    # 去掉「紧跟其后的重复标题」：后一个和前一个去掉编号后同名（如 16.2 的 B-Tree Invariants）
    dedup = []
    for idx, (lv, ln) in enumerate(out):
        if dedup:
            plv, pln = dedup[-1]
            prev_text = re.sub(r"^#+\s*", "", lines[pln])
            cur_text = re.sub(r"^#+\s*", "", lines[ln])
            if pln != ln and titles_match(prev_text, cur_text):
                continue  # 丢弃重复的第二个标题
        dedup.append((lv, ln))
    return dedup


def source(num):
    """一章的原始英文（clean 过，保留 gitbook 语法）。

    - 章标题 H1 用 SUMMARY.md 的章标题（个别 README 里是过时的编号或笔误，如第 9 章写成「10.」、
      第 10 章写成「IIII」）。
    - 目录章每个子文件 front-matter 的 description（如「We always have to start somewhere.」）是
      这一节的题记，中文页把它译成标题下的斜体一行；英文页同样在节标题后输出 `*…*` 一行。
    - ch06 是「两个 H1 拼在一个文件」的特例：中文页把两部分排成 H1 + `## DLList` / `## 数组`，
      这里在 H1 后补 `## DLLists`，把第二个 H1「# 6. Arrays」降成 `##`。
    """
    _, title, files = load_summary()[num]
    parts = []
    for rel in files:
        md = open(os.path.join(BOOK, rel), encoding="utf8").read()
        desc = re.search(r"^description:\s*['\"]?(.+?)['\"]?\s*$", md, flags=re.M)
        body = clean(md)
        if desc and not body.startswith("#  ") and rel != files[0]:
            # 子文件的 description 排成节标题（`# N.M …`，随后会被降级）后的斜体题记
            body = re.sub(r"^(#[^#].*?)$", r"\1\n\n*" + desc.group(1).strip() + r"*", body, count=1, flags=re.M)
        parts.append(body)
    src = "\n\n".join(parts)
    src = re.sub(r"^#\s+.*$", f"# {num}. {title}", src, count=1, flags=re.M)
    if num == 6:
        src = re.sub(r"^(# 6\. DLLists and Arrays)$", r"\1\n\n## DLLists", src, count=1, flags=re.M)
        src = re.sub(r"^# 6\. Arrays$", "## 6. Arrays", src, count=1, flags=re.M)
    return src


def chapter_author(num):
    """章 README / 子文件 front-matter 里的作者（description: By X），没有则 None。"""
    _, _, files = load_summary()[num]
    for rel in files:
        md = open(os.path.join(BOOK, rel), encoding="utf8").read()
        m = re.search(r"description:\s*['\"]?By[:\s]+(.+?)['\"]?\s*\n", md)
        if m:
            return m.group(1).strip()
    return None


def zh_author(zh):
    """中文页里紧跟声明的「作者：…」行，没有则 None。"""
    m = re.search(r"^作者[：:](.+)$", zh, flags=re.M)
    return m.group(1).strip() if m else None



def zh_pages(pid):
    f = os.path.join(OUT, pid + ".md")
    return open(f, encoding="utf8").read()


# 中文把一章拆两页：页 id 前缀 → (拆法, 后半页 H1 标题)
SINGLE = {"ch03": "3. References, Recursion, and Lists — Part 2: IntLists"}
# 目录章按文件拆：a 半页 = SUMMARY 文件清单的前 n_a 个
DIRSPLIT = {"ch29": (4, "29. Basic Sorts — Part 2: Insertion Sort, Summary & Exercises")}


def join_files(files_):
    return "\n\n".join(clean(open(os.path.join(BOOK, rel), encoding="utf8").read()) for rel in files_)


def build(pid):
    """→ (英文页文本, 失败原因 | None)。"""
    m = re.match(r"ch(\d+)([ab]?)", pid)
    num, half = int(m.group(1)), m.group(2)
    zh = zh_pages(pid)
    names = zh_author(zh)
    author = None
    if names:
        author = chapter_author(num) or names.replace("、", ", ")
    if not half:
        return rebuild(source(num), zh, None, author), None

    files = load_summary()[num][2]
    if pid[:-1] in SINGLE:  # 单文件章拆页：按标题文本切
        src = source(num)
        lines = src.split("\n")
        hs = headings(src)
        cut_line = None
        for lv, ln in hs:
            text = re.sub(r"^#+\s*", "", lines[ln]).split("<")[0]
            if re.sub(r"[^A-Za-z]", "", text).lower() == "intlists":
                cut_line = ln
                break
        if cut_line is None:
            return None, f"ch{num}：找不到拆分标题 IntLists"
        part_src = "\n".join(lines[:cut_line]) if half == "a" else "\n".join(lines[cut_line:])
        return rebuild(part_src, zh_pages(pid), None if half == "a" else SINGLE[pid[:-1]]), None

    if pid[:-1] in DIRSPLIT:  # 目录章拆页：按文件切
        n_a, b_title = DIRSPLIT[pid[:-1]]
        fs = files[:n_a] if half == "a" else files[n_a:]
        return rebuild(join_files(fs), zh_pages(pid), None if half == "a" else b_title), None
    return None, f"ch{num}：未定义的拆分"


def rebuild(src, zh, extra_h1, author=None):
    """把 src 的标题层级改成和 zh 页一致（逐个顺序配对），输出页文本。

    extra_h1 为 None：src 自己以章标题 H1 开头，对应 zh 页的 H1；出处说明插在 H1 之后。
    extra_h1 为字符串：页首 H1 不在 src 里（拆分出的后半页），由 head 提供；src 从第一个小节标题开始。
    setext 标题（文字下一行 - 或 =）改写成 ATX 时把下划线行清空。
    author：中文页 H1 声明后有「作者：…」行时，英文页在同一位置放 By …。
    """
    src_positions = list(headings(src))
    zh_h = headings(zh)
    zh_levels = [lv for lv, _ in zh_h if lv != 1]
    if extra_h1:
        pairs = list(zip(src_positions, zh_levels))
        head = f"# {extra_h1}\n\n{NOTE_EN}\n\n"
    else:
        assert src_positions and src_positions[0][0] == 1, "章应以 H1 开头"
        pairs = list(zip(src_positions[1:], zh_levels))
        head = ""
    if len(pairs) != len(zh_levels):
        raise SystemExit(f"标题数不一致：src {[lv for lv, _ in src_positions]} vs zh {[lv for lv, _ in zh_h]}")
    out_lines = src.split("\n")
    consumed = set()
    # 从后往前替换层级，避免行号变动
    for (lv_src, line_no), lv_zh in reversed(pairs):
        text = re.sub(r"^#+\s*", "", out_lines[line_no])
        out_lines[line_no] = "#" * lv_zh + " " + text
        consumed.add(line_no)
        nxt = line_no + 1
        if nxt < len(out_lines) and re.match(r"^(=+|-+)\s*$", out_lines[nxt]) and nxt not in consumed:
            out_lines[nxt] = ""  # setext 下划线行（紧贴标题文字下一行的 = 或 -）
    if not extra_h1:
        # 在章标题 H1 后插入出处说明（位置对应中文页的译者声明），以及作者行（对应「作者：…」）
        first = src_positions[0][1]
        out_lines.insert(first + 1, "")
        out_lines.insert(first + 2, NOTE_EN)
        if author:
            out_lines.insert(first + 3, "")
            out_lines.insert(first + 4, "By " + author)
    return head + "\n".join(out_lines).strip("\n") + "\n"


def main():
    write = "--write" in sys.argv
    pids = sorted(f[:-3] for f in os.listdir(OUT) if re.fullmatch(r"ch\d+(a|b)?\.md", f))
    bad = 0
    for pid in pids:
        try:
            text, err = build(pid)
        except SystemExit as e:
            print(f"{pid}: ✗ {e}")
            bad += 1
            continue
        if err or text is None:
            print(f"{pid}: ✗ {err}")
            bad += 1
            continue
        if write:
            open(os.path.join(OUT, pid + ".en.md"), "w", encoding="utf8").write(text)
            print(f"{pid}: 写出 {len(text)} 字符")
        else:
            print(f"{pid}: ok {len(text)} 字符")
    if bad:
        print(f"{bad} 页未对齐")
        sys.exit(1)


if __name__ == "__main__":
    main()
