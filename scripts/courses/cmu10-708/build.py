#!/usr/bin/env python3
"""生成 content/courses/cmu10-708/course.json（CMU 10-708 概率图模型 站内课）。

数据来源（重跑即重建）：
- 元信息沿用 csdiy 的介绍（intro.community，© csdiy.wiki，MIT）；
- 学期锚点：CMU 10-708 Spring 2019（sailinglab.github.io/pgm-spring-2019，Eric Xing /
  Maruan Pacheco 主讲，讲义笔记（scribe notes）公开成 Markdown）；
- 讲义正文：官方 scribe notes（sailinglab 仓库 _posts/lecture-XX，站内缓存于
  .staging/course-cache/cmu10708/pgm-notes/）+ 官方幻灯片，<id>.md 中文 + <id>.en.md 英文；
- 视频：B 站中英字幕 2020 春合集 BV1k84y1Y7w6（2020 版大纲与 2019 高度重合，
  本文件按主题逐讲映射分 P）为主源；官方 Spring 2019 YouTube 播放列表为英文源；
- 作业条目对应 content/oj/assignments/cmu10-708/（站内 OJ）与官方 HW1–HW4。

用法：python3 scripts/courses/cmu10-708/build.py
      python3 scripts/courses/cmu10-708/build.py --allow-missing-practice   # 中间态
"""

import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "../../.."))
OUT = os.path.join(ROOT, "content/courses/cmu10-708/course.json")
PRACTICE_DIR = os.path.join(HERE, "practice")

SITE = "https://sailinglab.github.io/pgm-spring-2019/"
SCHED = "https://cs.cmu.edu/~epxing/Class/10708-19/lectures"
B20 = "https://www.bilibili.com/video/BV1k84y1Y7w6"
YT19 = "https://www.youtube.com/playlist?list=PLoZgVqqHOumTY2CAQHL45tQp6kmDnDcqn"


def vid(label, p):
    return {"kind": "video", "label": label, "url": f"{B20}?p={p}"}


def yt():
    return {"kind": "video", "label": "官方 2019 春季录像（英文，YouTube 播放列表）", "url": YT19}


def notes(n, label=None):
    return {"kind": "notes", "label": label or f"官方讲义笔记（scribe notes，英文）",
            "url": f"{SITE}notes/lecture-{n:02d}/"}


def load_practice(page_id, missing):
    path = os.path.join(PRACTICE_DIR, page_id + ".json")
    if not os.path.exists(path):
        missing.append(page_id)
        return []
    with open(path, encoding="utf8") as f:
        return json.load(f)


def item(item_id, kind, title, periods, pages, videos, links, practice):
    return {
        "id": item_id, "kind": kind, "title": title, "periods": periods,
        "pages": pages, "videos": videos, "links": links, "practice": practice,
    }


