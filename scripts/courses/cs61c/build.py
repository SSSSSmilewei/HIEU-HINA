"""生成 content/courses/cs61c/（UC Berkeley CS61C，2026 年秋季学期课表）。

用法（在仓库根目录）：
    curl -sL -A 'Mozilla/5.0' https://cs61c.org/fa26/ -o .staging/course-cache/cs61c/fa26-index.html
    python3 scripts/courses/cs61c/fetch_notes.py
    python3 scripts/courses/cs61c/build.py

数据来源（缓存在 .staging/course-cache/cs61c/，不进仓库）：
- 课表：官网首页（schedule.py 解析）。
- 讲义正文：官方课程笔记 61c-teach/course-notes（notes.py 把 MyST 转成站内
  Markdown，按官方 toc 顺序拼成每讲一页；CC BY-NC-ND 4.0，原文照录不改写）。
- 讲座录像：B 站 fa20/su20 全套（videos.py 的映射表；fa26 的官方录像在
  Askademia，国内打不开，不挂）。
- 练手题：practice.py（官方改编 origin: official）。旧版（第一版，2026-11-17
  被负责人判不合格）的自编理解检查题 origin: review，保留在 course.json 里，
  由本脚本按条目搬过来；practice.py 里同一 id 的题目优先。

旧版条目的 id、标题、学时、optional 标记全部保留（学员的进度记录挂在条目 id 上）。
"""

import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "../../.."))
OUT = os.path.join(ROOT, "content/courses/cs61c")
CACHE = os.path.join(ROOT, ".staging/course-cache/cs61c")
SITE = "https://cs61c.org/fa26"

sys.path.insert(0, HERE)
import notes  # noqa: E402
from schedule import parse  # noqa: E402
from videos import FA20_BVID, FA20_TITLE, SU20_BVID, SU20_TITLE, bilibili  # noqa: E402

