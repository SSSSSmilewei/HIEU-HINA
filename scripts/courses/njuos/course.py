#!/usr/bin/env python3
"""生成南京大学《操作系统原理：设计与实现》（njuos）的课程包 content/courses/njuos/。

数据来源（fetch.sh 可重抓，缓存 .staging/course-cache/njuos/）：
  - 课程大纲 / 成绩构成 / 课时：https://jyywiki.cn/OS/2026/
  - 30 讲讲义原文（幻灯片式）：https://jyywiki.cn/OS/2026/lect1.md … lect30.md
  - 9 个 MiniLab：https://jyywiki.cn/OS/2026/labs/M1.md … M9.md
  - B 站官方录播（2026 春季，每讲一个分集）：合集 7587348 的 30 个真实 BV 号

讲义页面源文件在 pages/（中文）与 pages-en/（英文），本脚本复制为
content/courses/njuos/<页 id>.md / <页 id>.en.md。

运行：python3 scripts/courses/njuos/course.py
"""
import json
import shutil
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
OUT = ROOT / "content/courses/njuos"

# ---- B 站官方录播（真实 BV，来自合集 7587348，与讲次一一对应）----
VID = {
    1: "BV1opAfzpEf9", 2: "BV1KNPHzPEra", 3: "BV18fcozAEsy", 4: "BV1gEcmzzE4P",
    5: "BV1N8w9zJENu", 6: "BV18nAjz9EcW", 7: "BV1QFQmB7EQD", 8: "BV1nQXsBuEUz",
    9: "BV1GHXCBkEZf", 10: "BV1yu9cBCEAb", 11: "BV1CoDzB5Eey", 12: "BV17JDWBsEMi",
    13: "BV1vgQGBREyJ", 14: "BV1hNdhB1Efe", 15: "BV1t3dQBAEzd", 16: "BV1yQogB2Esf",
    17: "BV1Jg96BjE68", 18: "BV1WqdTBiEkN", 19: "BV1dVRdBpEze", 20: "BV1df536aEMk",
    21: "BV1zS5R6tEWZ", 22: "BV1dYLq6gE8W", 23: "BV1RHLh6pEqn", 24: "BV1hAGr6vEi9",
    25: "BV12gVs6SExQ", 26: "BV12EV66bErd", 27: "BV1eqEA6JEZA", 28: "BV1qkEX6FEb5",
    29: "BV1uaEB66EAH", 30: "BV1q2jh6FEhX",
}
VID_TITLE = {
    1: "01 绪论：Agentic AI 时代的操作系统课", 2: "02 应用视角的操作系统", 3: "03 硬件视角的操作系统",
    4: "04 (Aside) LLM、Agents 和 Scaling Law", 5: "05 程序和进程；fork、execve、exit",
    6: "06 (入侵) 进程的地址空间；mmap、munmap、mprotect", 7: "07 访问操作系统对象；文件描述符",
    8: "08 (Aside) 终端和 UNIX Shell", 9: "09 C 标准库原理", 10: "10 调试 C 标准库",
    11: "11 链接和加载", 12: "12 从零开始构建 Linux 应用世界", 13: "13 多处理器编程：从入门到放弃",
    14: "14 并发控制：互斥", 15: "15 并发控制：条件变量和万能同步方法", 16: "16 并发控制：信号量",
    17: "17 并发 Bugs 和应对", 18: "18 并行算法和数据结构", 19: "19 协程、Goroutine、异步编程",
    20: "20 CPU、SIMD 和 GPU", 21: "21 一个 Token 的旅程", 22: "22 输入输出设备和驱动",
    23: "23 存储设备原理", 24: "24 文件系统 API（一）", 25: "25 文件系统 API（二）",
    26: "26 文件系统实现和崩溃一致性", 27: "27 数据库系统", 28: "28 计算机系统安全",
    29: "29 虚拟机和容器", 30: "30 Agentic AI 和我们的未来；课程总结",
}

WIKI = "https://jyywiki.cn/OS/2026/"
LECT_URL = {i: f"{WIKI}lect{i}.md" for i in range(1, 31)}
LAB_URL = {m: f"{WIKI}labs/{m}.md" for m in
           ["M1", "M2", "M3", "M4", "M5", "M6", "M7", "M8", "M9"]}


