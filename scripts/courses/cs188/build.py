# -*- coding: utf-8 -*-
"""生成 content/courses/cs188/（UCB CS188，2026 春季学期）。

用法（仓库根目录）：
    python3 scripts/courses/cs188/fetch_notes.py   # 拉官方教科书（英文原文）
    python3 scripts/courses/cs188/build.py

产物：
- course.json（hiana-course@1；模块按官方 17 周课表排）
- tb-<章>-<节>.en.md：官方教科书英文原文（去掉 Jekyll frontmatter，图片改绝对链接），
  顶部加一段来源说明（引用块，与中文版顶部的免责声明一一对应）
- tb-<章>-<节>.md：中文译文（由翻译流程产出、直接提交在 content/courses/cs188/，
  本脚本只做存在性校验和结构对齐校验，并在顶部补免责声明引用块）
- guide / lec24-28 / projN 等自编页面：中英两个 .md 都由人工（翻译流程）提供

数据来源（不进仓库）：
- 官方课表 inst.eecs.berkeley.edu/~cs188/sp26/（schedule.py 里的表）
- 官方教科书 github.com/BerkeleyAI/textbook（CC BY-SA 4.0，缓存 .staging/cs188-textbook）
- 练手题 scripts/courses/cs188/practice/*.json（每个讲座一个文件，翻译流程产出）
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "../../.."))
sys.path.insert(0, HERE)
import schedule  # noqa: E402

OUT = os.path.join(ROOT, "content/courses/cs188")
CACHE = os.path.join(ROOT, ".staging/cs188-textbook")
TB_URL = "https://inst.eecs.berkeley.edu/~cs188/textbook"
SP26 = schedule.SP26

ZH_NOTE = ("> 本页是 UC Berkeley CS188 官方教科书《Introduction to Artificial Intelligence》"
           "（BerkeleyAI/textbook，CC BY-SA 4.0）对应章节的中文翻译，由海纳协会组织翻译，"
           "仅供本校内部非商业学习交流，版权归原课程组所有；翻译借助语言模型批量完成、经人工抽查，"
           "如有出入，一律以右侧英文原文为准。\n\n")
EN_NOTE = ("> This page is the official CS 188 course textbook (BerkeleyAI/textbook, CC BY-SA 4.0), "
           "reproduced verbatim as the English source paired with the Chinese translation in the pane "
           "above/below. © The CS 188 textbook authors; see the course site for the original.\n\n")


# ---------- Markdown 结构块（与 src/client/bilingual.ts 的拆分口径一致） ----------

FENCE_RE = re.compile(r"^ {0,3}(`{3,}|~{3,})")
HEADING_RE = re.compile(r"^ {0,3}(#{1,6})\s+")
HR_RE = re.compile(r"^ {0,3}(?:[-*_]\s*){3,}$")
LIST_RE = re.compile(r"^ {0,3}(?:[-*+]|\d+[.)])\s+")
TABLE_RE = re.compile(r"^ {0,3}\|.*\|")
MATH_RE = re.compile(r"^ {0,3}\$\$")


def split_blocks(md):
    """把 Markdown 拆成顶层块：kind ∈ heading/code/math/table/list/hr/paragraph。"""
    lines = md.replace("\r\n", "\n").split("\n")
    blocks, i, n = [], 0, len(lines)
    while i < n:
        line = lines[i]
        if not line.strip():
            i += 1
            continue
        if FENCE_RE.match(line):
            buf = [line]
            i += 1
            while i < n:
                buf.append(lines[i])
                if FENCE_RE.match(lines[i]) and i > 0 and len(buf) > 1:
                    i += 1
                    break
                i += 1
            blocks.append(("code", "\n".join(buf)))
            continue
        if MATH_RE.match(line):
            buf = [line]
            # 单行 $$…$$ 自成一块（与 bilingual.ts / cs61c / cs61b 的移植口径一致），
            # 否则会一路吞到下一个以 $$ 结尾的行，把正文和标题错算进公式块
            single = bool(re.match(r"^ {0,3}\$\$[\s\S]+\$\$[ \t]*$", line)) and len(line.strip()) > 2
            i += 1
            if not single:
                while i < n:
                    buf.append(lines[i])
                    if lines[i].rstrip().endswith("$$") and len(buf) > 1:
                        i += 1
                        break
                    i += 1
            blocks.append(("math", "\n".join(buf)))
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
        if TABLE_RE.match(line):
            buf = [line]
            i += 1
            while i < n and lines[i].strip() and lines[i].lstrip().startswith("|"):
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
                buf.append(cur)
                i += 1
            blocks.append(("list", "\n".join(buf)))
            continue
        buf = [line]
        i += 1
        while i < n:
            cur = lines[i]
            if (not cur.strip() or FENCE_RE.match(cur) or HEADING_RE.match(cur) or HR_RE.match(cur)
                    or MATH_RE.match(cur) or LIST_RE.match(cur) or TABLE_RE.match(cur)):
                break
            buf.append(cur)
            i += 1
        blocks.append(("paragraph", "\n".join(buf)))
    return blocks


def check_aligned(en, zh, page_id, errors):
    """中英两个 .md 的结构必须一一对应：标题层级、代码块、段落结构。"""
    strip_note = lambda t: re.sub(r"^>[^\n]*\n\n", "", t, count=1)
    eb, zb = split_blocks(strip_note(en)), split_blocks(strip_note(zh))
    eh = [(len(HEADING_RE.match(b).group(1)), b) for k, b in eb if k == "heading"]
    zh_ = [(len(HEADING_RE.match(b).group(1)), b) for k, b in zb if k == "heading"]
    if len(eh) != len(zh_):
        errors.append(f"{page_id}：标题数不一致（en {len(eh)} / zh {len(zh_)}）")
    else:
        for (ed, _), (zd, _) in zip(eh, zh_):
            if ed != zd:
                errors.append(f"{page_id}：标题层级不一致")
                break
    ec = [b for k, b in eb if k == "code"]
    zc = [b for k, b in zb if k == "code"]
    if len(ec) != len(zc):
        errors.append(f"{page_id}：代码块数不一致（en {len(ec)} / zh {len(zc)}）")
    for a, b in zip(ec, zc):
        if a.strip() != b.strip():
            errors.append(f"{page_id}：代码块内容被改动")
            break
    em = [b for k, b in eb if k == "math"]
    zm = [b for k, b in zb if k == "math"]
    if len(em) != len(zm):
        errors.append(f"{page_id}：独立公式块数不一致（en {len(em)} / zh {len(zm)}）")
    for a, b in zip(em, zm):
        if a.strip() != b.strip():
            errors.append(f"{page_id}：公式被改动")
            break
    # 段落与列表数量（数学、表格并入段落计数，列表单独数）
    ep = [b for k, b in eb if k == "paragraph"]
    zp = [b for k, b in zb if k == "paragraph"]
    if len(ep) != len(zp):
        errors.append(f"{page_id}：段落数不一致（en {len(ep)} / zh {len(zp)}）")
    eli = [b for k, b in eb if k == "list"]
    zli = [b for k, b in zb if k == "list"]
    if len(eli) != len(zli):
        errors.append(f"{page_id}：列表块数不一致（en {len(eli)} / zh {len(zli)}）")
    elif any(len(a.split("\n")) != len(b.split("\n")) for a, b in zip(eli, zli)):
        errors.append(f"{page_id}：某个列表的条目数不一致")
    return len(eb)


# ---------- 教科书原文 ----------

def clean_en(src):
    """官方教科书 md → 站内 .en.md：去 frontmatter，图片与站内链接改绝对地址。"""
    t = re.sub(r"^---\n[\s\S]*?\n---\n", "", src.strip(), count=1)
    t = t.replace("{{ site.baseurl }}", TB_URL)
    t = re.sub(r"\]\((?!http|#|/)([^)]+)\)", lambda m: f"]({TB_URL}/{m.group(1)})", t)
    # 「$$公式$$ -- 行尾说明」会让分块器把后续行全吞进公式块（行尾不是 $$）：
    # 把说明拆成下一行，公式恢复为单行公式块（tb-6-5 的 Guaranteed 标注）
    t = re.sub(r"^(\$\$[^\n]*\$\$)[ \t]*--[ \t]*(\S[^\n]*)$", r"\1\n\2", t, flags=re.M)
    return t.strip() + "\n"


# ---------- 练手题 ----------

def load_practice():
    """scripts/courses/cs188/practice/<条目 id>.json → {条目 id: [题目]}。"""
    out = {}
    d = os.path.join(HERE, "practice")
    if not os.path.isdir(d):
        return out
    for f in sorted(os.listdir(d)):
        if not f.endswith(".json"):
            continue
        data = json.load(open(os.path.join(d, f), encoding="utf8"))
        for item_id, qs in data.items():
            out.setdefault(item_id, []).extend(qs)
    return out


# ---------- 组装 ----------

def lecture_item(lec, practice):
    links = [schedule.slides(lec["n"])]
    for path, label in lec["readings"]:
        links.append({"kind": "textbook", "label": label, "url": f"{schedule.TB}/{path}.html"})
    it = {
        "id": lec["id"], "kind": "lecture", "title": lec["title"], "periods": lec["periods"],
        "pages": [{"id": pid, "title": title} for pid, title in lec["pages"]],
        "videos": lec["videos"], "links": links,
        "practice": practice.get(lec["id"], []),
    }
    if lec.get("optional"):
        it["optional"] = True
    return it


def project_item(p, practice):
    links = [{"kind": "assignments", "label": "官方项目页（英文）", "url": p["url"]}]
    if p["oj"]:
        zip_map = {"proj1-search": "search", "proj2-multiagent": "multiagent",
                   "proj3-rl": "reinforcement", "proj4-tracking": "tracking"}
        links.append({"kind": "assignments", "label": "官方起始代码 zip",
                      "url": f"{SP26}/assets/projects/{zip_map[p['oj']]}.zip"})
    it = {
        "id": p["id"], "kind": "project", "title": p["title"], "periods": 10,
        "pages": [{"id": p["id"], "title": "要做什么"}],
        "videos": [], "links": links, "practice": [],
    }
    if p.get("optional"):
        it["optional"] = True
    return it


def build():
    errors = []
    os.makedirs(OUT, exist_ok=True)
    practice = load_practice()

    # 1. 教科书英文原文 → .en.md，并校验中文译文
    used = set()
    for lec in schedule.LECTURES:
        for pid, _ in lec["pages"]:
            if not pid.startswith("tb-"):
                continue
            m = re.match(r"tb-(\d+)-(\d+)$", pid)
            ch, sec = int(m.group(1)), int(m.group(2))
            src_path = None
            for (d, f), title in schedule.SECTION_TITLES.items():
                if schedule.CHAPTERS[d] != ch:
                    continue
                mm = re.match(rf"{ch}\.(\d+) ", title)
                if mm and int(mm.group(1)) == sec:
                    src_path = (d, f, title)
            if not src_path:
                errors.append(f"{pid}：schedule 里找不到对应的教科书章节")
                continue
            used.add((src_path[0], src_path[1]))
            en_src = os.path.join(CACHE, src_path[0], src_path[1] + ".md")
            if not os.path.exists(en_src):
                errors.append(f"{pid}：缓存里没有 {src_path[0]}/{src_path[1]}.md（先跑 fetch_notes.py）")
                continue
            body = clean_en(open(en_src, encoding="utf8").read())
            open(os.path.join(OUT, pid + ".en.md"), "w", encoding="utf8").write(EN_NOTE + body)
            zh_path = os.path.join(OUT, pid + ".md")
            if not os.path.exists(zh_path):
                errors.append(f"{pid}：缺少中文译文 {pid}.md")
                continue
            zh_body = re.sub(r"^>[^\n]*\n\n", "", open(zh_path, encoding="utf8").read(), count=1)
            open(zh_path, "w", encoding="utf8").write(ZH_NOTE + zh_body.strip() + "\n")
            check_aligned(EN_NOTE + body, ZH_NOTE + zh_body, pid, errors)

    # 2. 自编页面（guide、lec24-28、projN、disc01-11）必须有中英两个文件
    authored = ["guide", "lec24", "lec25", "lec26", "lec27", "lec28",
                "proj0", "proj1-search", "proj2-multiagent", "proj3-rl", "proj4-tracking", "proj5"] \
        + [f"disc{n:02d}" for _, n, _t in schedule.DISCUSSIONS]
    for pid in authored:
        for suffix in (".md", ".en.md"):
            if not os.path.exists(os.path.join(OUT, pid + suffix)):
                errors.append(f"{pid}：缺少自编页面 {pid}{suffix}")
        if os.path.exists(os.path.join(OUT, pid + ".md")) and os.path.exists(os.path.join(OUT, pid + ".en.md")):
            check_aligned(open(os.path.join(OUT, pid + ".en.md"), encoding="utf8").read(),
                          open(os.path.join(OUT, pid + ".md"), encoding="utf8").read(), pid, errors)

    # 3. 组装 course.json
    old = json.load(open(os.path.join(OUT, "course.json"), encoding="utf8"))
    modules = [{
        "id": "start", "title": "开始之前",
        "items": [{
            "id": "guide", "kind": "reading", "title": "开始之前：这门课怎么学", "periods": 1,
            "pages": [{"id": "guide", "title": "学习指南"}], "videos": [], "links": [
                {"kind": "website", "label": "课程网站 · 2026 春季（站内内容按这一学期整理）", "url": SP26},
                {"kind": "textbook", "label": "官方教科书（英文，CC BY-SA 4.0）", "url": schedule.TB},
                {"kind": "video", "label": "官方 YouTube 播放列表（2026 春季）",
                 "url": "https://www.youtube.com/playlist?list=PLp8QV47qJEg5tSxKiwcZt4LVwN_ek2Kxy"},
                {"kind": "other", "label": "官方往年考试与解答存档", "url": f"{SP26}/resources/"},
            ], "practice": [],
        }],
    }]
    proj_by_week = {}
    for p in schedule.PROJECTS:
        proj_by_week.setdefault(p["week"], []).append(project_item(p, practice))
    disc_by_week = {}
    for w, n, topic in schedule.DISCUSSIONS:
        disc_by_week.setdefault(w, []).append({
            "id": f"disc{n:02d}", "kind": "section", "title": f"讨论课 {n}：{topic}", "periods": 2,
            "pages": [{"id": f"disc{n:02d}", "title": "要做什么"}],
            "videos": [{"kind": "video", "label": "官方讨论课视频（YouTube）",
                        "url": f"https://www.youtube.com/playlist?list={schedule.DISC_VIDEOS[n]}"}],
            "links": schedule.disc_links(n, topic), "practice": [],
        })
    # 讲座按官方课表归周（第 21–22 讲合并成一个条目，见 schedule.py）
    MANUAL_WEEK = {"lec01": 1, "lec02": 1, "lec03": 2, "lec04": 2, "lec05": 3, "lec06": 3, "lec07": 4,
                   "lec08": 4, "lec09": 5, "lec10": 5, "lec11": 6, "lec12": 6, "lec13": 7, "lec14": 7,
                   "lec15": 8, "lec16": 8, "lec17": 9, "lec18": 9, "lec19": 11, "lec20": 11,
                   "lec21-22": 12, "lec23": 13, "lec24": 14, "lec25": 14, "lec26": 15, "lec27": 15,
                   "lec28": 15}
    lec_by_week = {}
    for lec in schedule.LECTURES:
        lec_by_week.setdefault(MANUAL_WEEK[lec["id"]], []).append(lecture_item(lec, practice))

    for wk in sorted(schedule.WEEKS):
        items = lec_by_week.get(wk, []) + disc_by_week.get(wk, []) + proj_by_week.get(wk, [])
        if wk == 17:
            items.append({"id": "exam-final", "kind": "exam", "title": "结课测验（改编自 2026 春季期末考试）",
                          "periods": 3, "pages": [], "videos": [], "links": [
                              {"kind": "other", "label": "官方往年期末考试与解答存档",
                               "url": f"{SP26}/resources/"}], "practice": []})
        modules.append({"id": f"week-{wk}", "title": schedule.WEEKS[wk], "items": items})

    course = {
        "format": "hiana-course@1",
        "slug": "cs188",
        "title": "CS188：人工智能导论（Introduction to Artificial Intelligence）",
        "titleEn": "Introduction to Artificial Intelligence",
        "category": old.get("category", "人工智能"),
        "provider": "UC Berkeley",
        "instructors": ["Dan Klein", "Stuart Russell"],
        "language": "Python",
        "prerequisites": "CS70 或等价的离散数学与概率基础；能熟练用 Python 写程序",
        "difficulty": 3,
        "hours": "约 100 小时",
        "summary": old.get("summary", ""),
        "tags": old.get("tags", []),
        "license": ("讲义正文译自 UC Berkeley CS188 官方教科书 BerkeleyAI/textbook（© 原作者，CC BY-SA 4.0），"
                    "中文翻译由海纳协会借助语言模型批量完成（非官方翻译，仅供校内非商业学习交流）；"
                    "幻灯片、视频、讨论课与项目材料 © UC Berkeley CS188 课程组，仅供学习交流；"
                    "考核题改编自官方往年考试；其余文字 © 海纳协会"),
        "intro": old.get("intro", {}),
        "links": [
            {"kind": "website", "label": "网站 · 2026 春季（站内内容按这一学期整理）", "url": SP26},
            {"kind": "textbook", "label": "官方教科书（英文）", "url": schedule.TB},
            {"kind": "textbook", "label": "官方教科书源码（GitHub）", "url": "https://github.com/BerkeleyAI/textbook"},
            {"kind": "video", "label": "官方课程播放列表（YouTube）",
             "url": "https://www.youtube.com/playlist?list=PLp8QV47qJEg5tSxKiwcZt4LVwN_ek2Kxy"},
            {"kind": "video", "label": "哔哩哔哩：中英字幕（2024 春季全套）",
             "url": "https://www.bilibili.com/video/BV1F1qpYwEgy/"},
            {"kind": "other", "label": "官方往年考试与解答存档", "url": f"{SP26}/resources/"},
        ],
        "modules": modules,
    }
    if isinstance(course["intro"], dict):
        course["intro"].setdefault("officialSource", {"kind": "website", "label": "inst.eecs.berkeley.edu", "url": SP26})

    if errors:
        print("结构校验没过：", file=sys.stderr)
        for e in errors:
            print("  -", e, file=sys.stderr)
        sys.exit(1)

    with open(os.path.join(OUT, "course.json"), "w", encoding="utf8") as f:
        json.dump(course, f, ensure_ascii=False, indent=1)
    n_items = sum(len(m["items"]) for m in modules)
    n_pages = sum(len(it["pages"]) for m in modules for it in m["items"])
    print(f"course.json：{len(modules)} 个模块、{n_items} 个条目、{n_pages} 个页面")
    # 清点双语文件
    md = [f for f in os.listdir(OUT) if f.endswith(".md") and not f.endswith(".en.md")]
    missing = [f[:-3] for f in md if not os.path.exists(os.path.join(OUT, f[:-3] + ".en.md"))]
    if missing:
        print("注意：这些页面缺英文对照：", ", ".join(sorted(missing)))


if __name__ == "__main__":
    build()
