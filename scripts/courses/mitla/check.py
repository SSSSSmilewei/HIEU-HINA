"""mitla 全量内容质检：72 篇双语页对齐、公式完整性、练手题、条目与视频审计。

用法（仓库根目录）：python3 scripts/courses/mitla/check.py
对照 src/client/bilingual.ts 的 splitMdBlocks / alignBilingualBlocks 逻辑，
用 Python 移植同样的分块规则，检查：
1. course.json 的每个页面：中文 .md 存在、免责声明、英文 .en.md 存在；
2. 每对中英文：标题层级序列、独立公式块数、<details> 数、逐小节块数对齐；
3. 公式完整性：未闭合的 $ / $$、公式里的中文残留（.en.md）、裸 Unicode 数学括号、
   \\begin/\\end 配对、空段落、中日文标点混用等；
4. 221 道练手题：字段齐全、选项下标合法、题面公式完整；
5. 41 个条目：每个讲座有哔哩哔哩分集（p=1..35 各一次）、官方源、OCW 链接，
   「课程概览」讲无视频但必须标记 optional。
"""
import json
import os
import re
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../.."))
OUT = os.path.join(ROOT, "content/courses/mitla")
course = json.load(open(os.path.join(OUT, "course.json"), encoding="utf8"))

FENCE_RE = re.compile(r"^ {0,3}(`{3,}|~{3,})")
HEADING_RE = re.compile(r"^ {0,3}(#{1,6})\s+")
HR_RE = re.compile(r"^ {0,3}(?:[-*_]\s*){3,}$")
LIST_RE = re.compile(r"^ {0,3}(?:[-*+]|\d+[.)])\s+")
TABLE_RE = re.compile(r"^ {0,3}\|.*\|")


def split_md_blocks(md):
    """src/client/bilingual.ts splitMdBlocks 的移植：返回 [(kind, depth, text)]。"""
    lines = md.replace("\r\n?", "\n").split("\n") if False else md.replace("\r\n", "\n").replace("\r", "\n").split("\n")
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


def math_segments(md):
    """去掉 $$ 块后剩下的行内公式片段，用于检查 $ 配对。"""
    md = re.sub(r"\$\$[\s\S]*?\$\$", " ", md)
    md = re.sub(r"```[\s\S]*?```", " ", md)
    return md


def scan_formulas(name, md, is_en, problems):
    # $$ 配对
    if md.count("$$") % 2 != 0:
        problems.append(f"{name}: $$ 数量为奇数（{md.count('$$')}），有未闭合的独立公式")
    # 行内 $ 配对（去掉转义 \$、代码块、$$ 后）
    seg = math_segments(md).replace("\\$", "")
    if seg.count("$") % 2 != 0:
        problems.append(f"{name}: 行内 $ 未配对（{seg.count('$')} 个）")
    # \begin/\end 配对
    begins = re.findall(r"\\begin\{(\w+\*?)\}", md)
    ends = re.findall(r"\\end\{(\w+\*?)\}", md)
    if sorted(begins) != sorted(ends):
        problems.append(f"{name}: \\begin/\\end 不配对（{sorted(begins)} vs {sorted(ends)}）")
    # 英文页里残留的中文（\text{中文} 或段落里整句中文）
    if is_en:
        for bad in re.findall(r"\\text\{[^}]*[\u4e00-\u9fff][^}]*\}", md):
            problems.append(f"{name}: 英文页公式里残留中文 {bad!r}")
        for para in re.split(r"\n\s*\n", md):
            if len(para) > 60 and len(re.findall(r"[\u4e00-\u9fff]", para)) > len(para) * 0.3:
                problems.append(f"{name}: 英文页疑似整段中文 {para[:60]!r}")
    # 裸 Unicode 数学括号（pdftotext 乱码残留）
    if re.search(r"[⎡⎣⎢⎤⎦⎥⎨⎬\uf0b1\uf0b2\uf0b3]", md):
        problems.append(f"{name}: 残留裸 Unicode 数学括号")
    # 空段落（连续两行以上只含空白字符的段落）与空 details
    for m in re.finditer(r"<details[^>]*>\s*<summary[^>]*>\s*</summary>\s*</details>", md):
        problems.append(f"{name}: 空的 <details> 块")
    if re.search(r"\n{4,}", md):
        problems.append(f"{name}: 连续 3 个以上空行")
    # 中文正文里夹半角标点（错别字粗查）
    if not is_en:
        for m in re.finditer(r"[\u4e00-\u9fff]([,;:!?])(?![\d\w])[\u4e00-\u9fff]", md):
            s = max(0, m.start() - 10)
            problems.append(f"{name}: 中文之间夹半角标点 …{md[s:m.end() + 10]}…")