# 讲座号 → 官方笔记的阅读清单（61c-teach/course-notes 里的 content/ 路径，官方 toc 顺序；
# 没有官方笔记的讲座保留第一版的中文要点页）
NOTES = {
    2: ["number-rep/index", "number-rep/binary-decimal-hex", "number-rep/integer-representations", "number-rep/summary"],
    3: ["c-basics/index", "c-basics/compile-vs-interpret", "c-basics/c-vs-java", "c-basics/c-variables", "c-basics/c-syntax", "c-basics/summary"],
    4: ["c-pointers-arrays-strings/index", "c-pointers-arrays-strings/pointers", "c-pointers-arrays-strings/arrays", "c-pointers-arrays-strings/strings", "c-pointers-arrays-strings/summary"],
    5: ["c-memory-management/index", "c-memory-management/stack", "c-memory-management/heap", "c-memory-management/heap-allocator", "c-memory-management/summary"],
    6: ["c-odds-and-ends/index", "c-odds-and-ends/endianness", "c-odds-and-ends/ll-add-front", "c-odds-and-ends/ll-full", "c-odds-and-ends/summary"],
    7: ["c-generics/index", "c-generics/generics", "c-generics/fn-ptr", "c-generics/summary", "misc/iec-prefixes"],
    8: ["floating-point/index", "floating-point/fp-floating-point", "floating-point/fp-examples", "floating-point/fp-special-numbers", "floating-point/fp-discussion", "floating-point/summary"],
    9: ["rv-intro/index", "rv-intro/elements", "rv-intro/rv-isa", "rv-intro/rv-arithmetic", "rv-intro/rv-bitwise", "rv-intro/summary"],
    10: ["rv-data-transfer/index", "rv-data-transfer/rv-load-store", "rv-data-transfer/examples", "rv-data-transfer/example-sp", "rv-data-transfer/summary"],
    11: ["rv-decision-making/index", "rv-decision-making/branches", "rv-decision-making/loops", "rv-decision-making/summary"],
    12: ["rv-procs/index", "rv-procs/rv-jumps-stack", "rv-procs/rv-calling-conv", "rv-procs/examples", "rv-procs/summary"],
    13: ["rv-isa-formats-i/index", "rv-isa-formats-i/r-type", "rv-isa-formats-i/i-type", "rv-isa-formats-i/s-type", "rv-isa-formats-i/summary"],
    14: ["rv-isa-formats-ii/index", "rv-isa-formats-ii/b-type", "rv-isa-formats-ii/j-type", "rv-isa-formats-ii/u-type", "rv-isa-formats-ii/summary"],
    15: ["call/index", "call/assembler-object-file", "call/linker-resolve-references", "call/example", "call/interpret-translate", "call/summary"],
    16: ["sds-intro/index", "sds-intro/transistors", "sds-intro/summary"],
    17: ["sds-combinational-logic/index", "sds-combinational-logic/boolean-algebra", "sds-combinational-logic/cl-design", "sds-combinational-logic/summary"],
    18: ["sds-state/index", "sds-state/register", "sds-state/timing-synchronous-system", "sds-state/fsm", "sds-state/pipelining", "sds-state/summary"],
    19: ["sds-blocks/index", "sds-blocks/adder-subtractor", "sds-blocks/alu", "sds-blocks/summary"],
    20: ["datapath/index", "datapath/elements", "datapath/r-type", "datapath/i-type"],
    21: ["datapath/load-store", "datapath/b-type", "datapath/jump", "datapath/u-type"],
    22: ["datapath/control", "datapath/instruction-timing", "datapath/special-regs", "datapath/summary"],
    23: ["pipeline/index", "pipeline/laundry", "pipeline/five-stage-pipeline", "pipeline/iron-law-cpi", "pipeline/superscalar", "pipeline/energy", "pipeline/summary"],
    24: ["pipeline-hazards/index", "pipeline-hazards/structural-hazards", "pipeline-hazards/data-hazards"],
    25: ["pipeline-hazards/control-hazards", "pipeline-hazards/summary"],
    26: ["caches-intro/index", "caches-intro/memory-hierarchy", "caches-intro/amat", "caches-intro/summary"],
    27: ["caches-ii/index", "caches-ii/fully-associative", "caches-ii/direct-mapped", "caches-ii/set-associative", "caches-ii/summary"],
    28: ["caches-iii/index", "caches-iii/optimizations"],
    29: ["caches-iii/blocking", "caches-iii/summary"],
    30: ["parallel-performance/index", "parallel-performance/optimization-gcc", "parallel-performance/dgemm", "parallel-performance/dgemm-sisd", "parallel-performance/summary"],
    31: ["parallel-dlp/index", "parallel-dlp/simd", "parallel-dlp/dgemm-simd", "parallel-dlp/intrinsics", "parallel-dlp/summary"],
    32: ["parallel-tlp/index", "parallel-tlp/threads", "parallel-tlp/openmp", "parallel-tlp/dgemm-mimd", "parallel-tlp/openmp-examples"],
    33: ["parallel-tlp/data-race", "parallel-tlp/cache-coherence", "parallel-tlp/locks-amos"],
    34: ["parallel-tlp/summary"],
    36: ["vm/index", "vm/address-translation", "vm/memory-manager"],
    37: ["vm/page-table", "vm/tlb", "vm/memory-hierarchy-full", "vm/summary"],
}

# fa26 课表里的考试 → 旧版条目 id（重考并进同一条）
EXAMS = {"exam00": "exam-quest", "exam01": "exam-quest", "exam02": "exam-mt1", "exam03": "exam-mt1",
         "exam04": "exam-mt2", "exam05": "exam-mt2", "exam06": "exam-final"}

NOTES_HEADER = (
    "> 本页是 UC Berkeley CS61C 官方课程笔记（Course Notes，61c-teach/course-notes）的英文原文，"
    "由生成脚本按官方目录顺序汇编，未作任何改写。© CS61C 课程组（Lisa Yan 等），"
    "CC BY-NC-ND 4.0（署名—非商业性使用—禁止演绎）；原文见 notes.cs61c.org，本条目链接里有对应入口。"
    "小节里的官方练习（Exercises）和官方解答（折叠）保留在原文中，先自己做一遍再展开对照。\n"
)


def L(kind, label, url):
    return {"kind": kind, "label": label[:90], "url": url}


def load_old():
    old = json.load(open(os.path.join(OUT, "course.json"), encoding="utf8"))
    items = {it["id"]: it for m in old["modules"] for it in m["items"]}
    modules = {m["id"]: m["title"] for m in old["modules"]}
    bodies = {}
    for f in os.listdir(OUT):
        if f.endswith(".md"):
            bodies[f[:-3]] = open(os.path.join(OUT, f), encoding="utf8").read()
    return old, items, modules, bodies


