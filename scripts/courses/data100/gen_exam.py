"""生成 data100 结课限时考核 content/exams/data100-final.json（hiana-exam@1）。

20 题 × 5 分 = 100 分，覆盖课程的五个单元（数据整理、可视化与抽样、回归建模、推断与 SQL、
分类与无监督）。全部数值答案由本脚本用 Python 实算后写入；scripts/courses/data100/verify_exam.py
独立复算校验。

题型字段形状（src/shared/exam.ts）：
  choice = choices + answer（下标）；multi = choices + answers（下标数组）；text = accept（数组，无 answer）。

用法（仓库根）：python3 scripts/courses/data100/gen_exam.py
"""

import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "../../.."))
OUT = os.path.join(ROOT, "content/exams/data100-final.json")


def q_choice(qid, prompt, choices, answer, explain):
    assert 0 <= answer < len(choices)
    return {"id": qid, "type": "choice", "prompt": prompt, "choices": choices,
            "answer": answer, "points": 5, "explain": explain}


def q_multi(qid, prompt, choices, answers, explain):
    assert all(0 <= a < len(choices) for a in answers)
    return {"id": qid, "type": "multi", "prompt": prompt, "choices": choices,
            "answers": sorted(answers), "points": 5, "explain": explain}


def q_text(qid, prompt, accept, explain):
    return {"id": qid, "type": "text", "prompt": prompt, "accept": accept,
            "points": 5, "explain": explain}


# ================================================================ 数值题实算

import itertools
import statistics

# Q2：正则捕获组
m = re.search(r"[A-Za-z]+(\d+)", "abc123def456")
assert m is not None
REGEX_CAPTURE = m.group(1)

# Q7：两个公平骰子点数和为 7 的概率
DICE_7 = sum(1 for a in range(1, 7) for b in range(1, 7) if a + b == 7) / 36

# Q9：简单线性回归斜率（x=1..4, y=2,4,6,8）
XS = [1, 2, 3, 4]
YS = [2, 4, 6, 8]
mx, my = sum(XS) / 4, sum(YS) / 4
SLOPE = sum((x - mx) * (y - my) for x, y in zip(XS, YS)) / sum((x - mx) ** 2 for x in XS)
INTERCEPT = my - SLOPE * mx

# Q10：残差
RESIDUAL = 5 - 4.5

# Q13：样本均值的标准差 σ/√n
SE_MEAN = 10 / 100 ** 0.5

# Q15：SQL GROUP BY 结果
ORDERS = [("alice", 30), ("bob", 10), ("alice", 20), ("carol", 40), ("bob", 5)]
SQL_ROWS = sorted((c, sum(a for cc, a in ORDERS if cc == c)) for c in {c for c, _ in ORDERS})

# Q16：SQL COUNT
SQL_COUNT = sum(1 for _, a in ORDERS if a >= 20)

# Q17：查准率
TP, FP, FN, TN = 30, 10, 20, 40
PRECISION = TP / (TP + FP)
RECALL = TP / (TP + FN)
ACCURACY = (TP + TN) / (TP + FP + FN + TN)
F1 = 2 * PRECISION * RECALL / (PRECISION + RECALL)

# Q19：PCA 方差解释占比（λ = 9, 3）
L1, L2 = 9.0, 3.0
VAR_RATIO = L1 / (L1 + L2)

assert REGEX_CAPTURE == "123"
assert abs(DICE_7 - 1 / 6) < 1e-12
assert abs(SLOPE - 2) < 1e-12 and abs(INTERCEPT) < 1e-12
assert abs(SE_MEAN - 1) < 1e-12
assert SQL_ROWS == [("alice", 50), ("bob", 15), ("carol", 40)] and SQL_COUNT == 3
assert abs(PRECISION - 0.75) < 1e-12 and abs(RECALL - 0.6) < 1e-12 and abs(ACCURACY - 0.7) < 1e-12
assert abs(F1 - 2 * 0.75 * 0.6 / 1.35) < 1e-12
assert abs(VAR_RATIO - 0.75) < 1e-12


def fmt(x, nd=6):
    return f"{x:.{nd}f}".rstrip("0").rstrip(".")