def video(i: int):
    return [{"kind": "video", "label": f"B 站：{VID_TITLE[i]}",
             "url": f"https://www.bilibili.com/video/{VID[i]}"}]


def lecture(no: int, title: str, periods: int = 2, optional: bool = False, extra_links=()):
    it = {
        "id": f"lec{no:02d}",
        "kind": "lecture",
        "title": f"第 {no} 讲：{title}",
        "periods": periods,
        "pages": [{"id": f"lec{no:02d}", "title": "讲义"}],
        "videos": video(no),
        "links": [
            {"kind": "notes", "label": "官方讲义原文（jyywiki）", "url": LECT_URL[no]},
            *extra_links,
        ],
    }
    if optional:
        it["optional"] = True
    return it


def lab(m: str, no: int, title: str, judge: bool, periods: int = 3):
    links = [{"kind": "labs", "label": "官方实验说明（jyywiki）", "url": LAB_URL[m]}]
    return {
        "id": f"lab-{m.lower()}",
        "kind": "lab",
        "title": f"[{m}] {title}",
        "periods": periods,
        "pages": [{"id": f"lab-{m.lower()}", "title": "实验说明"}],
        "videos": [],
        "links": links,
        **({"practice": []} if judge else {}),
    }


MODULES = [
    {"id": "start", "title": "开始之前", "items": "__GUIDE__"},
    {"id": "intro", "title": "第一部分：绪论", "group": "主线课程", "items": [
        lecture(1, "课程概述"),
        lecture(2, "应用视角的操作系统"),
        lecture(3, "硬件视角的操作系统"),
        lecture(4, "Scaling Law 和 Agentic AI", optional=True),
    ]},
    {"id": "virtualization", "title": "第二部分：虚拟化", "group": "主线课程", "items": [
        lecture(5, "程序和进程", extra_links=[
            {"kind": "repo", "label": "实验框架仓库（git.nju.edu.cn）", "url": "https://git.nju.edu.cn/jyy/os2026.git"}]),
        lecture(6, "进程的地址空间"),
        lab("M1", 5, "迷宫游戏 labyrinth（站内可判题）", judge=True),
        lecture(7, "访问操作系统对象"),
        lecture(8, "终端和 UNIX Shell", optional=True),
        lab("M2", 7, "打印进程树 pstree（站内可判题）", judge=True),
        lecture(9, "C 标准库和实现（一）"),
        lecture(10, "C 标准库和实现（二）"),
        lab("M3", 10, "系统调用 Profiler sperf（站内可判题）", judge=True),
        lecture(11, "链接和加载"),
        lecture(12, "从零构建 Linux 应用世界（应用程序生态）", optional=True),
        lab("M4", 11, "C 语言 REPL crepl（站内可判题）", judge=True),
    ]},
    {"id": "concurrency", "title": "第三部分：并发", "group": "主线课程", "items": [
        lecture(13, "多处理器编程"),
        lecture(14, "并发控制：互斥"),
        lab("M5", 14, "并行内存分配器 mymalloc（站内可判题）", judge=True),
        lecture(15, "并发控制：同步（一）"),
        lecture(16, "并发控制：同步（二）"),
        lab("M6", 16, "GPT-2 并行推理 gpt.c（本机实验）", judge=False),
        lecture(17, "并发 Bugs 和应对", extra_links=[
            {"kind": "assignments", "label": "站内判题：并发模型检验 interleave", "url": "/oj/njuos/concurrency/interleave"}]),
        lecture(18, "并行算法与数据结构"),
        lecture(19, "异步编程模型"),
        lab("M7", 19, "HTTP 服务器 httpd（本机实验）", judge=False),
        lecture(20, "CPU、GPU 和 SIMT 编程模型"),
        lecture(21, "数据中心和并发编程"),
    ]},
    {"id": "persistence", "title": "第四部分：持久化", "group": "主线课程", "items": [
        lecture(22, "设备和驱动程序"),
        lecture(23, "持久数据的存储"),
        lecture(24, "文件系统 API（一）"),
        lecture(25, "文件系统 API（二）"),
        lecture(26, "文件系统实现"),
        lecture(27, "数据库系统"),
        lab("M8", 26, "文件系统恢复 fsrecov（站内可判题）", judge=True),
        lecture(28, "计算机系统安全"),
        lecture(29, "虚拟机和容器"),
        lab("M9", 27, "键值数据库 libkvdb（站内可判题）", judge=True),
        lecture(30, "课程总结与 Agentic AI 的未来"),
        {
            "id": "exam-final",
            "kind": "exam",
            "title": "结课限时考核",
            "periods": 2,
            "pages": [{"id": "exam-final", "title": "考核说明"}],
            "videos": [],
            "links": [{"kind": "exams", "label": "官方期末考试说明（jyywiki）", "url": WIKI}],
        },
    ]},
]