def scan_head(name, md, problems, want_h1):
    h1 = re.search(r"^# (.+)$", md, re.M)
    if not h1:
        problems.append(f"{name}: 缺少 H1 标题")
        return
    if want_h1 and h1.group(1).strip() != want_h1:
        problems.append(f"{name}: H1 应为 {want_h1!r}，实际是 {h1.group(1).strip()!r}")


problems = []
warn = []

# ---------- 1. 页面清单 ----------
pages = {}
for mod in course["modules"]:
    for it in mod["items"]:
        for p in it.get("pages", []):
            pages[p["id"]] = it
print(f"course.json 页面数: {len(pages)}")

EN_TITLES = {
    "ses1.1": "The Geometry of Linear Equations", "ses1.2": "Elimination with Matrices",
    "ses1.3": "Multiplication and Inverse Matrices", "ses1.4": "Factorization into A = LU",
    "ses1.5": "Transposes, Permutations, Vector Spaces", "ses1.6": "Column Space and Nullspace",
    "ses1.7": "Solving Ax = 0: Pivot Variables, Special Solutions", "ses1.8": "Solving Ax = b: Row Reduced Form R",
    "ses1.9": "Independence, Basis and Dimension", "ses1.10": "The Four Fundamental Subspaces",
    "ses1.11": "Matrix Spaces; Rank 1; Small World Graphs", "ses1.12": "Graphs, Networks, Incidence Matrices",
    "ses1.13": "An Overview of Key Ideas", "ses1.14": "Exam 1 Review",
    "ses2.1": "Orthogonal Vectors and Subspaces", "ses2.2": "Projections onto Subspaces",
    "ses2.3": "Projection Matrices and Least Squares", "ses2.4": "Orthogonal Matrices and Gram-Schmidt",
    "ses2.5": "Properties of Determinants", "ses2.6": "Determinant Formulas and Cofactors",
    "ses2.7": "Cramer's Rule, Inverse Matrix and Volume", "ses2.8": "Eigenvalues and Eigenvectors",
    "ses2.9": "Diagonalization and Powers of A", "ses2.10": "Differential Equations and exp(At)",
    "ses2.11": "Markov Matrices; Fourier Series", "ses2.12": "Exam 2 Review",
    "ses3.1": "Symmetric Matrices and Positive Definiteness", "ses3.2": "Complex Matrices; Fast Fourier Transform (FFT)",
    "ses3.3": "Positive Definite Matrices and Minima", "ses3.4": "Similar Matrices and Jordan Form",
    "ses3.5": "Singular Value Decomposition", "ses3.6": "Linear Transformations and their Matrices",
    "ses3.7": "Change of Basis; Image Compression", "ses3.8": "Left and Right Inverses; Pseudoinverse",
    "ses3.9": "Exam 3 Review", "finalrev": "Final Course Review",
}


def key_of(pid):
    body = pid.rsplit("-", 1)[0]
    return body.replace("final-review", "finalrev")


def want_h1(pid):
    if pid == "guide":
        return "Before You Begin: How to Take This Course"
    key = key_of(pid)
    title = EN_TITLES.get(key)
    if not title:
        return None
    if pid.endswith("-problems"):
        if key in ("ex1", "ex2", "ex3"):
            return f"Exam {key[-1]}: Problems and Solutions"
        if key == "final_ex":
            return "Final Exam: Problems and Solutions"
        return f"Exercises: {title}"
    return title