sections = [
    {
        "title": "一、数据整理与正则表达式（第 1—6 讲）",
        "intro": "",
        "questions": [
            q_choice(
                "q1-lifecycle",
                "数据科学生命周期（data science lifecycle）的合理推进顺序是？",
                [
                    "提出问题 → 收集与清洗数据 → 探索性分析与可视化 → 建模与推断 → 通信与决策",
                    "建模与推断 → 提出问题 → 收集与清洗数据 → 探索性分析 → 通信与决策",
                    "收集与清洗数据 → 提出问题 → 建模与推断 → 探索性分析 → 通信与决策",
                    "探索性分析 → 收集与清洗数据 → 提出问题 → 建模与推断 → 通信与决策",
                ],
                0,
                "课程第 1 讲的口径：一切从问题出发，先数据后模型，最后把结论传达给决策者。",
            ),
            q_text(
                "q2-regex",
                "用正则表达式 `[A-Za-z]+(\\d+)` 去匹配字符串 `abc123def456`，"
                "第一次匹配到的**捕获组**内容是什么？（只填捕获组本身）",
                [REGEX_CAPTURE],
                "`[A-Za-z]+` 先吃掉 `abc`，`(\\d+)` 捕获紧随其后的连续数字 `123`；第二次匹配才是 `456`。",
            ),
            q_choice(
                "q3-granularity",
                "一份按「日」记录的销售额数据被汇总成「周」销售额。关于这次聚合，下列说法正确的是？",
                [
                    "数据粒度变粗，数据行数变少，丢失了周内的日间波动信息",
                    "数据粒度变细，数据行数变多，保留了更多细节",
                    "数据粒度不变，只是换了个列名",
                    "这是子集选取（subsetting），不是聚合（aggregation）",
                ],
                0,
                "按周汇总是典型的聚合操作：粒度从日变粗到周，行数减少，日间差异被加总抹平。",
            ),
            q_choice(
                "q4-missing",
                "某数据集的 `age` 列约有 1% 缺失，且缺失与否与年龄大小无关（完全随机缺失）。"
                "下列处理方式中，最不可能严重扭曲后续分析的是？",
                [
                    "直接删除含缺失值的整行记录",
                    "用该列的中位数做插补（imputation）",
                    "把缺失值当作 0 参与计算",
                    "丢弃整个 age 列",
                ],
                1,
                "完全随机缺失时，删行通常也可接受，但用中位数插补既保留样本量又稳健；"
                "把缺失当 0 会把均值/回归严重拉偏，整列丢弃则浪费了 99% 的观测。",
            ),
        ],
    },
    {
        "title": "二、可视化与抽样（第 7—9 讲）",
        "intro": "",
        "questions": [
            q_choice(
                "q5-histogram",
                "对同一份数据画直方图，把箱（bin）宽度取得非常大时，效果是？",
                [
                    "分布形态被过度平滑，局部结构（多峰、偏斜）看不出来",
                    "每个箱里只有一两个观测，直方图碎成锯齿",
                    "直方图与箱宽无关",
                    "纵轴含义从计数变成了密度",
                ],
                0,
                "箱太宽 → 过度平滑；箱太窄 → 过度拟合噪声。纵轴是计数还是密度由 norm 参数决定，与箱宽无关。",
            ),
            q_choice(
                "q6-sampling",
                "调查机构只在本市三家高档商场门口随机拦访路人做消费调查。这种抽样最典型的问题是？",
                [
                    "便利样本带来的选择偏差（只覆盖了逛高档商场的人群）",
                    "样本量太小，中心极限定理失效",
                    "无响应偏差（nonresponse bias）",
                    "抽样框与目标总体完全一致，没有问题",
                ],
                0,
                "「在哪抽」决定了谁能进入样本：这种非概率抽样的覆盖面有系统性偏斜，属于选择偏差；"
                "样本量与无响应是另外的问题，题干未体现。",
            ),
            q_choice(
                "q7-dice",
                "同时掷两个公平骰子，点数之和恰好为 7 的概率是多少？",
                [
                    "1/12",
                    "1/6",
                    "7/36",
                    "1/9",
                ],
                1,
                f"样本空间 36 个等可能组合，和为 7 的有 (1,6)(2,5)(3,4)(4,3)(5,2)(6,1) 共 6 个，"
                f"概率 = 6/36 = 1/6 ≈ {DICE_7:.4f}。",
            ),
            q_choice(
                "q8-clt",
                "总体标准差为 $\\sigma$ 的总体中抽取 $n$ 个样本，样本均值 $\\bar{x}$ 的标准差（standard error）"
                "在下列哪种变化方向下**减小**？",
                [
                    "$\\sigma$ 增大",
                    "$n$ 增大",
                    "$n$ 减小",
                    "总体均值增大",
                ],
                1,
                "$SE = \\sigma/\\sqrt{n}$：只随 $\\sigma$ 增大而增大、随 $n$ 增大而减小，与总体均值无关。",
            ),
        ],
    },
    {
        "title": "三、建模与回归（第 10—16 讲）",
        "intro": "",
        "questions": [
            q_text(
                "q9-slr",
                "样本 $x = 1, 2, 3, 4$，$y = 2, 4, 6, 8$。用最小二乘拟合 $\\hat{y} = \\theta_0 + \\theta_1 x$，"
                "斜率 $\\theta_1$ 是多少？",
                ["2", "2.0", "2.00"],
                f"数据正好在直线 $y = 2x$ 上：$\\hat{{\\theta}}_1 = {SLOPE:.1f}$、$\\hat{{\\theta}}_0 = {INTERCEPT:.1f}$。",
            ),
            q_choice(
                "q10-residual",
                "某样本点真实值 $y = 5$，模型预测 $\\hat{y} = 4.5$。它的残差（residual）是多少？",
                ["$-0.5$", "$0.5$", "$4.5$", "$5$"],
                1,
                f"残差 = $y - \\hat{{y}} = 5 - 4.5 = {RESIDUAL:.1f}$；符号约定是「真实减预测」。",
            ),
            q_multi(
                "q11-loss",
                "关于均方误差（MSE）与平均绝对误差（MAE）两种损失，下列说法正确的有哪些？",
                [
                    "MSE 对每个样本都可导（绝对值函数在 0 点不可导，MAE 不是处处可导）",
                    "最小化 MAE 的常数模型预测值是样本中位数",
                    "最小化 MSE 的常数模型预测值是样本均值",
                    "离群值对 MSE 的影响比对 MAE 的影响更大",
                ],
                [0, 1, 2, 3],
                "四条都是课程结论：MSE 处处可导、MAE 有 kink；中位数最小化 MAE；均值最小化 MSE；"
                "平方放大了大误差的影响。",
            ),
            q_choice(
                "q12-ridge",
                "岭回归 $\\hat{\\theta} = (X^TX + \\lambda I)^{-1}X^Ty$ 中把正则系数 $\\lambda$ 调大，"
                "模型系数与偏差—方差的走向是？",
                [
                    "系数整体收缩（向 0 靠拢），偏差上升、方差下降",
                    "系数整体放大，偏差下降、方差上升",
                    "系数不变，只有截距变化",
                    "先欠拟合后过拟合，$\\lambda$ 越大越接近普通最小二乘",
                ],
                0,
                "λ 越大，$(X^TX+\\lambda I)^{-1}$ 越接近 $\\frac{1}{\\lambda} I$，系数被压向 0：以偏差换方差。",
            ),
        ],
    },
    {
        "title": "四、推断与 SQL（第 17—21 讲）",
        "intro": "",
        "questions": [
            q_text(
                "q13-se",
                "总体标准差 $\\sigma = 10$。从中抽取 $n = 100$ 的随机样本，"
                "样本均值 $\\bar{x}$ 的标准差（standard error）是多少？",
                ["1", "1.0", "10/√100"],
                f"$SE = \\sigma/\\sqrt{{n}} = 10/\\sqrt{{100}} = {SE_MEAN:.0f}$。",
            ),
            q_choice(
                "q14-bias",
                "估计量 $\\hat{\\theta}$ 的偏差（bias）定义是？",
                [
                    "$\\mathbb{E}[\\hat{\\theta}] - \\theta$",
                    "$\\hat{\\theta} - \\theta$（单次观测的误差）",
                    "$\\text{Var}(\\hat{\\theta})$",
                    "$\\mathbb{E}[\\hat{\\theta}^2] - \\theta^2$",
                ],
                0,
                "偏差是期望层面的系统性偏离：$\\text{Bias} = \\mathbb{E}[\\hat{\\theta}] - \\theta$；"
                "单次误差是随机项，方差是离散度。",
            ),
            q_choice(
                "q15-sql-groupby",
                "表 `orders` 内容如下（两列：`customer`, `amount`）：\n\n"
                "| customer | amount |\n|---|---|\n| alice | 30 |\n| bob | 10 |\n"
                "| alice | 20 |\n| carol | 40 |\n| bob | 5 |\n\n"
                "执行 `SELECT customer, SUM(amount) FROM orders GROUP BY customer;` 返回几行、结果依次是？",
                [
                    "3 行：alice 50、bob 15、carol 40",
                    "5 行，每行原样返回",
                    "3 行：alice 50、bob 10、carol 40",
                    "1 行：所有 amount 的总和 105",
                ],
                0,
                f"GROUP BY customer 把同名顾客合并：alice = 30+20 = 50、bob = 10+5 = 15、carol = 40，"
                f"共 3 行（{SQL_ROWS}）。",
            ),
            q_text(
                "q16-sql-count",
                "同样这份 `orders` 表，执行 `SELECT COUNT(*) FROM orders WHERE amount >= 20;` 返回的计数是多少？",
                [str(SQL_COUNT)],
                f"满足 amount ≥ 20 的行是 alice 30、alice 20、carol 40，共 {SQL_COUNT} 行。",
            ),
        ],
    },
    {
        "title": "五、分类与无监督学习（第 22—26 讲）",
        "intro": "",
        "questions": [
            q_text(
                "q17-precision",
                "一个分类器在测试集上得到：TP = 30、FP = 10、FN = 20、TN = 40。"
                "查准率（precision）是多少？（填小数或分数或百分数均可）",
                ["0.75", "3/4", "75%", "0.750", "75"],
                f"precision = TP/(TP+FP) = 30/40 = {PRECISION:.2f}（查全率是 30/50 = {RECALL:.2f}、"
                f"准确率是 70/100 = {ACCURACY:.2f}、F1 = {F1:.4f}）。",
            ),
            q_choice(
                "q18-auc",
                "ROC 曲线下面积（AUC）的统计含义是？",
                [
                    "随机抽一个正样本和一个负样本，正样本的模型得分高于负样本的概率（并列算 0.5）",
                    "分类器在测试集上的准确率",
                    "查准率与查全率的调和平均",
                    "决策边界的斜率",
                ],
                0,
                "AUC 是排序质量的概率口径：P(score(正) > score(负))，与判定阈值无关；"
                "准确率对应固定阈值的一个点，F1 是 P/R 的调和平均。",
            ),
            q_text(
                "q19-pca",
                "某数据集协方差矩阵的两个特征值为 $\\lambda_1 = 9$、$\\lambda_2 = 3$。"
                "第一主成分的方差解释占比（proportion of variance explained）是多少？"
                "（填小数或分数或百分数均可）",
                ["0.75", "3/4", "75%", "0.750", "75"],
                f"$\\lambda_1/(\\lambda_1+\\lambda_2) = 9/12 = {VAR_RATIO:.2f}$；"
                f"第二主成分占 25%（若取全部两个成分，累计 100%）。",
            ),
            q_choice(
                "q20-kmeans",
                "关于 K-means，下列说法正确的是？",
                [
                    "K 增大时簇内平方和（inertia）单调不增，实践中常用「肘部法则」或轮廓系数挑 K",
                    "K-means 对初始中心的选择不敏感，结果总是全局最优",
                    "K-means 能稳定发现任意形状（如环形）的簇",
                    "K 增大时簇内平方和一定增大",
                ],
                0,
                "K 个中心一定能表达 K−1 个中心能表达的一切划分，所以 inertia 随 K 单调不增；"
                "K-means 只收敛到局部最优、对初值敏感，偏好凸形簇。",
            ),
        ],
    },
]