COURSE = {
    "format": "hiana-course@1",
    "slug": "njuos",
    "title": "南京大学《操作系统原理：设计与实现》（蒋炎岩，2026 春）",
    "titleEn": "Operating Systems: Design and Implementation (Nanjing University, Spring 2026)",
    "category": "操作系统",
    "provider": "南京大学（Nanjing University）",
    "instructors": ["蒋炎岩（jyy）"],
    "language": "C 语言（少量 Python）",
    "prerequisites": "扎实的 C 语言功底（指针、结构体、位运算）与计算机系统基础（CSAPP 或 CS61C 级别）",
    "difficulty": 5,
    "hours": "约 150 小时",
    "mapBiome": "night",
    "summary": "蒋炎岩（jyy）的操作系统课：程序是状态机——从应用、硬件、数学三个视角理解操作系统；虚拟化（进程/地址空间/系统调用/链接加载）、并发（互斥/同步/Bugs/并行）、持久化（设备/文件系统/数据库）三条主线贯穿 30 讲，9 个 MiniLab 中 6 个可在站内直接写、判题。",
    "tags": ["操作系统", "南京大学", "jyy", "并发", "文件系统"],
    "license": (
        "课程大纲、讲义与实验题目 © 蒋炎岩（南京大学《操作系统》课程组），jyywiki.cn，CC BY-NC 4.0。"
        "站内讲义依据官方幻灯片原文与课堂录像整理编纂（幻灯片为提纲，站内补全为成文讲义，非逐字翻译），"
        "实验说明页摘译自官方实验页面并注明改编；英文版为海纳协会翻译。"
        "视频为 B 站官方录播（南京大学蒋炎岩）。仅供本校非商业学习交流使用，版权归原作者所有。"
    ),
    "intro": {
        "community": (
            "之前一直听说南大的蒋炎岩老师开设的操作系统课程讲得很好，久闻不如一见，这学期有幸在 B 站观看了蒋老师的课程视频，"
            "确实收获良多。蒋老师作为非常年轻的老师，有着丰富的一线代码的经验，因此课程讲授有着满满的 Hacker 风格，"
            "课上经常“一言不合”就在命令行里开始写代码，很多重要知识点也都配有生动直白的代码示例。"
            "让我印象最为深刻的就是老师为了让学生更好地理解动态链接库的设计思想，甚至专门实现了一个迷你的可执行文件与一系列的二进制工具，"
            "让很多困扰我多年的问题都得到了解答。\n\n"
            "这门课的讲授思路也非常有趣，蒋老师先从“程序就是状态机”这一视角入手，为“万恶之源”并发程序建立了状态机的转化模型，"
            "并在此基础上讲授了并发控制的常见手段以及并发 bug 的应对方法。接着蒋老师将操作系统看作一系列对象"
            "（进程/线程、地址空间、文件、设备等等）以及操作它们的 API（系统调用），并结合丰富的实际例子介绍了操作系统"
            "是如何利用这系列对象虚拟化硬件资源并给应用软件提供各类服务的。最后的可持久化部分，蒋老师从 1-bit 的存储介质讲起，"
            "一步步构建起各类存储设备，并通过设备驱动抽象出一组接口来方便地设计与实现文件系统。\n\n"
            "编程作业共由多个 MiniLab 组成。美中不足的是官方评测机不对校外开放，不过几个 MiniLab 都能非常方便地进行本地测试；"
            "海纳协会已把其中 6 个改造成站内判题版，直接在网页里写、提交、看结果。"
            "\n\n以上介绍摘编自 csdiy.wiki（MIT 许可）。"
        ),
        "communitySource": {
            "kind": "website",
            "label": "csdiy.wiki",
            "url": "https://csdiy.wiki/%E6%93%8D%E4%BD%9C%E7%B3%BB%E7%BB%9F/NJUOS/",
        },
        "official": (
            "《操作系统原理》（Operating Systems，2026 春季学期）是南京大学计算机学院本科生课程。"
            "课程从「程序是状态机」的核心视角出发，沿虚拟化、并发、持久化三条主线讲授操作系统的设计与实现："
            "进程与地址空间、系统调用与 C 标准库、链接与加载；多处理器编程、互斥与同步、并发缺陷与应对、并行算法与异步编程；"
            "设备驱动、文件系统与崩溃一致性、数据库系统，以及计算机系统安全与虚拟机容器。"
            "成绩构成为期末考试（50%）、期中测验（10%）与实验（40%）；实验包括 9 个 MiniLab。"
        ),
        "officialSource": {
            "kind": "website",
            "label": "jyywiki.cn/OS/2026",
            "url": "https://jyywiki.cn/OS/2026/",
        },
    },
    "links": [
        {"kind": "website", "label": "课程网站（jyywiki.cn，站内课程按 2026 春整理）", "url": "https://jyywiki.cn/OS/2026/"},
        {"kind": "video", "label": "B 站：2026 春季学期官方录播合集（30 讲全）", "url": "https://space.bilibili.com/202224425/lists/7587348"},
        {"kind": "repo", "label": "实验框架仓库（git.nju.edu.cn）", "url": "https://git.nju.edu.cn/jyy/os2026.git"},
        {"kind": "textbook", "label": "教材：Operating Systems: Three Easy Pieces（OSTEP）", "url": "https://pages.cs.wisc.edu/~remzi/OSTEP/"},
        {"kind": "website", "label": "上一学期课程存档（2025 春）", "url": "https://jyywiki.cn/OS/2025/"},
    ],
}


