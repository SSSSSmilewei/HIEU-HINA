# -*- coding: utf-8 -*-
"""CS188（sp26）课程结构数据：周次、讲座、页面、视频、讨论课、项目。

数据来源：官方课表 https://inst.eecs.berkeley.edu/~cs188/sp26/（2026 春，Dan Klein、
Stuart Russell 主讲；2026 年 5 月结课，站点已归档）。

讲义正文：官方教科书 BerkeleyAI/textbook（CC BY-SA 4.0），按官方课表的 Readings
栏把章节分配到各讲。页 id 用 tb-<章>-<节>，如 tb-1-4 = 第 1 章第 4 节。

视频：B 站中英字幕源（sp24 全套 BV1F1qpYwEgy、sp23 全套 BV1cc411g7CM——sp26 的
CSP 两讲在 sp24 里没有，用 sp23 的；其余按主题对应 sp24 的讲次）+ 官方 YouTube。
视频学期和讲义学期不同：sp26 课表顺序和 sp24 高度一致，CSP 用 sp23；学习指南里
说明了对应关系。
"""

SP26 = "https://inst.eecs.berkeley.edu/~cs188/sp26"
TB = "https://inst.eecs.berkeley.edu/~cs188/textbook"
SP24_BV = "BV1F1qpYwEgy"   # 【人工智能导论 CS188 2024】伯克利—中英字幕（27 讲）
SP23_BV = "BV1cc411g7CM"   # [CS188 SP23]（29 讲，含 CSP 两讲）
BILI = "https://www.bilibili.com/video/{bv}/?p={p}"


def bili24(p, label):
    return {"kind": "video", "label": f"哔哩哔哩：中英字幕（2024 春季，{label}）", "url": BILI.format(bv=SP24_BV, p=p)}


def bili23(p, label):
    return {"kind": "video", "label": f"哔哩哔哩：中英字幕（2023 春季，{label}）", "url": BILI.format(bv=SP23_BV, p=p)}


def yt(url, label="YouTube：官方视频（2026 春季）"):
    return {"kind": "video", "label": label, "url": url}


def slides(n):
    return {"kind": "slides", "label": "幻灯片（官方，英文）", "url": f"{SP26}/assets/lectures/cs188-sp26-lec{n:02d}.pdf"}


def disc_links(n, topic):
    return [
        {"kind": "notes", "label": f"官方讨论课 {n} 工作纸：{topic}（PDF，英文）",
         "url": f"{SP26}/assets/discussions/cs188-sp26-disc{n:02d}.pdf"},
        {"kind": "other", "label": f"官方讨论课 {n} 参考答案（PDF，英文）",
         "url": f"{SP26}/assets/discussions/cs188-sp26-disc{n:02d}-sols.pdf"},
    ]