def lecture_videos(n):
    from videos import VIDEOS
    fa20, su20 = VIDEOS.get(n, (None, None))
    out = []
    if fa20:
        out.append(L("video", f"讲座录像 · {FA20_TITLE}", bilibili(FA20_BVID, fa20)))
    if su20:
        out.append(L("video", f"讲座录像 · {SU20_TITLE}", bilibili(SU20_BVID, su20)))
    return out


def build_lecture(n, row, old_items, bodies, new_practice):
    key = f"lec{n:02d}"
    old = old_items.get(key, {})
    it = {"id": key, "kind": "lecture", "title": old.get("title", f"第 {n} 讲"), "periods": old.get("periods", 2),
          "pages": [], "videos": [], "links": [], "practice": new_practice.get(key, old.get("practice", []))}
    if old.get("optional"):
        it["optional"] = True
    files = NOTES.get(n, [])
    if files:
        body = notes.chapter([f"content/{f}.md" for f in files], os.path.join(CACHE, "notes"))
        assert body.strip(), key
        it["pages"].append({"id": key, "title": "官方课程笔记（英文）"})
        bodies[key] = NOTES_HEADER + "\n" + body
    elif old.get("pages"):
        it["pages"] = old["pages"]
    # 链接：官方讲座页、幻灯片、官方笔记原文、（Askademia 官方录像不挂，国内打不开）
    for url, t in row["lecture"]["links"]:
        if "lectures/" in url:
            it["links"].insert(0, L("website", "官方讲座页面（幻灯片、录像）", url))
        elif "docs.google.com/presentation" in url:
            it["links"].append(L("slides", "幻灯片（英文）", url))
        elif "notes.cs61c.org" in url:
            it["links"].append(L("notes", "官方课程笔记原文（英文）", url))
    it["videos"] = lecture_videos(n)
    return it


def build_disc(n, row, old_items, new_practice, seen):
    key = f"disc{n:02d}"
    if key in seen or key not in old_items:
        return None
    old = old_items[key]
    it = {"id": key, "kind": "section", "title": old["title"], "periods": old.get("periods", 2),
          "pages": [], "videos": [], "links": [], "practice": new_practice.get(key, old.get("practice", []))}
    if old.get("optional"):
        it["optional"] = True
    for url, t in row["disc"]["links"]:
        if "pdfs/discussions/" not in url and re.search(r"/discussions/disc\d+/?$", url):
            it["links"].append(L("website", "讨论课页面（官方，英文）", url))
        elif url.endswith(".pdf"):
            name = {"Precheck": "预习自测（PDF，英文）", "Precheck Sols": "预习自测参考答案（PDF，英文）",
                    "Worksheet": "题目（PDF，英文）", "Solutions": "参考答案（PDF，英文）"}.get(t, t)
            it["links"].append(L("other", name, url))
        elif "youtu" in url:
            it["videos"].append(L("video", "讲解录像（2024 春季，YouTube）", url))
    return it