exam = {
    "format": "hiana-exam@1",
    "id": "data100-final",
    "course": "data100",
    "item": "exam-final",
    "title": "UCB Data 100 结课限时考核",
    "source": "改编自 UC Berkeley Data 100（DS-100）官方复习材料与课程讲义",
    "license": (
        "题目改编自 UC Berkeley Data 100 官方课程材料（learningds.org、ds100.org/course-notes，"
        "© UC Berkeley 数据科学课程组，CC BY-NC-ND 4.0）；改编与判分口径由海纳协会设计并验算，"
        "仅供本校师生内部非商业学习交流使用。"
    ),
    "minutes": 90,
    "pass": 0.7,
    "certificate": True,
    "intro": (
        "覆盖数据整理、可视化与抽样、回归建模、推断与 SQL、分类与无监督学习五个单元，"
        "共 20 题、每题 5 分、满分 100 分。填空题按原文精确匹配判分（忽略多余空白，"
        "小数与分数写法以题目说明为准）；选择题单选，多项选择题选对全部正确选项才得分。"
        "开卷允许查阅站内讲义，限时 90 分钟。"
    ),
    "sections": sections,
}

os.makedirs(os.path.dirname(OUT), exist_ok=True)
with open(OUT, "w", encoding="utf8") as f:
    json.dump(exam, f, ensure_ascii=False, indent=1)

n = sum(len(s["questions"]) for s in sections)
pts = sum(q["points"] for s in sections for q in s["questions"])
print(f"data100-final.json：{len(sections)} 大题 / {n} 小题 / {pts} 分 / {exam['minutes']} 分钟")