# 每讲的官方 YouTube「Video」链接（课表里抄的；None 表示该讲只有 Recording）
LECTURES = [
    dict(n=1, id="lec01", title="第 1 讲：人工智能、智能体与环境",
         en="Intro, Agents, and Environments", pages=[("tb-1-1", "1.1 智能体")],
         videos=[bili24(1, "LEC01 Intro to AI, Rational Agents"),
                 yt("https://www.youtube.com/watch?v=16Dir4QqCUg")],
         readings=[("search/agents", "官方教科书 1.1 Agents")], periods=2),
    dict(n=2, id="lec02", title="第 2 讲：无信息搜索",
         en="Uninformed Search",
         pages=[("tb-1-2", "1.2 状态空间与搜索问题"), ("tb-1-3", "1.3 无信息搜索")],
         videos=[bili24(2, "LEC02 State Spaces, Uninformed Search"),
                 yt("https://www.youtube.com/watch?v=-Xx0QSFYfIQ")],
         readings=[("search/state", "官方教科书 1.2 State Spaces and Search Problems"),
                   ("search/uninformed", "官方教科书 1.3 Uninformed Search")], periods=2),
    dict(n=3, id="lec03", title="第 3 讲：A* 搜索与启发式函数",
         en="A* Search and Heuristics", pages=[("tb-1-4", "1.4 有信息搜索")],
         videos=[bili24(3, "LEC03 Informed Search, A*, Heuristics"),
                 yt("https://www.youtube.com/watch?v=Mlwrx7hbKPs")],
         readings=[("search/informed", "官方教科书 1.4 Informed Search")], periods=2),
    dict(n=4, id="lec04", title="第 4 讲：局部搜索",
         en="Local Search",
         pages=[("tb-1-5", "1.5 局部搜索"), ("tb-1-6", "1.6 本章小结")],
         videos=[bili24(4, "LEC04 Local Search"),
                 yt("https://youtu.be/oDdDycxGdAk", "YouTube：官方录像（2026 春季）")],
         readings=[("search/local", "官方教科书 1.5 Local Search")], periods=2),
    dict(n=5, id="lec05", title="第 5 讲：约束满足问题（一）",
         en="CSPs I",
         pages=[("tb-2-1", "2.1 约束满足问题"), ("tb-2-2", "2.2 求解约束满足问题"), ("tb-2-3", "2.3 约束传播")],
         videos=[bili23(8, "Lecture 7 CSPs"), yt("https://www.youtube.com/watch?v=81z2ANjQcH4")],
         readings=[("csp/csps", "官方教科书 2.1 Constraint Satisfaction Problems"),
                   ("csp/solving", "官方教科书 2.2 Solving CSPs"),
                   ("csp/filtering", "官方教科书 2.3 Filtering")], periods=2),
    dict(n=6, id="lec06", title="第 6 讲：约束满足问题（二）",
         en="CSPs II",
         pages=[("tb-2-4", "2.4 排序"), ("tb-2-5", "2.5 局部搜索"), ("tb-2-6", "2.6 本章小结")],
         videos=[bili23(9, "Lecture 8 CSPs II"), yt("https://www.youtube.com/watch?v=_DXf6oaknHw")],
         readings=[("csp/ordering", "官方教科书 2.4 Ordering"),
                   ("csp/local-search", "官方教科书 2.5 Local Search")], periods=2),
    dict(n=7, id="lec07", title="第 7 讲：博弈树（一）：极大极小与剪枝",
         en="Game Trees I", pages=[("tb-3-1", "3.1 博弈"), ("tb-3-2", "3.2 极大极小算法")],
         videos=[bili24(5, "LEC05 Games: Trees, Minimax, Pruning"),
                 yt("https://www.youtube.com/watch?v=v6RgZBjc8og")],
         readings=[("games/games", "官方教科书 3.1 Games"), ("games/minimax", "官方教科书 3.2 Minimax")], periods=2),
    dict(n=8, id="lec08", title="第 8 讲：博弈树（二）：期望极大与蒙特卡洛树搜索",
         en="Game Trees II",
         pages=[("tb-3-3", "3.3 期望极大"), ("tb-3-4", "3.4 一般博弈"),
                ("tb-3-5", "3.5 蒙特卡洛树搜索"), ("tb-3-6", "3.6 本章小结")],
         videos=[bili24(6, "LEC06 Expectimax, Monte Carlo Tree Search"),
                 yt("https://youtu.be/KOiEOXi_THY", "YouTube：官方录像（2026 春季）")],
         readings=[("games/expectimax", "官方教科书 3.3 Expectimax"),
                   ("games/general", "官方教科书 3.4 General Games"),
                   ("games/monte-carlo", "官方教科书 3.5 Monte Carlo Tree Search")], periods=2),
    dict(n=9, id="lec09", title="第 9 讲：马尔可夫决策过程（一）",
         en="MDPs I",
         pages=[("tb-4-1", "4.1 马尔可夫决策过程"), ("tb-4-2", "4.2 求解马尔可夫决策过程")],
         videos=[bili24(17, "LEC17 MDPs: States, Values, Policies, Q-values"),
                 yt("https://www.youtube.com/watch?v=4LW3H_Jinr4")],
         readings=[("mdp/markov-decision-processes", "官方教科书 4.1 Markov Decision Processes"),
                   ("mdp/solve", "官方教科书 4.2 Solving MDPs")], periods=2),
    dict(n=10, id="lec10", title="第 10 讲：马尔可夫决策过程（二）",
         en="MDPs II", pages=[("tb-4-3", "4.3 值迭代"), ("tb-4-4", "4.4 策略迭代"), ("tb-4-5", "4.5 本章小结")],
         videos=[bili24(18, "LEC18 MDPs: Dynamic Programming"),
                 yt("https://www.youtube.com/watch?v=ZToWj64rxvQ")],
         readings=[("mdp/value-iteration", "官方教科书 4.3 Value Iteration"),
                   ("mdp/policies-iteration", "官方教科书 4.4 Policy Iteration")], periods=2),
    dict(n=11, id="lec11", title="第 11 讲：强化学习（一）",
         en="RL I", pages=[("tb-5-1", "5.1 强化学习"), ("tb-5-2", "5.2 基于模型的学习"), ("tb-5-3", "5.3 无模型学习")],
         videos=[bili24(24, "LEC24 RL: Reinforcement Learning I"),
                 yt("https://www.youtube.com/watch?v=TiXS7vROBEg")],
         readings=[("rl/rl", "官方教科书 5.1 Reinforcement Learning"),
                   ("rl/mbl", "官方教科书 5.2 Model-Based Learning"),
                   ("rl/mfl", "官方教科书 5.3 Model-Free Learning")], periods=2),
    dict(n=12, id="lec12", title="第 12 讲：强化学习（二）",
         en="RL II", pages=[("tb-5-4", "5.4 探索与利用"), ("tb-5-5", "5.5 本章小结")],
         videos=[bili24(25, "LEC25 RL: Reinforcement Learning II"),
                 yt("https://www.youtube.com/watch?v=XafrqwHfBKE")],
         readings=[("rl/eae", "官方教科书 5.4 Exploration and Exploitation")], periods=2),
    dict(n=13, id="lec13", title="第 13 讲：概率",
         en="Probability", pages=[("tb-6-1", "6.1 概率论速览"), ("tb-6-2", "6.2 概率推理")],
         videos=[bili24(10, "LEC10 Intro to Probability"),
                 yt("https://www.youtube.com/watch?v=sMNbLXsvRig")],
         readings=[("bayes-nets/probability", "官方教科书 6.1 Probability Rundown"),
                   ("bayes-nets/inference", "官方教科书 6.2 Probabilistic Inference")], periods=2),
    dict(n=14, id="lec14", title="第 14 讲：贝叶斯网络",
         en="Bayes Nets",
         pages=[("tb-6-3", "6.3 贝叶斯网络的表示"), ("tb-6-4", "6.4 贝叶斯网络的结构"), ("tb-6-5", "6.5 D-分离")],
         videos=[bili24(11, "LEC11 Bayes Nets"), yt("https://www.youtube.com/watch?v=T4l6ltMMcec")],
         readings=[("bayes-nets/representation", "官方教科书 6.3 Bayesian Network Representation"),
                   ("bayes-nets/structure", "官方教科书 6.4 Structure of Bayes Nets"),
                   ("bayes-nets/d-separation", "官方教科书 6.5 D-Separation")], periods=2),
    dict(n=15, id="lec15", title="第 15 讲：贝叶斯网络：精确推理",
         en="Bayes Nets: Exact Inference", pages=[("tb-6-6", "6.6 贝叶斯网络中的精确推理")],
         videos=[bili24(12, "LEC12 Bayes Nets: Inference"),
                 yt("https://www.youtube.com/watch?v=A1hYXGAUdmU")],
         readings=[("bayes-nets/elimination", "官方教科书 6.6 Exact Inference in Bayes Nets")], periods=2),
    dict(n=16, id="lec16", title="第 16 讲：贝叶斯网络：采样",
         en="Bayes Nets: Sampling",
         pages=[("tb-6-7", "6.7 贝叶斯网络中的近似推理：采样"), ("tb-6-8", "6.8 本章小结")],
         videos=[bili24(13, "LEC13 Bayes Nets: Sampling"),
                 yt("https://www.youtube.com/watch?v=kGngCS-1kjU")],
         readings=[("bayes-nets/approximate", "官方教科书 6.7 Approximate Inference: Sampling")], periods=2),
    dict(n=17, id="lec17", title="第 17 讲：马尔可夫模型与隐马尔可夫模型",
         en="Markov Models & HMMs",
         pages=[("tb-8-1", "8.1 马尔可夫模型"), ("tb-8-2", "8.2 隐马尔可夫模型"), ("tb-8-3", "8.3 维特比算法")],
         videos=[bili24(14, "LEC14 HMMs: Markov Chains, HMMs"),
                 yt("https://www.youtube.com/watch?v=eCZLhZu_U1I")],
         readings=[("hmms/markov", "官方教科书 8.1 Markov Models"),
                   ("hmms/hmm", "官方教科书 8.2 Hidden Markov Models"),
                   ("hmms/viterbi", "官方教科书 8.3 The Viterbi Algorithm")], periods=2),
    dict(n=18, id="lec18", title="第 18 讲：动态贝叶斯网络与粒子滤波",
         en="Dynamic Bayes Nets and Particle Filtering",
         pages=[("tb-8-4", "8.4 粒子滤波"), ("tb-8-5", "8.5 本章小结")],
         videos=[bili24(15, "LEC15 Forward & Viterbi, DBN, Particle Filtering"),
                 yt("https://www.youtube.com/watch?v=pNam9hbwg4g")],
         readings=[("hmms/particle-filtering", "官方教科书 8.4 Particle Filtering")], periods=2),
    dict(n=19, id="lec19", title="第 19 讲：理性决策：效用、决策网络与信息价值",
         en="Rational Decisions",
         pages=[("tb-7-1", "7.1 效用"), ("tb-7-2", "7.2 决策网络"), ("tb-7-3", "7.3 完美信息的价值")],
         videos=[bili24(16, "LEC16 Utility, Decision Networks, VPI"),
                 yt("https://www.youtube.com/watch?v=19sr7yKV56I")],
         readings=[("vpis/utilities", "官方教科书 7.1 Utilities"),
                   ("vpis/decision-networks", "官方教科书 7.2 Decision Networks"),
                   ("vpis/vpi", "官方教科书 7.3 The Value of Perfect Information")], periods=2),
    dict(n=20, id="lec20", title="第 20 讲：机器学习（一）：决策树与线性回归",
         en="ML I: Decision Trees and Linear Regression",
         pages=[("tb-9-1", "9.1 机器学习"), ("tb-9-5", "9.5 线性回归")],
         videos=[bili24(19, "LEC19 ML: Machine Learning I"),
                 yt("https://youtu.be/pJlRSx9INkI", "YouTube：官方录像（2026 春季）")],
         readings=[("ml/machine-learning", "官方教科书 9.1 Machine Learning"),
                   ("ml/linear-regression", "官方教科书 9.5 Linear Regression")], periods=2),
    dict(n=21, id="lec21-22", title="第 21–22 讲：机器学习（二）：朴素贝叶斯与贝叶斯学习",
         en="ML II: Naive Bayes and Bayesian Learning", pages=[("tb-9-2", "9.2 朴素贝叶斯")],
         videos=[bili24(20, "LEC20 ML: Machine Learning II"),
                 yt("https://www.youtube.com/watch?v=1nOb0vwWkAE")],
         readings=[("ml/naive-bayes", "官方教科书 9.2 Naive Bayes")], periods=4),
    dict(n=23, id="lec23", title="第 23 讲：深度学习：感知机与神经网络",
         en="Deep Learning: Perceptrons and Neural Networks",
         pages=[("tb-9-3", "9.3 感知机"), ("tb-9-4", "9.4 二分类感知机"), ("tb-9-6", "9.6 优化"),
                ("tb-9-7", "9.7 逻辑回归"), ("tb-9-8", "9.8 多分类逻辑回归"), ("tb-9-9", "9.9 神经网络：动机")],
         videos=[bili24(22, "LEC22 ML: Neural Networks"),
                 yt("https://www.youtube.com/watch?v=UNr9gHyOnWA")],
         readings=[("ml/perceptrons", "官方教科书 9.3 Perceptron"),
                   ("ml/binary", "官方教科书 9.4 Binary Perceptron"),
                   ("ml/optimization", "官方教科书 9.6 Optimization"),
                   ("ml/logistic", "官方教科书 9.7 Logistic Regression"),
                   ("ml/multi-class-logistic", "官方教科书 9.8 Multi-Class Logistic Regression"),
                   ("ml/motivation", "官方教科书 9.9 Neural Networks: Motivation")], periods=2),
    dict(n=24, id="lec24", title="第 24 讲：大语言模型（一）：语言模型",
         en="LLMs I: Language Models", pages=[("lec24", "讲义导读（协会编写）")],
         videos=[bili24(27, "LEC27 Large Language Models"),
                 yt("https://www.youtube.com/watch?v=svW3I0cqfpw")],
         readings=[], periods=2, optional=True),
    dict(n=25, id="lec25", title="第 25 讲：大语言模型（二）：微调与对齐",
         en="LLMs II: Fine-Tuning and Aligning", pages=[("lec25", "讲义导读（协会编写）")],
         videos=[bili24(27, "LEC27 Large Language Models"),
                 yt("https://youtu.be/BCYCSftZL94", "YouTube：官方录像（2026 春季）")],
         readings=[], periods=2, optional=True),
    dict(n=26, id="lec26", title="第 26 讲：应用：全球核监测中的 AI",
         en="Application: AI for Global Nuclear Monitoring", pages=[("lec26", "讲义导读（协会编写）")],
         videos=[yt("https://youtu.be/H5AQ5s-n0ck", "YouTube：官方录像（2026 春季）")],
         readings=[], periods=2, optional=True),
    dict(n=27, id="lec27", title="第 27 讲：AI 安全",
         en="AI Safety", pages=[("lec27", "讲义导读（协会编写）")],
         videos=[bili24(26, "LEC26 AI Existential Safety"),
                 yt("https://youtu.be/rsVdDcN9peQ", "YouTube：官方录像（2026 春季）")],
         readings=[], periods=2, optional=True),
    dict(n=28, id="lec28", title="第 28 讲：结语",
         en="Further Thoughts", pages=[("lec28", "讲义导读（协会编写）")],
         videos=[yt("https://youtu.be/8MfpGWBe2tU", "YouTube：官方录像（2026 春季）")],
         readings=[], periods=2, optional=True),
]