def main():
    from practice import PRACTICE as new_practice

    rows = parse()
    old, old_items, old_modules, bodies = load_old()
    mods, seen = {}, set()
    order = []  # 模块 id 顺序

    def module(mid):
        if mid not in mods:
            mods[mid] = {"id": mid, "title": old_modules.get(mid, mid), "items": []}
            order.append(mid)
        return mods[mid]["items"]

    def put(it):
        if it and it["id"] not in seen:
            seen.add(it["id"])
            return it
        return None

    for r in rows:
        week = r["week"] or 0
        mid = f"week-{week}" if week else "final"
        # 讲座
        m = re.match(r"Lecture (\d+):", r["lecture"]["t"])
        if m:
            it = build_lecture(int(m.group(1)), r, old_items, bodies, new_practice)
            it = put(it)
            if it:
                module(mid).append(it)
        # 考试
        for url, t in r["exam"]["links"]:
            m = re.search(r"exams/(exam\d+)/", url)
            if not m:
                continue
            key = EXAMS[m.group(1)]
            target = "final" if key == "exam-final" else mid
            if target not in mods:
                module(target)
            if key in seen:
                # 已有条目：把重考页面的链接并进去（条目可能不在本周模块里）
                for mod in mods.values():
                    for exist in mod["items"]:
                        if exist["id"] == key and url not in [l["url"] for l in exist["links"]]:
                            exist["links"].append(L("website", f"{t}（官方页面）", url))
                continue
            seen.add(key)
            o = old_items[key]
            it = {"id": key, "kind": "exam", "title": o["title"], "periods": o.get("periods", 3),
                  "pages": [], "videos": [], "links": [L("website", f"{t}（官方页面）", url)], "practice": []}
            module(target).append(it)
        # 讨论课
        m = re.match(r"Discussion (\d+):", r["disc"]["t"])
        if m:
            it = build_disc(int(m.group(1)), r, old_items, new_practice, seen)
            it = put(it)
            if it:
                module(mid).append(it)
        # 实验（「实验 8 / 项目 4」在课表里排在实验列，站内并成 proj4）
        for url, t in r["lab"]["links"]:
            m = re.search(r"labs/(lab\d+)/", url)
            if not m:
                continue
            key = m.group(1)
            if key not in old_items:
                if key == "lab08" and "proj4" in old_items and "proj4" not in seen:
                    seen.add("proj4")
                    o = old_items["proj4"]
                    it = {"id": "proj4", "kind": "project", "title": o["title"], "periods": o.get("periods", 6),
                          "pages": o.get("pages", []), "videos": [],
                          "links": [L("website", "实验 8 / 项目 4 说明（官方，英文）", url)], "practice": o.get("practice", [])}
                    if o.get("optional"):
                        it["optional"] = True
                    module(mid).append(it)
                continue
            if key in seen:
                continue
            seen.add(key)
            o = old_items[key]
            it = {"id": key, "kind": "lab", "title": o["title"], "periods": o.get("periods", 3),
                  "pages": [], "videos": [], "links": [L("website", "实验说明（官方，英文）", url)], "practice": []}
            if o.get("optional"):
                it["optional"] = True
            module(mid).append(it)
        # 作业
        for url, t in r["hw"]["links"]:
            m = re.search(r"assessment/\d+", url)
            if not m:
                continue
            mh = re.match(r"Homework (\d+)", t)
            key = f"hw{int(mh.group(1)):02d}" if mh else None
            if key not in old_items or key in seen:
                continue
            seen.add(key)
            o = old_items[key]
            it = {"id": key, "kind": "assignment", "title": o["title"], "periods": o.get("periods", 3),
                  "pages": [], "videos": [],
                  "links": [L("other", "作业（PrairieLearn，需伯克利账号）", url),
                            L("exams", "往年试题（可以代替作业做练习）", SITE + "/resources/exams/")],
                  "practice": new_practice.get(key, o.get("practice", []))}
            module(mid).append(it)
        # 项目
        for url, t in r["proj"]["links"]:
            m = re.search(r"projects/(proj\d+)/", url)
            if not m:
                continue
            key = m.group(1)
            if key not in old_items or key in seen:
                continue
            seen.add(key)
            o = old_items[key]
            it = {"id": key, "kind": "project", "title": o["title"], "periods": o.get("periods", 6),
                  "pages": o.get("pages", []), "videos": [],
                  "links": [L("website", "项目说明（官方，英文）", url)], "practice": o.get("practice", [])}
            if o.get("optional"):
                it["optional"] = True
            module(mid).append(it)

    # lab08 = 选做的「实验 8 / 项目 4」（61kaChow），链接并进 proj4
    for r in rows:
        for url, t in r["lab"]["links"]:
            m = re.search(r"labs/(lab\d+)/", url)
            if m and m.group(1) == "lab08" and "proj4" in seen:
                for mod in mods.values():
                    for exist in mod["items"]:
                        if exist["id"] == "proj4" and url not in [l["url"] for l in exist["links"]]:
                            exist["links"].append(L("website", "实验 8 / 项目 4 说明（官方，英文）", url))

    # 学习指南
    guide = {"id": "guide", "kind": "reading", "title": "开始之前：这门课怎么学", "periods": 1, "pages": [],
             "videos": [], "links": [
                 L("website", "CS61C 2026 秋季官网", SITE + "/"),
                 L("notes", "官方课程笔记（Course Notes）", "https://notes.cs61c.org/"),
                 L("video", f"讲座录像 · {FA20_TITLE}", bilibili(FA20_BVID, 1)),
                 L("video", f"讲座录像 · {SU20_TITLE}", bilibili(SU20_BVID, 1)),
                 L("other", "Venus：在线 RISC-V 模拟器", "https://venus.cs61c.org/"),
                 L("other", "RISC-V 参考卡（Reference Card，PDF）", SITE + "/pdfs/resources/reference-card.pdf"),
             ], "practice": []}
    gbody = open(os.path.join(HERE, "guide.md"), encoding="utf8").read()
    guide["pages"] = [{"id": "guide", "title": "学习指南"}]
    bodies["guide"] = gbody
    order.insert(0, "start")
    mods["start"] = {"id": "start", "title": "开始之前", "items": [guide]}

    # 元信息
    c = old
    c["title"] = "CS61C：计算机体系结构的伟大思想（Great Ideas in Computer Architecture）"
    c["license"] = ("讲义正文为官方课程笔记原文（61c-teach/course-notes，© CS61C 课程组，CC BY-NC-ND 4.0，未作改写）；"
                    "课程结构按 UC Berkeley CS61C 2026 秋季官方课表整理；讨论课与往年考试题 © UC Berkeley CS61C 课程组，"
                    "练手题改编自官方讨论课和考试（origin: official）或为站内理解检查（origin: review）；"
                    "课程介绍文字 © csdiy.wiki，MIT 许可")
    c["links"] = [
        L("website", "网站 · 2026 秋季（站内课程内容按这一学期整理）", SITE + "/"),
        L("notes", "官方课程笔记（Course Notes）", "https://notes.cs61c.org/"),
        L("video", f"讲座录像 · {FA20_TITLE}", f"https://www.bilibili.com/video/{FA20_BVID}/"),
        L("video", f"讲座录像 · {SU20_TITLE}", f"https://www.bilibili.com/video/{SU20_BVID}/"),
        L("video", "讲座录像 · su20 YouTube 播放列表", "https://youtube.com/playlist?list=PLDoI-XvXO0aqgoMQvogzmf7CKiSMSUS3M"),
        L("video", "讲座录像 · fa20 YouTube 播放列表", "https://youtube.com/playlist?list=PL0j-r-omG7i0-mnsxN5T4UcVS1Di0isqf"),
        L("exams", "往年考试题（含官方解答）", SITE + "/resources/exams/"),
        L("website", "网站备份 · Fa24（Wayback Machine，旧学期官网需要伯克利账号）", "https://web.archive.org/web/20241219154359/https://cs61c.org/fa24/"),
    ]
    c["modules"] = [mods[k] for k in order]

    # 校验 + 写文件
    items = [it for m in c["modules"] for it in m["items"]]
    for it in items:
        for q in it["practice"]:
            assert re.fullmatch(r"[a-z0-9-]+", q["id"]), (it["id"], q["id"])
    used = [p["id"] for m in c["modules"] for it in m["items"] for p in it["pages"]]
    assert len(used) == len(set(used)), "页面 id 重复"
    missing = [u for u in used if u not in bodies]
    assert not missing, f"缺正文页：{missing}"
    for f in os.listdir(OUT):
        if f.endswith(".md") and f[:-3] not in used:
            os.remove(os.path.join(OUT, f))
    for pid, body in bodies.items():
        if pid in used:
            open(os.path.join(OUT, pid + ".md"), "w", encoding="utf8").write(body)
    open(os.path.join(OUT, "course.json"), "w", encoding="utf8").write(json.dumps(c, ensure_ascii=False, indent=1) + "\n")

    pr = sum(len(it["practice"]) for it in items)
    from collections import Counter
    origins = Counter(q.get("origin", "?") for it in items for q in it["practice"])
    official_notes = [it["id"] for it in items
                      if it["kind"] == "lecture" and int(it["id"][3:]) in NOTES]
    legacy = [it["id"] for it in items
              if it["kind"] == "lecture" and int(it["id"][3:]) not in NOTES]
    print(f"模块 {len(c['modules'])}，条目 {len(items)}（旧版 {len(old_items)}），"
          f"页面 {len(used)}，练手题 {pr}（origin: {dict(origins)}）")
    print(f"讲座正文用官方笔记：{len(official_notes)} 讲；沿用第一版中文要点：{legacy}")


if __name__ == "__main__":
    main()