align_stats = {"pairs": 0, "perfect": 0, "shared_math": 0, "total_math": 0}
for pid in pages:
    zh_path = os.path.join(OUT, pid + ".md")
    en_path = os.path.join(OUT, pid + ".en.md")
    if not os.path.exists(zh_path):
        problems.append(f"{pid}: 缺少中文 .md")
        continue
    zh = open(zh_path, encoding="utf8").read()
    scan_formulas(pid + ".md", zh, False, problems)
    h1 = re.search(r"^# (.+)$", zh, re.M)
    if pid != "guide" and "本页是 MIT 开放式课程" not in zh:
        problems.append(f"{pid}.md: 缺少标准免责声明")
    if not os.path.exists(en_path):
        problems.append(f"{pid}: 缺少英文 .en.md")
        continue
    en = open(en_path, encoding="utf8").read()
    scan_formulas(pid + ".en.md", en, True, problems)
    scan_head(pid + ".en.md", en, problems, want_h1(pid))
    if "original English" not in en and "unofficial" not in en:
        problems.append(f"{pid}.en.md: 缺少英文页免责声明")

    # ---------- 2. 结构对齐 ----------
    zb = split_md_blocks(zh)
    eb = split_md_blocks(en)
    zh_heads = [(b[0], b[1]) for b in zb if b[0] == "heading"]
    en_heads = [(b[0], b[1]) for b in eb if b[0] == "heading"]
    if zh_heads != en_heads:
        problems.append(f"{pid}: 标题层级序列不一致 zh={zh_heads} en={en_heads}")
    zh_math = [b for b in zb if b[0] == "math"]
    en_math = [b for b in eb if b[0] == "math"]
    align_stats["total_math"] += len(zh_math)
    if len(zh_math) != len(en_math):
        problems.append(f"{pid}: 独立公式块数不一致 zh={len(zh_math)} en={len(en_math)}")
    zh_det = sum(1 for b in zb if b[0] == "details")
    en_det = sum(1 for b in eb if b[0] == "details")
    if zh_det != en_det:
        problems.append(f"{pid}: <details> 数不一致 zh={zh_det} en={en_det}")
    zh_code = sum(1 for b in zb if b[0] == "code")
    en_code = sum(1 for b in eb if b[0] == "code")
    if zh_code != en_code:
        problems.append(f"{pid}: 代码块数不一致 zh={zh_code} en={en_code}")
    # 数学块逐字共享率（公式应从中文页复制）
    en_set = [re.sub(r"\s+", " ", b[2].strip()) for b in en_math]
    for b in zh_math:
        if re.sub(r"\s+", " ", b[2].strip()) in en_set:
            align_stats["shared_math"] += 1
    # 逐小节块数差（标题锚点切分后每段 paragraph 数差 ≤ 2）
    def sections(blocks):
        secs, cur = [], []
        for b in blocks:
            if b[0] == "heading" and b[1] == 2:
                if cur:
                    secs.append(cur)
                cur = [b]
            else:
                cur.append(b)
        if cur:
            secs.append(cur)
        return secs

    zsecs, esecs = sections(zb), sections(eb)
    if len(zsecs) == len(esecs):
        for zi, sec in enumerate(zsecs):
            if zi >= len(esecs):
                break
            dz = sum(1 for b in sec if b[0] == "paragraph")
            de = sum(1 for b in esecs[zi] if b[0] == "paragraph")
            if abs(dz - de) > 2:
                problems.append(f"{pid}: 第 {zi + 1} 节段落数差过大 zh={dz} en={de}")
    align_stats["pairs"] += 1
    if not any(p.startswith(pid + ":") or p.startswith(pid + ".") for p in problems):
        align_stats["perfect"] += 1