# 官方课表里的讨论课（周次、编号、主题、对应的讨论课视频合集）
DISCUSSIONS = [
    (3, 1, "搜索"),
    (4, 2, "约束满足问题"),
    (5, 3, "博弈树"),
    (6, 4, "马尔可夫决策过程"),
    (7, 5, "强化学习"),
    (8, 6, "概率与贝叶斯网络"),
    (9, 7, "贝叶斯网络：推理与采样"),
    (11, 8, "HMM、动态贝叶斯网络与粒子滤波"),
    (12, 9, "信息价值"),
    (13, 10, "朴素贝叶斯"),
    (14, 11, "深度学习"),
]

DISC_TOPICS = dict((d[1], d[2]) for d in DISCUSSIONS)
DISC_VIDEOS = {
    1: "PLp8QV47qJEg7YElaVxVC1LhD-THpGCUkw", 2: "PLp8QV47qJEg40_abgeF6j-SsVirPL8ybH",
    3: "PLp8QV47qJEg7zq86VPzCRa0bLgIRxSb2w", 4: "PLp8QV47qJEg6fl7wlML6-1zoaENqU6J9R",
    5: "PLp8QV47qJEg70Qjh5v9djygB2wBOZ6nhg", 6: "PLp8QV47qJEg6UNR28A6dXAHrG7Swqlwtl",
    7: "PLp8QV47qJEg4aHUl656RzNNp01xJWMOaX", 8: "PLp8QV47qJEg5k-qfJ2yJllVvOkvynnh3A",
    9: "PLp8QV47qJEg5Oa65tmgsXLbeMI3Bgc-JW", 10: "PLp8QV47qJEg6nK60vejxWpFQNW8fIx2j_",
    11: "PLp8QV47qJEg55tVExgnBNPYEUoUeEUGlV",
}