def main():
    allow_missing = "--allow-missing-practice" in sys.argv
    missing = []

    def prac(pid):
        return load_practice(pid, missing)

    modules = []

    # ---------- 模块 1：表示与精确推断 ----------
    m1 = [
        item("guide", "reading", "学习指南：课程怎么学、作业怎么交", 1,
             [{"id": "guide", "title": "学习指南"}],
             [vid("课程导论 · 中英字幕（2020 版第 1 讲）", 1), yt()],
             [
                 {"kind": "website", "label": "官方课程网站（Spring 2019，英文）", "url": SITE},
                 {"kind": "website", "label": "官方课表与幻灯片入口（英文）", "url": SCHED},
                 {"kind": "notes", "label": "参考教材：Koller & Friedman《Probabilistic Graphical Models》相关章节（课程指定读物，英文）", "url": SCHED},
             ],
             []),
        item("intro-gm", "lecture", "讲义 1：概率图模型导论", 2,
             [{"id": "intro-gm", "title": "图模型导论：联合分布的紧凑表示（官方讲义）"}],
             [vid("讲座录像 · 图模型导论（中英字幕）", 1), yt()],
             [
                 notes(1),
                 {"kind": "other", "label": "Jordan：《Graphical Models》综述（英文）", "url": "https://www.cs.cmu.edu/~epxing/Class/10708-17/reading/graphical_model_Jordan.pdf"},
             ],
             prac("intro-gm")),
        item("bayesian-nets", "lecture", "讲义 2：贝叶斯网络与 d-分离", 3,
             [{"id": "bayesian-nets", "title": "有向图模型：贝叶斯网络、I-map 与 d-分离（官方讲义）"}],
             [vid("讲座录像 · 有向图模型（中英字幕）", 3), yt()],
             [
                 notes(2),
                 {"kind": "other", "label": "Koller & Friedman 教材 Ch. 3（课程指定读物，英文）", "url": "https://www.cs.cmu.edu/~epxing/Class/10708-17/readings/Ch%203.pdf"},
             ],
             prac("bayesian-nets")),
        item("markov-random-fields", "lecture", "讲义 3：马尔可夫随机场与 Hammersley-Clifford", 3,
             [{"id": "markov-random-fields", "title": "无向图模型：马尔可夫随机场、团与 Hammersley-Clifford 定理（官方讲义）"}],
             [vid("讲座录像 · 无向图模型（中英字幕）", 2), yt()],
             [
                 notes(3),
                 {"kind": "other", "label": "Koller & Friedman 教材 Ch. 4（课程指定读物，英文）", "url": "http://www.cs.cmu.edu/~epxing/Class/10708-17/readings/Ch%204.pdf"},
             ],
             prac("markov-random-fields")),
        item("a1", "assignment", "作业 1：贝叶斯网络（d-分离判定与联合分布推断）", 4,
             [],
             [],
             [
                 {"kind": "assignments", "label": "官方 HW1（assignment.pdf，英文）", "url": SITE + "assets/assignments/hw1/assignment.pdf"},
             ],
             []),
        item("exact-inference", "lecture", "讲义 4：精确推断（变量消除与信念传播）", 4,
             [{"id": "exact-inference", "title": "因子运算、变量消除、树上的 Sum-Product 与联结树（官方讲义）"}],
             [vid("讲座录像 · 精确推断（中英字幕）", 4), yt()],
             [
                 notes(4),
                 {"kind": "other", "label": "Jordan 教材 Ch. 3–4（课程指定读物，英文）", "url": "https://people.eecs.berkeley.edu/~jordan/prelims/chapter3.pdf"},
                 {"kind": "other", "label": "Minka：《Divergence measures and message passing》（课程指定读物，英文）", "url": "https://www.seas.harvard.edu/courses/cs281/papers/minka-divergence.pdf"},
             ],
             prac("exact-inference")),
        item("a2", "assignment", "作业 2：因子运算、变量消除与树信念传播", 4,
             [],
             [],
             [
                 {"kind": "assignments", "label": "官方 HW2（assignment.pdf，英文）", "url": SITE + "assets/assignments/hw2/assignment.pdf"},
             ],
             []),
    ]
    modules.append({"id": "representation", "title": "模块一：表示与精确推断", "items": m1})

    # ---------- 模块 2：学习与隐变量 ----------
    m2 = [
        item("parameter-learning", "lecture", "讲义 5：参数学习与 EM 算法", 3,
             [{"id": "parameter-learning", "title": "完全观测 MLE / MAP、部分观测与 EM、高斯混合（官方讲义）"}],
             [vid("讲座录像 · 参数估计与 EM（中英字幕）", 5), yt()],
             [
                 notes(5),
                 notes(6, "官方讲义笔记：EM、混合模型与 HMM（同 2019 第 6 讲，英文）"),
                 {"kind": "other", "label": "Borman：《The EM algorithm（短教程）》（英文）", "url": "https://www.cs.utah.edu/~piyush/teaching/EM_algorithm.pdf"},
                 {"kind": "other", "label": "Neal & Hinton：《A view of the EM algorithm》（英文）", "url": "http://www.cs.toronto.edu/~hinton/absps/emk.pdf"},
             ],
             prac("parameter-learning")),
        item("hmm", "lecture", "讲义 6：隐马尔可夫模型（前向-后向与 Viterbi）", 3,
             [{"id": "hmm", "title": "HMM 三问题：前向-后向、Viterbi 与 EM 视角（官方讲义）"}],
             [vid("讲座录像 · HMM 与 CRF 案例（中英字幕）", 6), yt()],
             [
                 notes(10),
                 {"kind": "other", "label": "Jordan 教材 Ch. 14–15（课程指定读物，英文）", "url": "https://people.eecs.berkeley.edu/~jordan/prelims/chapter14.pdf"},
                 {"kind": "other", "label": "Wallach：《Conditional Random Fields – An Introduction》（英文）", "url": "https://people.cs.umass.edu/~wallach/technical_reports/wallach04conditional.pdf"},
             ],
             prac("hmm")),
        item("a3", "assignment", "作业 3：HMM 前向-后向、Viterbi 与高斯混合 EM", 4,
             [],
             [],
             [
                 {"kind": "assignments", "label": "官方 HW3（assignment.pdf，英文）", "url": SITE + "assets/assignments/hw3/assignment.pdf"},
             ],
             []),
    ]
    modules.append({"id": "learning", "title": "模块二：参数学习与隐变量", "items": m2})

    # ---------- 模块 3：近似推断 ----------
    m3 = [
        item("variational-inference", "lecture", "讲义 7：变分推断（ELBO 与平均场）", 3,
             [{"id": "variational-inference", "title": "ELBO、平均场变分推断与坐标上升（官方讲义）"}],
             [vid("讲座录像 · 变分推断（一）（中英字幕）", 7), vid("讲座录像 · 变分推断（二）（中英字幕）", 8), yt()],
             [
                 notes(11),
                 notes(12),
                 {"kind": "other", "label": "Wainwright & Jordan：《Graphical Models…》Sec. 3–4（英文）", "url": "http://www.eecs.berkeley.edu/~wainwrig/Papers/WaiJor08_FTML.pdf"},
             ],
             prac("variational-inference")),
        item("sampling", "lecture", "讲义 8：采样与 MCMC", 3,
             [{"id": "sampling", "title": "蒙特卡洛估计、重要性采样、Metropolis-Hastings 与 Gibbs（官方讲义）"}],
             [vid("讲座录像 · 蒙特卡洛方法（中英字幕）", 9), vid("讲座录像 · 高级 MCMC（中英字幕）", 10), yt()],
             [
                 notes(13),
                 notes(14),
                 {"kind": "other", "label": "Neal：《MCMC using Hamiltonian dynamics》（英文）", "url": "https://arxiv.org/pdf/1206.1901.pdf"},
                 {"kind": "other", "label": "MacKay 教材 Ch. 29（课程指定读物，英文）", "url": "http://www.inference.phy.cam.ac.uk/itprnn/book.pdf"},
             ],
             prac("sampling")),
        item("a4", "assignment", "作业 4：近似推断（Gibbs 采样与平均场 ELBO）", 4,
             [],
             [],
             [
                 {"kind": "assignments", "label": "官方 HW4（assignment.pdf，英文）", "url": SITE + "assets/assignments/hw4/assignment.pdf"},
             ],
             []),
    ]
    modules.append({"id": "approximate", "title": "模块三：近似推断", "items": m3})

    # ---------- 模块 4：深度生成模型与结课考核 ----------
    m4 = [
        item("deep-generative-models", "lecture", "讲义 9：深度生成模型与概率视角", 3,
             [{"id": "deep-generative-models", "title": "Wake-Sleep、VAE、GAN、流模型与 Score-Based 联系（官方讲义）"}],
             [vid("讲座录像 · 深度生成模型（一）（中英字幕）", 12), vid("讲座录像 · 深度生成模型（二）（中英字幕）", 13), yt()],
             [
                 notes(17),
                 notes(18),
                 paper_gan := {"kind": "other", "label": "论文：Auto-Encoding Variational Bayes（VAE，英文）", "url": "https://arxiv.org/abs/1312.6114"},
                 {"kind": "other", "label": "论文：Generative Adversarial Nets（英文）", "url": "http://papers.nips.cc/paper/5423-generative-adversarial-nets"},
             ],
             prac("deep-generative-models")),
        item("exam-final", "exam", "结课考核（限时测验）", 3, [], [], [], []),
    ]
    modules.append({"id": "dgm-final", "title": "模块四：深度生成模型与结课考核", "items": m4})

    old = json.load(open(OUT, encoding="utf8"))
    course = {
        "format": "hiana-course@1",
        "slug": "cmu10-708",
        "title": "CMU 10-708：概率图模型（Probabilistic Graphical Models）",
        "titleEn": "CMU 10-708: Probabilistic Graphical Models",
        "category": old.get("category", "机器学习进阶"),
        "provider": "CMU",
        "instructors": ["Eric Xing", "Maruan Pacheco", "Matt Gormley"],
        "language": "Python",
        "prerequisites": "概率统计、线性代数、机器学习基础（如 10-601 / CS229），建议先修深度学习",
        "difficulty": 5,
        "hours": "80 小时",
        "summary": old.get("summary", ""),
        "tags": ["概率图模型", "机器学习", "贝叶斯网络", "变分推断"],
        "license": "官方讲义笔记、幻灯片与作业 © CMU 10-708 课程组（sailinglab.github.io，仅供学习交流使用）；站内中文翻译 海纳协会（机器辅助翻译、非官方、仅供内部学习交流）；介绍文字 © csdiy.wiki（MIT 许可）",
        "mapBiome": "autumn",
        "intro": old.get("intro", {}),
        "links": [
            {"kind": "website", "label": "课程网站（Spring 2019）", "url": SITE},
            {"kind": "video", "label": "视频 · B 站 2020 春中英字幕合集（28 分 P）", "url": B20},
            {"kind": "video", "label": "视频 · 官方 Spring 2019 YouTube 播放列表（英文）", "url": YT19},
            {"kind": "assignments", "label": "作业（官方 HW1–HW4）", "url": SITE + "assets/assignments/hw1/assignment.pdf"},
        ],
        "modules": modules,
    }
    with open(OUT, "w", encoding="utf8") as f:
        json.dump(course, f, ensure_ascii=False, indent=1)
    n_items = sum(len(m["items"]) for m in modules)
    n_practice = sum(len(it.get("practice", [])) for m in modules for it in m["items"])
    periods_total = sum(it["periods"] for m in modules for it in m["items"])
    print("course.json 已生成：", len(modules), "个模块，", n_items, "个条目，", n_practice, "道练手题，总课时", periods_total)
    if missing:
        print("缺练手题文件的页面：", ", ".join(missing))
        if not allow_missing:
            raise SystemExit("练手题未齐，先补齐或用 --allow-missing-practice")


if __name__ == "__main__":
    main()