def build() -> None:
    from practice import PRACTICE  # noqa: PLC0415  同目录 practice.py

    OUT.mkdir(parents=True, exist_ok=True)
    modules = []
    for m in MODULES:
        items = m["items"]
        if items == "__GUIDE__":
            modules.append({
                "id": m["id"], "title": m["title"],
                "items": [{
                    "id": "guide", "kind": "reading", "title": "学习指南：这门课怎么学", "periods": 1,
                    "pages": [{"id": "guide", "title": "学习指南"}], "videos": [],
                    "links": [
                        {"kind": "website", "label": "课程网站（jyywiki.cn）", "url": "https://jyywiki.cn/OS/2026/"},
                        {"kind": "video", "label": "B 站官方录播合集（30 讲全）", "url": "https://space.bilibili.com/202224425/lists/7587348"},
                        {"kind": "textbook", "label": "OSTEP（免费英文教材）", "url": "https://pages.cs.wisc.edu/~remzi/OSTEP/"},
                    ],
                    "practice": [],
                }],
            })
            continue
        out_items = []
        for it in items:
            key = it["id"]
            if key in PRACTICE:
                it["practice"] = PRACTICE[key]
            out_items.append(it)
        modules.append({k: v for k, v in m.items() if k != "items"} | {"items": out_items})
    course = {**COURSE, "modules": modules}
    (OUT / "course.json").write_text(json.dumps(course, ensure_ascii=False, indent=1) + "\n")
    # 复制讲义页面源文件（pages-en 里文件名已带 .en 后缀，须按原名复制：
    # Path("x.en.md").stem == "x.en"，套 f"{f.stem}{suffix}" 会产出 x.en.en.md）
    for sub, suffix in (("pages", ".md"), ("pages-en", ".en.md")):
        src = HERE / sub
        if not src.exists():
            continue
        for f in src.iterdir():
            name = f.name if sub == "pages-en" else f"{f.stem}{suffix}"
            shutil.copy2(f, OUT / name)
    n_items = sum(len(m["items"]) for m in modules)
    n_prac = sum(len(it.get("practice", [])) for m in modules for it in m["items"])
    print(f"[ok] njuos: {len(modules)} 模块 {n_items} 条目，练手题 {n_prac} 道")


if __name__ == "__main__":
    build()
