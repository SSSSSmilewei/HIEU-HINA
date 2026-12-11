#!/usr/bin/env python3
"""生成 content/courses/cs149/course.json（Stanford CS149 / CMU 15-418 并行计算）。

数据来源（重跑即重建）：
- 官方：Stanford CS149 Fall 2021（Kayvon Fatahalian、Kunle Olukotun，gfxcourses.stanford.edu）
  课表与编程作业主题；CMU 15-418 Spring 2018 官方幻灯片（cs.cmu.edu，供逐讲链接）。
- 视频：哔哩哔哩 BV1du17YfE5G【并行计算 CS149 2023 · 斯坦福大学 · 中英字幕】为主源
  （19 分 P 与 CS149 讲次对应）；BV16k4y1z7z9【CMU 15-418 · 2016 春 · 中英字幕】为副源
  （部分主题更细）。两系列分 P 对应关系见 LECTURES 表。
- 讲义正文：本目录 notes/lecNN.md + notes/lecNN.en.md（站内自编整理稿，双语成对、块级对齐，
  check.py 校验）；官方无讲义正文，讲义是依据官方课表主题与幻灯片的自编稿（license 如实写明）。
- 练手题：practice/lecNN.json（依据讲次主题自编/改编）。
- OJ 作业包：content/oj/assignments/cs149/（gen_oj.py 生成，对应官方 PA1–PA4 主题）。
- 考核：content/exams/cs149-final.json（gen_exam.py 生成 + 数值验算）。

用法（仓库根目录）：python3 scripts/courses/cs149/build.py
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "../../.."))
OUT = os.path.join(ROOT, "content/courses/cs149")
BILI_23 = "https://www.bilibili.com/video/BV1du17YfE5G"
BILI_16 = "https://www.bilibili.com/video/BV16k4y1z7z9"
S18 = "https://www.cs.cmu.edu/afs/cs/academic/class/15418-s18/www/lectures/"
CS149_SITE = "https://gfxcourses.stanford.edu/cs149/fall21"

# 15 讲：中文标题 / 英文标题 / 2023 主源分 P 列表 / 2016 副源分 P 列表 / 官方幻灯片
LECTURES = [
    (1, "为什么并行，为什么效率", "Why Parallelism? Why Efficiency?", [1], [1], "01_whyparallelism.pdf"),
    (2, "现代多核处理器", "A Modern Multi-Core Processor", [2], [2], "02_basicarch.pdf"),
    (3, "并行编程抽象（ISPC）", "Parallel Programming Abstractions (ISPC)", [3], [3], "03_progmodels.pdf"),
    (4, "并行编程基础", "Parallel Programming Basics", [4], [4], "04_progbasics.pdf"),
    (5, "性能优化 I：工作分布与调度", "Performance Optimization I: Work Distribution and Scheduling", [5], [6], "05_progperf1.pdf"),
    (6, "性能优化 II：局部性、通信与竞争", "Performance Optimization II: Locality, Communication, and Contention", [6], [7], "07_progperf2.pdf"),
    (7, "GPU 架构与 CUDA 编程", "GPU Architecture and CUDA Programming", [7], [5], "06_gpuarch.pdf"),
    (8, "数据并行思维", "Data-Parallel Thinking", [8], [8], None),
    (9, "分布式计算：Spark", "Distributed Computing Using Spark", [9], [22], None),
    (10, "缓存一致性", "Cache Coherence", [11], [10, 11], "10_cachecoherence1.pdf"),
    (11, "内存一致性", "Memory Consistency", [12], [13], "13_consistency.pdf"),
    (12, "锁、细粒度同步与无锁编程", "Locks, Fine-Grained Synchronization, and Lock-Free Programming", [13], [16, 17], "16_synchronization.pdf"),
    (13, "事务内存", "Transactional Memory", [16, 17], [18], "18_transactionalmem.pdf"),
    (14, "异构并行与领域专用语言", "Heterogeneous Parallelism and Domain-Specific Languages", [15, 18], [19, 20], "20_dsl.pdf"),
    (15, "图处理、访存与课程总结", "Parallel Graph Processing, Accessing Memory, and Course Wrap-Up", [19], [21], "21_graphdsl.pdf"),
]

MODULES = [
    ("m1", "第一部分：并行基础", list(range(1, 5)), [("pa1-parallel-perf", "作业 1：多线程并行与性能（站内 OJ）", 6)]),
    ("m2", "第二部分：性能优化", [5, 6], [("pa2-task-system", "作业 2：任务系统与同步（站内 OJ）", 6)]),
    ("m3", "第三部分：GPU 与数据并行", [7, 8], [("pa3-data-parallel", "作业 3：数据并行算法（站内 OJ）", 5)]),
    ("m4", "第四部分：分布式与存储层次", [9, 10, 11], []),
    ("m5", "第五部分：同步与异构", [12, 13, 14], [("pa4-graphs-shared", "作业 4：图计算与共享内存（站内 OJ）", 6)]),
    ("m6", "第六部分：图计算与结课", [15], []),
]


def L(kind, label, url):
    return {"kind": kind, "label": label[:80], "url": url}


def load_practice(n):
    p = os.path.join(HERE, "practice", f"lec{n:02d}.json")
    if os.path.exists(p):
        return json.load(open(p, encoding="utf8"))
    return []


def build():
    mods = [{
        "id": "start", "title": "开始之前", "items": [{
            "id": "guide", "kind": "reading", "title": "学习指南：这门课怎么学、作业怎么交",
            "periods": 1,
            "pages": [{"id": "guide", "title": "学习指南"}],
            "videos": [], "links": [
                L("website", "Stanford CS149 Fall 2021 课程网站", CS149_SITE),
                L("website", "CMU 15-418 Spring 2018 课程网站（本课的前身）", "https://www.cs.cmu.edu/afs/cs/academic/class/15418-s18/www/index.html"),
                L("video", "CMU 15-418 官方 YouTube 播放列表（英文原版）", "https://youtube.com/playlist?list=PLoROMvodv4rMp7MTFr4hQsDEcX7Bx6Odp"),
            ], "practice": [],
        }],
    }]
    for mid, mtitle, lec_nums, assignments in MODULES:
        items = []
        for n in lec_nums:
            _, zh_title, en_title, p23, p16, slides = LECTURES[n - 1]
            videos = []
            label23 = "、".join(f"第 {p} 集" for p in p23)
            if len(p23) == 1:
                videos.append(L("video", f"讲座录像 · 哔哩哔哩 CS149 2023 第 {p23[0]} 集（中英字幕）", f"{BILI_23}?p={p23[0]}"))
            else:
                videos.append(L("video", f"讲座录像 · 哔哩哔哩 CS149 2023 第 {'、'.join(str(p) for p in p23)} 集（中英字幕，两段）", f"{BILI_23}?p={p23[0]}"))
            if p16:
                videos.append(L("video", f"讲座录像 · 哔哩哔哩 CMU 15-418 2016 第 {'、'.join(str(p) for p in p16)} 讲（中英字幕，同一主题的另一版本）", f"{BILI_16}?p={p16[0]}"))
            links = []
            if slides:
                links.append(L("slides", "CMU 15-418 官方幻灯片（PDF，英文）", S18 + slides))
            links.append(L("website", "CS149 官方课程页（本讲主题）", CS149_SITE))
            items.append({
                "id": f"lec{n:02d}", "kind": "lecture",
                "title": f"第 {n} 讲：{zh_title}",
                "periods": 2,
                "pages": [{"id": f"lec{n:02d}", "title": f"第 {n} 讲讲义（站内整理稿）"}],
                "videos": videos,
                "links": links,
                "practice": load_practice(n),
            })
        for aid, atitle, periods in assignments:
            items.append({
                "id": aid, "kind": "assignment", "title": atitle, "periods": periods,
                "pages": [], "videos": [],
                "links": [L("assignments", "Stanford CS149 官方作业（GFxCourses）", CS149_SITE),
                          L("website", "官方作业起始代码仓库（GitHub stanford-cs149）", "https://github.com/stanford-cs149")],
                "practice": [],
            })
        if mid == "m6":
            items.append({
                "id": "exam-final", "kind": "exam", "title": "结课考核（限时测验）", "periods": 3,
                "pages": [], "videos": [], "links": [], "practice": [],
            })
        mods.append({"id": mid, "title": mtitle, "items": items})

    course = json.load(open(os.path.join(OUT, "course.json"), encoding="utf8"))
    course["title"] = "Stanford CS149 / CMU 15-418：并行计算（Parallel Computing）"
    course["titleEn"] = "Stanford CS149 / CMU 15-418: Parallel Computer Architecture and Programming"
    course["provider"] = "Stanford / CMU"
    course["instructors"] = ["Kayvon Fatahalian", "Kunle Olukotun"]
    course["language"] = "C++，英文视频、中英双语讲义"
    course["license"] = ("课程内容 © Stanford University（CS149，Kayvon Fatahalian、Kunle Olukotun）"
                         "与 Carnegie Mellon University（15-418）；站内讲义为海纳协会依据官方课表主题"
                         "与幻灯片自编的整理稿（中英双语），OJ 作业与考核由海纳协会改编自官方作业主题；"
                         "仅供本校师生内部非商业学习交流使用，不得对外转载；介绍文字 © csdiy.wiki（MIT 许可）")
    course["links"] = [
        L("website", "课程网站 · Stanford CS149（站内讲次按 Fall 2021 课表整理）", CS149_SITE),
        L("website", "课程网站 · CMU 15-418（课程前身，含全部幻灯片）", "https://www.cs.cmu.edu/afs/cs/academic/class/15418-s18/www/index.html"),
        L("video", "视频 · 哔哩哔哩 CS149 2023（中英字幕，19 集）", BILI_23),
        L("video", "视频 · 哔哩哔哩 CMU 15-418 2016（中英字幕，28 讲）", BILI_16),
        L("assignments", "作业 · 官方编程作业与起始代码（GitHub stanford-cs149）", "https://github.com/stanford-cs149"),
    ]
    course["modules"] = mods
    with open(os.path.join(OUT, "course.json"), "w", encoding="utf8") as f:
        json.dump(course, f, ensure_ascii=False, indent=1)
        f.write("\n")

    ids = [p["id"] for m in mods for it in m["items"] for p in it["pages"]]
    for f in os.listdir(OUT):
        if f.endswith(".md"):
            os.remove(os.path.join(OUT, f))
    n_pages = 0
    for pid in ids:
        for suffix in (".md", ".en.md"):
            src_path = os.path.join(HERE, "notes", pid + suffix)
            if os.path.exists(src_path):
                open(os.path.join(OUT, pid + suffix), "w", encoding="utf8").write(
                    open(src_path, encoding="utf8").read())
                n_pages += 1
            elif pid == "guide":
                gp = os.path.join(HERE, "guide" + suffix)
                if os.path.exists(gp):
                    open(os.path.join(OUT, "guide" + suffix), "w", encoding="utf8").write(
                        open(gp, encoding="utf8").read())
                    n_pages += 1
    n_items = sum(len(m["items"]) for m in mods)
    n_practice = sum(len(it.get("practice", [])) for m in mods for it in m["items"])
    print(f"course.json 已生成：{len(mods)} 模块、{n_items} 条目、{len(ids)} 页面（{n_pages} 个文件落盘）、{n_practice} 道练手题")


if __name__ == "__main__":
    build()