# 项目：周次、条目 id、标题、官方页面、OJ 作业包 id（None = 不做站内判题）
PROJECTS = [
    dict(week=1, id="proj0", title="项目 0：开发环境与 Python 热身（选做）",
         en="Project 0: IDE / Terminal Workflow, Python Basics", url=f"{SP26}/projects/proj0/", oj=None, optional=True),
    dict(week=2, id="proj1-search", title="项目 1：搜索（吃豆人）",
         en="Project 1: Search", url=f"{SP26}/projects/proj1/", oj="proj1-search", optional=False),
    dict(week=4, id="proj2-multiagent", title="项目 2：多智能体搜索",
         en="Project 2: Multi-Agent Search", url=f"{SP26}/projects/proj2/", oj="proj2-multiagent", optional=False),
    dict(week=6, id="proj3-rl", title="项目 3：强化学习",
         en="Project 3: Reinforcement Learning", url=f"{SP26}/projects/proj3/", oj="proj3-rl", optional=False),
    dict(week=9, id="proj4-tracking", title="项目 4：贝叶斯网络与隐马尔可夫模型（捉鬼）",
         en="Project 4: Ghostbusters", url=f"{SP26}/projects/proj4/", oj="proj4-tracking", optional=False),
    dict(week=13, id="proj5", title="项目 5：机器学习（选做，本地完成）",
         en="Project 5: Machine Learning", url=f"{SP26}/projects/proj5/", oj=None, optional=True),
]

