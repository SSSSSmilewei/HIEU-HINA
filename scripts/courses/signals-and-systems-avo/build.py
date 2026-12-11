#!/usr/bin/env python3
"""生成 content/courses/signals-and-systems-avo/（MIT 6.007 Signals and Systems）。

数据来源（重跑即重建）：
- 官方：MIT OpenCourseWare RES.6-007（Alan V. Oppenheim，2011 年春学者版，CC BY-NC-SA 4.0），
  26 讲视频 + 官方讲义 PDF + 26 份习题与解答 + 教材阅读对照（Oppenheim & Willsky,
  Signals and Systems, 2nd ed.）。整包缓存在 .staging/course-cache/signals-and-systems-avo/。
- 讲义正文：本目录 notes/lecNN.md（官方讲义散文的中文翻译与整理）+ notes/lecNN.en.md
  （官方原文清理稿），成对生成、块级对齐（check.py 校验）。
- 学习指南：guide.md / guide.en.md。
- 练手题：practice/lecNN.json（改编自官方习题，答案经 verify_practice.py 验算）。
- 视频：哔哩哔哩 BV1CZ4y1j7hs（26 分 P 与官方 26 讲一一对应）+ 官方 YouTube。
- OJ 作业包：content/oj/assignments/signals-and-systems-avo/（gen_oj.py 生成）。
- 考核：content/exams/signals-and-systems-avo-final.json（gen_exam.py 生成 + SymPy 验算）。

用法（仓库根目录）：python3 scripts/courses/signals-and-systems-avo/build.py
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "../../.."))
OUT = os.path.join(ROOT, "content/courses/signals-and-systems-avo")
BILI = "https://www.bilibili.com/video/BV1CZ4y1j7hs"
META = os.path.join(ROOT, ".staging/course-cache/signals-and-systems-avo/lectures-meta.json")

# 官方 26 讲：英文标题 / 中文标题 / YouTube ID（视频库 resources 实抓）
LECTURES = [
    (1, "Introduction", "引言：课程总览", "KJnAy6hzetw"),
    (2, "Signals and Systems: Part I", "信号与系统（上）：正弦与指数信号", "6xaaeop7gJ8"),
    (3, "Signals and Systems: Part II", "信号与系统（下）：单位冲激与系统性质", "jGk3w1b7UXQ"),
    (4, "Convolution", "卷积", "_vyke3vF4Nk"),
    (5, "Properties of Linear, Time-Invariant Systems", "LTI 系统的性质", "mC3TiBJiCsY"),
    (6, "Systems Represented by Differential Equations", "用微分和差分方程描述的系统", "c6jKux_RkqI"),
    (7, "Continuous-Time Fourier Series", "连续时间傅里叶级数", "nuzA75DpSuw"),
    (8, "Continuous-Time Fourier Transform", "连续时间傅里叶变换", "3UkGd3LK2NY"),
    (9, "Fourier Transform Properties", "傅里叶变换的性质", "D1WF9YKqf3o"),
    (10, "Discrete-Time Fourier Series", "离散时间傅里叶级数", "TkMsVwzd1C0"),
    (11, "Discrete-Time Fourier Transform", "离散时间傅里叶变换", "HKMY-8BqWWw"),
    (12, "Filtering", "滤波", "P5Ce9tbK86M"),
    (13, "Continuous-Time Modulation", "连续时间调制", "UIgA0czNj5g"),
    (14, "Demonstration of Amplitude Modulation", "幅度调制演示", "KT3yNuY_FPM"),
    (15, "Discrete-Time Modulation", "离散时间调制", "GrnYlDAsmuA"),
    (16, "Sampling", "采样", "P3eLer1edx8"),
    (17, "Interpolation", "插值", "_WV4JlBOQro"),
    (18, "Discrete-Time Processing of Continuous-Time Signals", "连续时间信号的离散时间处理", "Q7aZNgY18b4"),
    (19, "Discrete-Time Sampling", "离散时间采样", "mmkOAMOw73U"),
    (20, "The Laplace Transform", "拉普拉斯变换", "pSN7t79RxC4"),
    (21, "Continuous-Time Second-Order Systems", "连续时间二阶系统", "8g4UudyOetE"),
    (22, "The z-Transform", "z 变换", "0Gat_aSzi5Y"),
    (23, "Mapping Continuous-Time Filters to Discrete-Time Filters", "连续时间滤波器到离散时间滤波器的映射", "z8sXXQxcmN4"),
    (24, "Butterworth Filters", "巴特沃斯滤波器", "4Q1fWMxVDZY"),
    (25, "Feedback", "反馈", "S7MG1hgn0dY"),
    (26, "Feedback Example: The Inverted Pendulum", "反馈举例：倒立摆", "D3bblng-Kcc"),
]

# 教材阅读对照（官方 Readings 页，Oppenheim & Willsky, Signals and Systems, 2nd ed.）
READINGS = {
    1: "第 1 章；§2.0 引言、§2.1 信号（pp. 1–12）",
    2: "§2.2 自变量的变换（pp. 12–16）；§2.3.1 连续时间复指数与正弦信号（pp. 17–22）；§2.4.2 离散时间复指数与正弦信号（pp. 27–31）；§2.4.3 离散时间复指数的周期性（pp. 31–35）",
    3: "§2.4.1 离散时间单位冲激与单位阶跃（pp. 26–27）；§2.3.2 连续时间单位阶跃与单位冲激（pp. 22–25）；§2.5 系统（pp. 35–39）；§2.6 系统的性质（pp. 39–45）",
    4: "§3.0–3.3 用冲激表示信号、卷积和与卷积积分（pp. 69–90）",
    5: "§3.2–3.4 卷积和与卷积积分（续）、LTI 系统的性质（pp. 84–101）；§3.7 奇异函数（pp. 120–124）",
    6: "§3.5 微分与差分方程描述的系统（pp. 101–111）；§3.6 LTI 系统的方框图表示（pp. 111–119）",
    7: "§4.0–4.3 连续时间 LTI 系统对复指数的响应、连续时间傅里叶级数（pp. 161–185）",
    8: "§4.4–4.5 非周期信号的表示：连续时间傅里叶变换（pp. 186–202）",
    9: "§4.6–4.11 傅里叶变换的性质、卷积性质、调制性质（pp. 202–235）；§6.0 引言（pp. 397–401）",
    10: "§5.0–5.4 离散时间傅里叶级数与离散时间傅里叶变换（pp. 291–321）",
    11: "§5.5–5.11 离散时间傅里叶变换的性质、卷积与调制性质、对偶性（pp. 321–347）",
    12: "§6.1–6.4 理想与非理想频率选择性滤波器（pp. 401–422）",
    13: "§7.0–7.3 连续时间正弦幅度调制及其应用、单边带（pp. 447–468）",
    14: "复习 §4.6.5 时频缩放（pp. 207–208）；§7.1、§7.2.2 幅度调制与频分复用（pp. 449–464）；§7.6 连续时间频率调制（pp. 479–487）",
    15: "§7.5 离散时间幅度调制（pp. 473–479）；§7.4 脉冲幅度调制与时分复用（pp. 469–473）",
    16: "§8.0–8.1 采样定理、§8.3 欠采样的影响：混叠（pp. 513–531）",
    17: "§8.1.2 零阶保持采样（pp. 519–521）；§8.2 用插值重建信号（pp. 521–526）；§8.4 连续时间信号的离散时间处理（pp. 531–537）",
    18: "§8.4 连续时间信号的离散时间处理（pp. 531–539）",
    19: "§8.6 离散时间信号的采样（pp. 543–548）；§8.7 离散时间的抽取与内插（pp. 548–553）；§8.5 频域采样（pp. 540–543）",
    20: "§9.0–9.3 拉普拉斯变换及其收敛域、逆变换（pp. 573–590）",
    21: "§9.5、§9.7 拉普拉斯变换的性质、用拉普拉斯变换分析 LTI 系统（pp. 596–611）；§4.12 一阶与二阶系统（pp. 240–250）；§9.4 由零极点图几何求傅里叶变换（pp. 590–595）",
    22: "§10.0–10.3 z 变换及其收敛域、逆变换（pp. 629–646）",
    23: "§10.5、§10.7 z 变换的性质、用 z 变换分析 LTI 系统（pp. 649–658）；§10.4 由零极点图几何求傅里叶变换（pp. 646–648）；§10.8 连续时间与离散时间系统间的变换（pp. 658–665）",
    24: "§6.5 巴特沃斯频率选择性滤波器（pp. 422–428）；§9.7.3 巴特沃斯滤波器（pp. 611–614）；§10.8.3 双线性变换（pp. 665–667）",
    25: "§11.0–11.2 线性反馈系统、反馈的应用与影响（pp. 685–700）",
    26: "§11.3 线性反馈系统的根轨迹分析（pp. 700–704）",
}

# 模块结构：[(模块 id, 标题, [讲次号], 作业条目)]
MODULES = [
    ("m1", "第一部分：信号、系统与卷积", list(range(1, 7)), [("hw1-convolution", "作业 1：卷积与 LTI 系统（站内 OJ）", 5)]),
    ("m2", "第二部分：傅里叶分析", list(range(7, 13)), [("hw2-fourier", "作业 2：傅里叶分析（站内 OJ）", 5)]),
    ("m3", "第三部分：调制与采样", list(range(13, 20)), [("hw3-sampling-filtering", "作业 3：采样与滤波（站内 OJ）", 5)]),
    ("m4", "第四部分：变换域分析", list(range(20, 25)), [("hw4-transform-domain", "作业 4：变换域分析（站内 OJ）", 5)]),
    ("m5", "第五部分：反馈与结课考核", [25, 26], []),
]


def L(kind, label, url):
    return {"kind": kind, "label": label[:80], "url": url}


def load_practice(n):
    p = os.path.join(HERE, "practice", f"lec{n:02d}.json")
    if os.path.exists(p):
        return json.load(open(p, encoding="utf8"))
    return []


def build():
    meta = {m["n"]: m for m in json.load(open(META, encoding="utf8"))}
    mods = [{
        "id": "start", "title": "开始之前", "items": [{
            "id": "guide", "kind": "reading", "title": "学习指南：这门课怎么学、作业怎么交",
            "periods": 1,
            "pages": [{"id": "guide", "title": "学习指南"}],
            "videos": [], "links": [
                L("website", "MIT OCW RES.6-007 课程网站", "https://ocw.mit.edu/courses/res-6-007-signals-and-systems-spring-2011/"),
                L("textbook", "教材 Signals and Systems（2nd ed.，Oppenheim & Willsky）", "https://ocw.mit.edu/courses/res-6-007-signals-and-systems-spring-2011/pages/readings/"),
            ], "practice": [],
        }],
    }]
    for mid, mtitle, lec_nums, assignments in MODULES:
        items = []
        for n in lec_nums:
            _, en_title, zh_title, ytid = LECTURES[n - 1]
            items.append({
                "id": f"lec{n:02d}", "kind": "lecture",
                "title": f"第 {n} 讲：{zh_title}",
                "periods": 2,
                "pages": [{"id": f"lec{n:02d}", "title": f"第 {n} 讲讲义（官方讲义翻译）"}],
                "videos": [
                    L("video", f"讲座录像 · 哔哩哔哩第 {n} 集（中文字幕）", f"{BILI}/?p={n}"),
                    L("video", "讲座录像 · 官方 YouTube（英文原版）", f"https://www.youtube.com/watch?v={ytid}"),
                ],
                "links": [
                    L("notes", "官方讲义原文（PDF，英文）", meta[n]["notes_pdf"]),
                    L("textbook", f"教材阅读对照：{READINGS[n]}", "https://ocw.mit.edu/courses/res-6-007-signals-and-systems-spring-2011/pages/readings/"),
                ],
                "practice": load_practice(n),
            })
        for aid, atitle, periods in assignments:
            items.append({
                "id": aid, "kind": "assignment", "title": atitle, "periods": periods,
                "pages": [], "videos": [],
                "links": [L("assignments", "官方习题与解答（PDF，26 份）", "https://ocw.mit.edu/courses/res-6-007-signals-and-systems-spring-2011/pages/assignments/")],
                "practice": [],
            })
        if mid == "m5":
            items.append({
                "id": "exam-final", "kind": "exam", "title": "结课考核（限时测验）", "periods": 3,
                "pages": [], "videos": [], "links": [], "practice": [],
            })
        mods.append({"id": mid, "title": mtitle, "items": items})

    course = json.load(open(os.path.join(OUT, "course.json"), encoding="utf8"))
    course["title"] = "MIT 6.007：信号与系统（Signals and Systems）"
    course["titleEn"] = "MIT RES.6-007 Signals and Systems (Spring 2011)"
    course["provider"] = "MIT"
    course["instructors"] = ["Alan V. Oppenheim"]
    course["language"] = "英文视频、中文讲义（可切换英文对照）"
    course["license"] = ("讲义与习题 © MIT OpenCourseWare（Alan V. Oppenheim），CC BY-NC-SA 4.0；"
                         "中文翻译 海纳协会（非官方译文，仅限本校非商业学习交流，版权归原作者）；"
                         "站内 OJ 作业与考核由海纳协会自编；介绍文字 © csdiy.wiki（MIT 许可）")
    course["links"] = [
        L("website", "课程网站 · MIT OCW RES.6-007（站内内容按 2011 年春学者版整理）", "https://ocw.mit.edu/courses/res-6-007-signals-and-systems-spring-2011/"),
        L("video", "视频 · 哔哩哔哩 26 集（中文字幕，与官方讲次一一对应）", BILI),
        L("textbook", "教材 · Signals and Systems (2nd ed.) 阅读对照表", "https://ocw.mit.edu/courses/res-6-007-signals-and-systems-spring-2011/pages/readings/"),
        L("assignments", "作业 · 官方习题与解答（26 份 PDF）", "https://ocw.mit.edu/courses/res-6-007-signals-and-systems-spring-2011/pages/assignments/"),
    ]
    course["modules"] = mods
    with open(os.path.join(OUT, "course.json"), "w", encoding="utf8") as f:
        json.dump(course, f, ensure_ascii=False, indent=1)
        f.write("\n")

    # 页面正文：notes/ -> content/courses/<slug>/；guide 直接从脚本目录拷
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