# ---------- 3. 练手题 ----------
n_pr = 0
for mod in course["modules"]:
    for it in mod["items"]:
        for q in it.get("practice", []):
            n_pr += 1
            name = f"练手题 {it['id']}/{q.get('id')}"
            if not q.get("prompt"):
                problems.append(f"{name}: 缺题面")
            scan_formulas(name, q.get("prompt", ""), False, problems)
            if q.get("explain"):
                scan_formulas(name + " 解析", q["explain"], False, problems)
            if q["type"] == "choice":
                ans = q.get("answer")
                multi = isinstance(ans, list)
                ok_ans = (not multi and isinstance(ans, int) and 0 <= ans < len(q["options"])) or \
                         (multi and all(isinstance(a, int) and 0 <= a < len(q["options"]) for a in ans) and ans)
                if not ok_ans:
                    problems.append(f"{name}: 选择题答案下标非法 answer={ans}")
                if len(q["options"]) < 2:
                    problems.append(f"{name}: 选项少于 2 个")
            elif q["type"] == "text":
                if not q.get("answer"):
                    problems.append(f"{name}: 填空题缺 answer")
            if q.get("title") and re.search(r"[\u4e00-\u9fff]", q["title"]) is None and re.search(r"[a-zA-Z]", q["title"]):
                warn.append(f"{name}: 标题是英文（可能是残留） {q['title']!r}")
print(f"练手题总数: {n_pr}")

# ---------- 4. 条目与视频 ----------
n_items = 0
bili_ps = []
for mod in course["modules"]:
    for it in mod["items"]:
        n_items += 1
        name = f"条目 {it['id']}"
        vids = [v for v in it.get("videos", []) if v["kind"] == "video"]
        if it["kind"] == "lecture" and it["id"] != "ses1-13":
            if not any("bilibili.com" in v["url"] for v in vids):
                problems.append(f"{name}: 讲座没有哔哩哔哩视频源")
        if it["id"] == "ses1-13":
            # 「核心概念概览」是 OCW 学者版新增的一讲：只有官方 YouTube 录像，无 2005 年课堂录像
            if any("bilibili.com" in v["url"] for v in vids):
                problems.append(f"{name}: 课程概览讲不应有哔哩哔哩分集")
            if not it.get("optional"):
                problems.append(f"{name}: 无哔哩哔哩源的讲座未标记 optional")
        for v in vids:
            m = re.search(r"bilibili\.com/video/BV\w+/\?p=(\d+)", v["url"])
            if m:
                bili_ps.append((int(m.group(1)), it["id"]))
            if v["url"].startswith("https://www.youtube.com/watch?v="):
                if not re.fullmatch(r"https://www\.youtube\.com/watch\?v=[\w-]{6,15}", v["url"]):
                    problems.append(f"{name}: YouTube 链接格式异常 {v['url']}")
        for v in it.get("videos", []) + it.get("links", []):
            if " " in v["url"]:
                problems.append(f"{name}: 链接里有空格 {v['url']}")
        if not any(l["kind"] == "website" and "ocw.mit.edu" in l["url"] for l in it.get("links", [])):
            problems.append(f"{name}: 缺 OCW 本讲页面链接")
        if it["kind"] == "exam" and not any(p["id"].endswith("-problems") for p in it.get("pages", [])):
            problems.append(f"{name}: 考试条目缺试卷页")
sorted_ps = sorted(p for p, _ in bili_ps)
if sorted_ps != list(range(1, 36)):
    problems.append(f"哔哩哔哩分集号不是 1..35 各一次: {sorted_ps}")
print(f"条目数: {n_items}；哔哩哔哩分集: {len(bili_ps)} 个（应为 35）")

# ---------- 5. 学习指南 ----------
guide = open(os.path.join(OUT, "guide.md"), encoding="utf8").read()
for kw, desc in [("2011", "学期信息"), ("学习顺序", "学习顺序"), ("考核", "考核办法"), ("外链", "外链替代")]:
    if kw not in guide:
        problems.append(f"guide.md: 缺少{desc}")
if "非官方" not in guide:
    problems.append("guide.md: 缺少非官方翻译声明")

# ---------- 汇总 ----------
print(f"\n双语对: {align_stats['pairs']}；其中全部检查通过: {align_stats['perfect']}")
print(f"公式共享率（英文页公式与中文逐字一致）: {align_stats['shared_math']}/{align_stats['total_math']}")
if warn:
    print(f"\n提示（不算错误）{len(warn)} 条:")
    for w in warn[:20]:
        print("  -", w)
if problems:
    print(f"\n发现 {len(problems)} 个问题:")
    for p in problems:
        print("  ✗", p)
    sys.exit(1)
print("\n全部检查通过 ✔")