# 周次 → 模块标题（官方课表 17 周；第 10 周春假、第 16 周 RRR、第 17 周期末不单列条目）
WEEKS = {
    1: "第 1 周：欢迎、无信息搜索", 2: "第 2 周：A* 搜索、局部搜索", 3: "第 3 周：约束满足问题（一）",
    4: "第 4 周：约束满足问题（二）、博弈树（一）", 5: "第 5 周：博弈树（二）、MDP（一）",
    6: "第 6 周：MDP（二）、强化学习（一）", 7: "第 7 周：强化学习（二）、概率", 8: "第 8 周：期中、贝叶斯网络",
    9: "第 9 周：贝叶斯网络：推理", 11: "第 11 周：理性决策、机器学习（一）",
    12: "第 12 周：机器学习（二）", 13: "第 13 周：深度学习", 14: "第 14 周：大语言模型",
    15: "第 15 周：AI 应用与安全", 17: "第 17 周：结课测验",
}

# 教科书章节映射：<目录>/<文件> → (章, 节, 中文标题)
CHAPTERS = dict(search=1, csp=2, games=3, mdp=4, rl=5, **{"bayes-nets": 6}, vpis=7, hmms=8, ml=9)
SECTION_TITLES = {
    ("search", "agents"): "1.1 智能体", ("search", "state"): "1.2 状态空间与搜索问题",
    ("search", "uninformed"): "1.3 无信息搜索", ("search", "informed"): "1.4 有信息搜索",
    ("search", "local"): "1.5 局部搜索", ("search", "summary"): "1.6 本章小结",
    ("csp", "csps"): "2.1 约束满足问题", ("csp", "solving"): "2.2 求解约束满足问题",
    ("csp", "filtering"): "2.3 约束传播", ("csp", "ordering"): "2.4 排序",
    ("csp", "local-search"): "2.5 局部搜索", ("csp", "summary"): "2.6 本章小结",
    ("games", "games"): "3.1 博弈", ("games", "minimax"): "3.2 极大极小算法",
    ("games", "expectimax"): "3.3 期望极大", ("games", "general"): "3.4 一般博弈",
    ("games", "monte-carlo"): "3.5 蒙特卡洛树搜索", ("games", "summary"): "3.6 本章小结",
    ("mdp", "markov-decision-processes"): "4.1 马尔可夫决策过程", ("mdp", "solve"): "4.2 求解马尔可夫决策过程",
    ("mdp", "value-iteration"): "4.3 值迭代", ("mdp", "policies-iteration"): "4.4 策略迭代",
    ("mdp", "summary"): "4.5 本章小结",
    ("rl", "rl"): "5.1 强化学习", ("rl", "mbl"): "5.2 基于模型的学习", ("rl", "mfl"): "5.3 无模型学习",
    ("rl", "eae"): "5.4 探索与利用", ("rl", "summary"): "5.5 本章小结",
    ("bayes-nets", "probability"): "6.1 概率论速览", ("bayes-nets", "inference"): "6.2 概率推理",
    ("bayes-nets", "representation"): "6.3 贝叶斯网络的表示", ("bayes-nets", "structure"): "6.4 贝叶斯网络的结构",
    ("bayes-nets", "d-separation"): "6.5 D-分离", ("bayes-nets", "elimination"): "6.6 贝叶斯网络中的精确推理",
    ("bayes-nets", "approximate"): "6.7 贝叶斯网络中的近似推理：采样", ("bayes-nets", "summary"): "6.8 本章小结",
    ("vpis", "utilities"): "7.1 效用", ("vpis", "decision-networks"): "7.2 决策网络",
    ("vpis", "vpi"): "7.3 完美信息的价值",
    ("hmms", "markov"): "8.1 马尔可夫模型", ("hmms", "hmm"): "8.2 隐马尔可夫模型",
    ("hmms", "viterbi"): "8.3 维特比算法", ("hmms", "particle-filtering"): "8.4 粒子滤波",
    ("hmms", "summary"): "8.5 本章小结",
    ("ml", "machine-learning"): "9.1 机器学习", ("ml", "naive-bayes"): "9.2 朴素贝叶斯",
    ("ml", "perceptrons"): "9.3 感知机", ("ml", "binary"): "9.4 二分类感知机",
    ("ml", "linear-regression"): "9.5 线性回归", ("ml", "optimization"): "9.6 优化",
    ("ml", "logistic"): "9.7 逻辑回归", ("ml", "multi-class-logistic"): "9.8 多分类逻辑回归",
    ("ml", "motivation"): "9.9 神经网络：动机",
}

EXAM_FINAL_ITEM = "exam-final"
