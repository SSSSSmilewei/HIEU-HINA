#!/usr/bin/env python3
"""生成 content/courses/cs231/course.json（Stanford CS231n 站内课）。

数据来源（重跑即重建）：
- 元信息沿用 csdiy 的介绍（intro.community，© csdiy.wiki，MIT）；
- 讲义条目对应官方笔记 cs231n.github.io（英文原文见 <id>.en.md，翻译 <id>.md）；
- 视频对应 B 站 2026 春季中英字幕全集（BV1K3Mx6gE2d，18 分 P 与官方课表一一对应）、
  2017 春季中文字幕版（BV1nJ411z7fe，33 段）、官方 2025 YouTube 播放列表；
- 幻灯片为官方 2026 春季 PDF（cs231n.stanford.edu/slides/2026/）；
- 作业条目对应 content/oj/assignments/cs231/（站内 OJ）与官方作业页。

用法：python3 scripts/courses/cs231n/build.py
"""

import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "../../.."))
OUT = os.path.join(ROOT, "content/courses/cs231/course.json")

B26 = "https://www.bilibili.com/video/BV1K3Mx6gE2d"
B17 = "https://www.bilibili.com/video/BV1nJ411z7fe"
YT25 = "https://www.youtube.com/playlist?list=PLoROMvodv4rOmsNzYBMe0gJY2XS8AQg16"
SLIDES = "https://cs231n.stanford.edu/slides/2026/lecture_%d.pdf"
NOTES = "https://cs231n.github.io/%s/"


def vid(label, base, p):
    return {"kind": "video", "label": label, "url": f"{base}?p={p}"}


def yt():
    return {"kind": "video", "label": "官方 2025 春季录像（英文，YouTube 播放列表）", "url": YT25}


def practice(qid, qtype, prompt, explain, options=None, answer=None, origin="review"):
    q = {"id": qid, "prompt": prompt, "explain": explain, "origin": origin}
    if qtype == "choice":
        q.update(type="choice", options=options, answer=answer)
    else:
        q.update(type="text", answer=answer)
    return q


def lec(item_id, title, pages, videos, links, practice, periods=2, optional=False, kind="lecture"):
    it = {
        "id": item_id,
        "kind": kind,
        "title": title,
        "periods": periods,
        "pages": pages,
        "videos": videos,
        "links": links,
        "practice": practice,
    }
    if optional:
        it["optional"] = True
    return it


def main():
    import math

    # ---------------- 练手题答案的数学自查
    assert (32 + 2 * 2 - 5) // 1 + 1 == 32  # conv 尺寸题：32×32, F5, P2, S1 → 32
    h2 = (200 + 2 * 2 - 5) // 1 + 1
    assert h2 == 200  # conv 尺寸题 2：(200+4−5)/1+1 = 200（padding=(F−1)/2 保尺寸）
    assert abs(math.exp(0) / (math.exp(0) + math.exp(0)) - 0.5) < 1e-9  # 两类同分 → 0.5
    assert 4 * (3 + 4) == 28  # 门 + 上游：sigmoid'(0)=0.25 × 28 = 7（在讲解里换算）

    # ---------------- 模块结构
    modules = []

    # 准备
    modules.append({
        "id": "prep",
        "title": "开始之前",
        "items": [
            {
                "id": "guide",
                "kind": "reading",
                "title": "学习指南：课程怎么学、作业怎么交",
                "periods": 1,
                "pages": [{"id": "guide", "title": "学习指南"}],
                "videos": [vid("课程导论 · 2026 春（中英字幕）", B26, 1), yt()],
                "links": [
                    {"kind": "website", "label": "官方课程网站", "url": "http://cs231n.stanford.edu/"},
                    {"kind": "slides", "label": "官方幻灯片：第 1 讲 导论 上半（2026，英文）", "url": "https://cs231n.stanford.edu/slides/2026/lecture_1_part_1.pdf"},
                    {"kind": "slides", "label": "官方幻灯片：第 1 讲 导论 下半（2026，英文）", "url": "https://cs231n.stanford.edu/slides/2026/lecture_1_part_2.pdf"},
                ],
                "practice": [],
            },
            {
                "id": "python-numpy",
                "kind": "reading",
                "title": "阅读：Python 与 NumPy 教程（官方）",
                "periods": 3,
                "pages": [{"id": "python-numpy", "title": "Python/NumPy 教程（官方笔记）"}],
                "videos": [],
                "links": [
                    {"kind": "notes", "label": "官方教程原文（英文）", "url": NOTES % "python-numpy-tutorial"},
                    {"kind": "other", "label": "官方 Python 复习 Colab", "url": "https://colab.research.google.com/github/cs231n/cs231n.github.io/blob/master/python-colab.ipynb"},
                ],
                "practice": [
                    practice("py-np-q1", "choice",
                             "广播（broadcasting）规则下，形状 (3, 1) 与 (1, 4) 的两个 NumPy 数组相加，结果的形状是？",
                             "广播把两边的 1 维扩展成另一边的长度：(3,1)+(1,4) → (3,4)。这是官方教程「Broadcasting」一节的要点。",
                             options=["(3, 4)", "(3, 1)", "(1, 4)", "报错"], answer=0, origin="official"),
                    practice("py-np-q2", "text",
                             "`np.arange(4).reshape(2, 2)` 的转置矩阵的第 [0][1] 个元素是？（arange 从 0 开始）",
                             "arange(4) = [0,1,2,3]，reshape 成 [[0,1],[2,3]]，转置后第 [0][1] 是原第 [1][0] = 2。",
                             answer=["2"]),
                ],
            },
        ],
    })

    # 深度学习基础
    m1 = []
    m1.append(lec("classification", "讲义 1：图像分类与 kNN",
        [{"id": "classification", "title": "图像分类与 kNN（官方笔记）"}],
        [vid("讲座录像 · 2026 春 第 2 讲（中英字幕）", B26, 2), vid("讲座录像 · 2017 数据驱动方法", B17, 4), vid("讲座录像 · 2017 KNN", B17, 5), yt()],
        [
            {"kind": "notes", "label": "官方笔记原文（英文）", "url": NOTES % "classification"},
            {"kind": "slides", "label": "官方幻灯片：第 2 讲（2026，英文）", "url": SLIDES % 2},
        ],
        [
            practice("cls-q1", "choice",
                     "kNN 分类器训练阶段的时间复杂度接近于？",
                     "kNN 把训练集原样存起来就算「训练完」，所有计算都推迟到预测：预测时要对每个测试图算与全部训练图的距离，代价很高。这是官方笔记反复强调的对比。",
                     options=["O(1)：几乎不花时间", "O(N·D)：随训练集线性", "O(N²)：两两配对"], answer=0, origin="official"),
            practice("cls-q2", "text",
                     "四维向量 a=(1, 0, 2, 1)、b=(0, 1, 1, 0) 的 L2 距离是多少？（可写小数或根号）",
                     "差的平方和 = 1+1+1+1 = 4，开方得 2。L2 距离就是欧氏距离。",
                     answer=["2", "2.0", "√4", "sqrt(4)"], origin="official"),
            practice("cls-q3", "choice",
                     "调 kNN 的超参数 k 时，官方笔记推荐的做法是？",
                     "把数据分出独立的验证集（或做交叉验证），在验证集上比较不同 k 的准确率；绝不能在测试集上调参。",
                     options=["在测试集上试哪个 k 准确率高用哪个", "用验证集（或交叉验证）评估不同的 k", "k 固定取训练样本数"], answer=1, origin="official"),
        ], periods=2))
    m1.append(lec("linear-classify", "讲义 2：线性分类与 Softmax",
        [{"id": "linear-classify", "title": "线性分类：SVM 与 Softmax（官方笔记）"}],
        [vid("讲座录像 · 2026 春 第 2 讲（中英字幕）", B26, 2), vid("讲座录像 · 2017 线性分类", B17, 6), yt()],
        [
            {"kind": "notes", "label": "官方笔记原文（英文）", "url": NOTES % "linear-classify"},
            {"kind": "slides", "label": "官方幻灯片：第 2 讲（2026，英文）", "url": SLIDES % 2},
        ],
        [
            practice("lin-q1", "text",
                     "两类线性分类器对某样本的得分是 (3, 3)，经 Softmax 归一化后第一类的概率是多少？（写小数）",
                     "e³/(e³+e³) = 0.5。得分相同 → 概率均分；实际计算时要先减最大值防溢出，结果不变。",
                     answer=["0.5", "0.5000", "1/2"], origin="review"),
            practice("lin-q2", "choice",
                     "多类 SVM（hinge）损失里正确类得分 s_y=2、错误类里最大得分 s_j=1，这一项的损失是多少（间隔 Δ=1）？",
                     "max(0, s_j − s_y + Δ) = max(0, 1−2+1) = 0：正确类比最强竞争者高出至少 Δ，损失为 0。",
                     options=["0", "1", "2", "3"], answer=0, origin="official"),
            practice("lin-q3", "choice",
                     "把偏置 b 并进权重矩阵 W 的「bias trick」需要做什么？",
                     "给每个样本补一个恒为 1 的维度，b 变成 W 的最后一行；一次矩阵乘法同时算完打分与偏置。",
                     options=["给输入加一个常数 1 的维度，b 并成 W 的一行", "把 W 每行都加上 b", "把 b 乘进学习率"], answer=0, origin="official"),
        ], periods=2))
    m1.append(lec("optimization-1", "讲义 3：正则化与最优化",
        [{"id": "optimization-1", "title": "最优化：损失函数与梯度下降（官方笔记）"}],
        [vid("讲座录像 · 2026 春 第 3 讲（中英字幕）", B26, 3), vid("讲座录像 · 2017 损失函数与优化", B17, 7), yt()],
        [
            {"kind": "notes", "label": "官方笔记原文（英文）", "url": NOTES % "optimization-1"},
            {"kind": "slides", "label": "官方幻灯片：第 3 讲（2026，英文）", "url": SLIDES % 3},
        ],
        [
            practice("opt-q1", "choice",
                     "数值梯度（有限差分）为什么不适合训练大网络？",
                     "每个参数要额外算两次前向；参数百万级时一次梯度就要百万次前向，只有 D 个参数就要 2D 次前向。解析梯度（反向传播）一次前向加一次反向就够。",
                     options=["算出来的梯度不准", "每个参数要多算两次前向，参数一多代价爆炸", "只能用于凸函数"], answer=1, origin="official"),
            practice("opt-q2", "choice",
                     "随机梯度下降（SGD）用小批量（mini-batch）代替全量数据的原因是？",
                     "小批量的梯度是全量梯度的无偏估计，但每次更新的代价小得多；批量太小方差大、太大算得慢，通常 32–256 折中。",
                     options=["小批量算出的梯度更准", "小批量的梯度是全量的无偏估计且计算快得多", "全量数据会溢出内存"], answer=1, origin="official"),
            practice("opt-q3", "choice",
                     "训练时损失变成 NaN（发散），最常见的第一嫌疑是？",
                     "学习率太大是官方笔记「梯度下降注意事项」的第一条：步长过大越过谷底、损失爆炸，先调小学习率。",
                     options=["学习率太大", "训练集太大", "损失函数没有除以 N"], answer=0, origin="official"),
        ], periods=2))
    m1.append({
        "id": "a1",
        "kind": "assignment",
        "title": "作业 1：图像分类器（kNN、Softmax、两层网络）",
        "periods": 6,
        "pages": [],
        "videos": [],
        "links": [
            {"kind": "assignments", "label": "官方作业 1 页（2026）", "url": "https://cs231n.github.io/assignments2026/assignment1/"},
        ],
        "practice": [],
    })
    m1.append(lec("optimization-2", "讲义 4：反向传播与计算图",
        [{"id": "optimization-2", "title": "反向传播、直觉与计算图（官方笔记）"}],
        [vid("讲座录像 · 2026 春 第 4 讲（中英字幕）", B26, 4), vid("讲座录像 · 2017 反向传播", B17, 8), yt()],
        [
            {"kind": "notes", "label": "官方笔记原文（英文）", "url": NOTES % "optimization-2"},
            {"kind": "slides", "label": "官方幻灯片：第 4 讲（2026，英文）", "url": SLIDES % 4},
        ],
        [
            practice("bp-q1", "text",
                     "f = x·y 在 (x, y) = (3, 4) 处，∂f/∂x 是多少？",
                     "乘法门的反向传播把上游梯度分给两边：∂f/∂x = y = 4、∂f/∂y = x = 3（官方笔记的加法/乘法门模式）。",
                     answer=["4", "4.0"]), 
            practice("bp-q2", "text",
                     "sigmoid 门 σ(x) 在 x=0 处的局部梯度是多少？（写小数）",
                     "σ'(x) = σ(x)(1−σ(x))；σ(0)=0.5，所以局部梯度 = 0.25。sigmoid 的梯度处处不超过 0.25，深层网络会因此衰减。",
                     answer=["0.25", "0.2500"]),
            practice("bp-q3", "choice",
                     "计算图实现反向传播时，前向阶段最值得存下来的是什么？",
                     "反向要用前向算出的中间值（比如乘法门要存输入、max 门要记录哪个分支赢了）；不存就得重算一遍前向。",
                     options=["每一层的中间结果（激活值、门输入）", "只存最终的损失值", "每个参数的随机初始化种子"], answer=0, origin="official"),
        ], periods=3))
    m1.append(lec("neural-networks-1", "讲义 5：神经网络一：神经元与激活函数",
        [{"id": "neural-networks-1", "title": "神经网络 1（官方笔记）"}],
        [vid("讲座录像 · 2026 春 第 4 讲（中英字幕）", B26, 4), vid("讲座录像 · 2017 介绍神经网络", B17, 9), yt()],
        [
            {"kind": "notes", "label": "官方笔记原文（英文）", "url": NOTES % "neural-networks-1"},
            {"kind": "slides", "label": "官方幻灯片：第 4 讲（2026，英文）", "url": SLIDES % 4},
        ],
        [
            practice("nn1-q1", "choice",
                     "ReLU 的「死亡 ReLU」问题指什么？",
                     "输入恒为负的 ReLU 输出恒为 0、梯度恒为 0，这个神经元再也学不动。学习率过大时会成片出现。",
                     options=["梯度爆炸", "神经元恒输出 0 且梯度为 0，无法再更新", "ReLU 计算太慢"], answer=1, origin="official"),
            practice("nn1-q2", "choice",
                     "全连接层神经元数量从 100 增加到 200，单层参数量（含偏置，输入 1000 维）大约变为原来的几倍？",
                     "参数量 ∝ 输入维×神经元数：1000×100+100 ≈ 10 万，1000×200+200 ≈ 20 万，翻倍。容量变大、过拟合风险也随之变大。",
                     options=["1 倍（不变）", "约 2 倍", "约 4 倍"], answer=1, origin="review"),
        ], periods=2))
    m1.append(lec("neural-networks-2", "讲义 6：神经网络二：数据、初始化与正则化",
        [{"id": "neural-networks-2", "title": "神经网络 2（官方笔记）"}],
        [vid("讲座录像 · 2017 激活函数", B17, 13), vid("讲座录像 · 2017 批量归一化", B17, 14), yt()],
        [
            {"kind": "notes", "label": "官方笔记原文（英文）", "url": NOTES % "neural-networks-2"},
            {"kind": "slides", "label": "官方幻灯片：2026 相关内容见第 3–4 讲（英文）", "url": SLIDES % 3},
        ],
        [
            practice("nn2-q1", "choice",
                     "为什么不能把所有权重初始化成 0？",
                     "所有神经元前向输出相同、反向梯度也相同，永远同步更新——网络等价于一个神经元。要用小随机数（如 Xavier/He）打破对称。",
                     options=["0 不能被导数", "所有神经元对称，学成同一个特征", "损失会立刻变 NaN"], answer=1, origin="official"),
            practice("nn2-q2", "choice",
                     "BatchNorm 的直接作用是？",
                     "把每层输入的分布稳定住（标准化后再加可学的缩放平移），允许更大学习率、降低对初始化的敏感。",
                     options=["增大模型参数量", "把每个 mini-batch 的激活标准化，训练更稳", "随机丢弃一半神经元"], answer=1, origin="official"),
            practice("nn2-q3", "choice",
                     "Dropout 在测试（推理）阶段怎么做？",
                     "训练时随机置零并放大存活神经元；测试时不随机、直接用全部权重（或训练时已按概率缩放过的权重），不额外缩放。",
                     options=["测试时也随机丢弃一半", "测试时用全部神经元、不做随机", "测试时把输出乘以 2"], answer=1, origin="official"),
        ], periods=3))
    m1.append(lec("neural-networks-3", "讲义 7：神经网络三：训练与评估",
        [{"id": "neural-networks-3", "title": "神经网络 3（官方笔记）"}],
        [vid("讲座录像 · 2017 更好地优化", B17, 15), vid("讲座录像 · 2017 正则化", B17, 16), yt()],
        [
            {"kind": "notes", "label": "官方笔记原文（英文）", "url": NOTES % "neural-networks-3"},
        ],
        [
            practice("nn3-q1", "choice",
                     "梯度检查（数值梯度 vs 解析梯度）时，相对误差多大就要怀疑实现有错？",
                     "官方笔记的经验阈值：相对误差 > 1e-2 基本有问题；1e-2～1e-4 之间要警惕（与网络深度有关）；< 1e-4（对深网络 1e-3～1e-4）通常健康。",
                     options=["大于 1e-7 就有问题", "大于 1e-2 基本有问题，1e-4 左右要警惕", "永远精确相等才算对"], answer=1, origin="official"),
            practice("nn3-q2", "choice",
                     "调超参数（学习率、正则强度等）时，为什么随机搜索通常好于网格搜索？",
                     "各超参数对结果的重要性不同；网格在次要维度重复采样，随机让每个维度都探索得更均匀（官方笔记「随机搜索优于网格搜索」）。",
                     options=["随机搜索跑得更快", "不同超参数重要性不同，随机覆盖各个维度更均匀", "网格搜索找不到最优解"], answer=1, origin="official"),
        ], periods=3))
    m1.append(lec("case-study", "案例研究：在二维数据上训练一个神经网络（选学）",
        [{"id": "case-study", "title": "神经网络案例研究（官方笔记）"}],
        [],
        [{"kind": "notes", "label": "官方笔记原文（英文）", "url": NOTES % "neural-networks-case-study"}],
        [
            practice("case-q1", "choice",
                     "案例研究表明：正则强度固定时，学习率对训练结果的影响是怎样的？",
                     "学习率错了全盘皆输——太小收敛极慢、太大来回震荡发散；正则强度相对宽容。先扫学习率再调正则。",
                     options=["学习率影响不大，正则才是关键", "学习率是最敏感的超参数，先扫学习率", "两者同样敏感"], answer=1, origin="official"),
        ], periods=2, optional=True))
    modules.append({"id": "deep-learning-basics", "title": "模块一：深度学习基础", "items": m1})

    # 卷积网络与迁移学习
    m2 = []
    m2.append(lec("convolutional-networks", "讲义 8：卷积神经网络",
        [{"id": "convolutional-networks", "title": "卷积神经网络（官方笔记）"}],
        [vid("讲座录像 · 2026 春 第 5 讲（中英字幕）", B26, 5), vid("讲座录像 · 2017 CNN 历史", B17, 10), vid("讲座录像 · 2017 卷积与池化", B17, 11), yt()],
        [
            {"kind": "notes", "label": "官方笔记原文（英文）", "url": NOTES % "convolutional-networks"},
            {"kind": "slides", "label": "官方幻灯片：第 5 讲（2026，英文）", "url": SLIDES % 5},
        ],
        [
            practice("cnn-q1", "text",
                     "输入 32×32、卷积核 5×5、padding 2、步长 1，输出尺寸是多少？（写成「H×W」的形式）",
                     "(32+2×2−5)/1+1 = 32：尺寸不变。卷积输出尺寸公式 (W−F+2P)/S+1 是官方笔记的必背公式。",
                     answer=["32×32", "32x32", "32*32"], origin="official"),
            practice("cnn-q2", "text",
                     "输入 200×200、卷积核 5×5、padding 2、步长 1，输出边长是多少？（一个数即可）",
                     "(200+4−5)/1+1 = 200。padding=(F−1)/2 时空间尺寸保持不变（5×5 核配 padding 2）。",
                     answer=["200", "200x200", "200×200"], origin="review"),
            practice("cnn-q3", "choice",
                     "卷积层比全连接层省参数的两个结构性质是？",
                     "参数共享（同一个核扫全图）+ 稀疏连接（每个输出只连局部感受野）；平移等变也来自参数共享。",
                     options=["局部连接 + 参数共享", "dropout + 归一化", "更少的层数 + 更小的学习率"], answer=0, origin="official"),
        ], periods=3))
    m2.append({
        "id": "a2",
        "kind": "assignment",
        "title": "作业 2：卷积层、池化与 BatchNorm",
        "periods": 6,
        "pages": [],
        "videos": [],
        "links": [
            {"kind": "assignments", "label": "官方作业 2 页（2026）", "url": "https://cs231n.github.io/assignments2026/assignment2/"},
        ],
        "practice": [],
    })
    m2.append(lec("transfer-learning", "讲义 9：迁移学习与 CNN 架构",
        [{"id": "transfer-learning", "title": "迁移学习（官方笔记）"}],
        [vid("讲座录像 · 2026 春 第 6 讲：CNN 架构（中英字幕）", B26, 6), vid("讲座录像 · 2017 迁移学习", B17, 17), vid("讲座录像 · 2017 CNN 框架", B17, 19), yt()],
        [
            {"kind": "notes", "label": "官方笔记原文（英文）", "url": NOTES % "transfer-learning"},
            {"kind": "slides", "label": "官方幻灯片：第 6 讲（2026，英文）", "url": SLIDES % 6},
        ],
        [
            practice("tl-q1", "choice",
                     "新数据集小且与 ImageNet 相似时，官方笔记的建议是？",
                     "怕过拟合不微调；因为特征相似，顶层的 CNN 特征直接可用——只训线性分类器（线性探针）。",
                     options=["从零训练整个网络", "只在新特征上训练线性分类器", "冻结全部层并直接输出"], answer=1, origin="official"),
            practice("tl-q2", "choice",
                     "关于 ConvNet 各层特征的通用性，官方笔记的结论是？",
                     "前面层更通用（边缘、颜色斑块），后面层更针对原数据集类别（越深越专用）——这决定了微调从哪层开始冻结。",
                     options=["各层特征同样通用", "前面层更通用、后面层更专用", "后面层更通用、前面层更专用"], answer=1, origin="official"),
        ], periods=2))
    modules.append({"id": "cnn", "title": "模块二：卷积网络与迁移学习", "items": m2})

    # 序列、注意力与检测
    m3 = []
    m3.append(lec("rnn", "讲义 10：循环神经网络",
        [{"id": "rnn", "title": "循环神经网络（官方笔记）"}],
        [vid("讲座录像 · 2026 春 第 7 讲（中英字幕）", B26, 7), vid("讲座录像 · 2017 循环神经网络 1", B17, 20), vid("讲座录像 · 2017 循环神经网络 2", B17, 21), yt()],
        [
            {"kind": "notes", "label": "官方笔记原文（英文）", "url": NOTES % "rnn"},
            {"kind": "slides", "label": "官方幻灯片：第 7 讲（2026，英文）", "url": SLIDES % 7},
        ],
        [
            practice("rnn-q1", "choice",
                     "RNN 相比普通前馈网络的核心能力是？",
                     "同一组参数沿时间步复用，天然处理任意长度序列，且隐藏状态携带历史信息。",
                     options=["计算更快", "处理变长序列并保留历史状态", "不需要激活函数"], answer=1, origin="official"),
            practice("rnn-q2", "choice",
                     "LSTM 引入门控机制主要为了解决什么？",
                     "长序列上梯度通过时间反向传播时的消失/爆炸；门控让梯度有「高速公路」可走，长程依赖得以保留。",
                     options=["参数太多", "长程依赖的梯度消失/爆炸", "无法并行训练"], answer=1, origin="official"),
        ], periods=2))
    m3.append(lec("transformers", "讲义 11：注意力机制与 Transformer",
        [{"id": "attention", "title": "注意力机制（官方笔记）"}, {"id": "transformers", "title": "Transformer 概览（官方笔记）"}],
        [vid("讲座录像 · 2026 春 第 8 讲（中英字幕）", B26, 8), vid("注意力机制与 Transformer · B 站单集（2026）", B26, 8), yt()],
        [
            {"kind": "notes", "label": "官方笔记：注意力（英文）", "url": NOTES % "attention"},
            {"kind": "notes", "label": "官方笔记：Transformer（英文）", "url": NOTES % "transformers"},
            {"kind": "slides", "label": "官方幻灯片：第 8 讲（2026，英文）", "url": SLIDES % 8},
            {"kind": "other", "label": "The Illustrated Transformer（图解博文）", "url": "http://jalammar.github.io/illustrated-transformer/"},
        ],
        [
            practice("attn-q1", "choice",
                     "缩放点积注意力在点积后除以 √d_k 的原因是？",
                     "d_k 较大时点积的方差随维度增长，softmax 进入饱和区、梯度消失；除以 √d_k 把方差拉回 1 附近。",
                     options=["为了让输出更小", "控制点积方差，避免 softmax 饱和", "省一次归一化"], answer=1, origin="official"),
            practice("attn-q2", "choice",
                     "自注意力的 Q、K、V 三者都由同一序列变换而来，这样的代价是？",
                     "每个 token 对所有 token 两两计算相似度，序列长 T 时复杂度 O(T²·d)，长序列开销大（对比 CNN/RNN 的线性长度复杂度）。",
                     options=["参数量是全连接的平方", "序列长度平方的复杂度", "不能处理变长输入"], answer=1, origin="review"),
            practice("attn-q3", "choice",
                     "Transformer 为什么必须加位置编码？",
                     "注意力本身对输入顺序完全对称（打乱序列结果不变）；位置编码把顺序信息注入，模型才能利用语序/空间顺序。",
                     options=["为了让输出更小", "注意力本身不感知顺序，需要注入位置信息", "减少参数量"], answer=1, origin="official"),
        ], periods=3))
    m3.append({
        "id": "a3",
        "kind": "assignment",
        "title": "作业 3：缩放点积自注意力",
        "periods": 4,
        "pages": [],
        "videos": [],
        "links": [
            {"kind": "assignments", "label": "官方作业 3 页（2026）", "url": "https://cs231n.github.io/assignments2026/assignment3/"},
        ],
        "practice": [],
    })
    m3.append(lec("detection", "讲义 12：目标检测、分割与可视化理解",
        [{"id": "detection-segmentation", "title": "目标检测与图像分割概览（站内整理）"}, {"id": "understanding-cnn", "title": "理解卷积网络（官方笔记）"}],
        [vid("讲座录像 · 2026 春 第 9 讲（中英字幕）", B26, 9), vid("讲座录像 · 2017 识别和分割 1", B17, 23), vid("讲座录像 · 2017 识别和分割 2", B17, 24), vid("讲座录像 · 2017 可视化和理解 1", B17, 26), yt()],
        [
            {"kind": "slides", "label": "官方幻灯片：第 9 讲（2026，英文）", "url": SLIDES % 9},
            {"kind": "notes", "label": "官方笔记：Understanding CNN（英文）", "url": NOTES % "understanding-cnn"},
            {"kind": "other", "label": "Faster R-CNN 论文", "url": "https://arxiv.org/abs/1506.01497"},
            {"kind": "other", "label": "DETR 论文", "url": "https://arxiv.org/abs/2005.12872"},
        ],
        [
            practice("det-q1", "choice",
                     "两阶段检测器（Faster R-CNN）与单阶段检测器（YOLO）的本质区别是？",
                     "两阶段先生成区域提议再分类/回归，精度高但慢；单阶段直接在网格上回归框与类别，快但对样本不均衡更敏感。",
                     options=["两阶段用的是 CNN，单阶段不是", "两阶段先生成候选区域再精修；单阶段一步回归出框", "单阶段不输出类别"], answer=1, origin="review"),
            practice("det-q2", "text",
                     "两个框：A=(0,0,2,2)、B=(1,1,3,3)。它们的 IoU 是多少？（写成分数或两位小数）",
                     "交集 1×1=1，并集 4+4−1=7，IoU=1/7≈0.14。IoU 是 NMS 与 mAP 的基础度量。",
                     answer=["1/7", "0.14", "0.143", "1/7≈0.14"], origin="review"),
        ], periods=3))
    m3.append(lec("adversary-attacks", "讲义 13：对抗攻击与防御（选学）",
        [{"id": "adversary-attacks", "title": "对抗攻击（官方笔记）"}],
        [vid("讲座录像 · 2017 对抗样本", B17, 33), vid("讲座录像 · 2026 春 第 9 讲（含对抗样例部分）", B26, 9)],
        [
            {"kind": "notes", "label": "官方笔记原文（英文）", "url": NOTES % "adversary-attacks"},
        ],
        [
            practice("adv-q1", "choice",
                     "FGSM 生成对抗样本的特点是？",
                     "FGSM（Fast Gradient Sign Method）用损失对输入的梯度符号乘小步长，一步构造扰动，通常对人类视觉几乎不可见却能骗过网络。",
                     options=["迭代优化很多步的慢方法", "沿梯度符号一步构造扰动的快方法", "训练一个对抗网络"], answer=1, origin="official"),
            practice("adv-q2", "choice",
                     "对抗训练（adversarial training）防御的思想是？",
                     "把对抗样本混进训练集一起训练（min-max 博弈），模型在扰动下也要求预测正确。",
                     options=["把模型加大", "训练时加入对抗样本使模型对扰动鲁棒", "只在高分辨率图像上训练"], answer=1, origin="official"),
        ], periods=2, optional=True))
    modules.append({"id": "sequences-attention", "title": "模块三：序列、注意力与检测", "items": m3})

    # 生成模型与考核
    m4 = []
    m4.append(lec("generative-models", "讲义 14：生成模型",
        [{"id": "generative-models", "title": "生成模型：PixelRNN、VAE 与 GAN（官方笔记）"}],
        [vid("讲座录像 · 2026 春 第 13 讲（中英字幕）", B26, 13), vid("讲座录像 · 2026 春 第 14 讲 扩散模型（中英字幕）", B26, 14), vid("讲座录像 · 2017 生成模型 1", B17, 28), yt()],
        [
            {"kind": "notes", "label": "官方笔记原文（英文）", "url": NOTES % "generative-models"},
            {"kind": "slides", "label": "官方幻灯片：第 13 讲（2026，英文）", "url": SLIDES % 13},
        ],
        [
            practice("gen-q1", "choice",
                     "VAE 与 GAN 的主要差异是？",
                     "VAE 显式建模隐变量分布、以 ELBO 为目标，训练稳、隐空间规整；GAN 是生成器与判别器的博弈，样本锐利但训练不稳定。",
                     options=["VAE 用判别器，GAN 不用", "VAE 建模隐变量分布（ELBO 目标）训练稳；GAN 靠对抗博弈、样本锐但难训", "两者本质相同"], answer=1, origin="official"),
            practice("gen-q2", "choice",
                     "PixelRNN/PixelCNN 这类自回归生成模型的做法是？",
                     "把图像的概率分解为逐像素的链式条件分布，一次预测一个像素——采样清晰但按像素顺序生成，慢。",
                     options=["一次前向生成整张图", "按链式法则逐像素生成", "从噪声逐步去噪"], answer=1, origin="official"),
        ], periods=3))
    m4.append({
        "id": "exam-final",
        "kind": "exam",
        "title": "结课考核（限时测验）",
        "periods": 3,
        "pages": [],
        "videos": [],
        "links": [],
        "practice": [],
    })
    modules.append({"id": "generative-and-exam", "title": "模块四：生成模型与结课考核", "items": m4})

    # ---------------- 元信息
    old = json.load(open(OUT, encoding="utf8"))
    course = {
        "format": "hiana-course@1",
        "slug": "cs231",
        "title": "Stanford CS231n：深度学习与计算机视觉（Deep Learning for Computer Vision）",
        "titleEn": "CS231n: Deep Learning for Computer Vision",
        "category": old.get("category", "深度学习"),
        "provider": "Stanford",
        "instructors": ["李飞飞（Fei-Fei Li）", "Justin Johnson", "Andrej Karpathy"],
        "language": "Python",
        "prerequisites": "Python 编程、线性代数（矩阵与求导链式法则）、基础概率统计",
        "difficulty": 4,
        "hours": "",
        "summary": old.get("summary", ""),
        "tags": ["计算机视觉", "深度学习", "CNN", "Transformer"],
        "license": "官方讲义与网站 © 斯坦福 CS231n 课程组（cs231n.github.io，MIT 许可，© 2015 Andrej Karpathy）；中文翻译 海纳协会（机器辅助翻译、非官方、仅供内部学习交流）；介绍文字 © csdiy.wiki（MIT 许可）",
        "mapBiome": "night",
        "intro": old.get("intro", {}),
        "links": [
            {"kind": "website", "label": "课程网站", "url": "http://cs231n.stanford.edu/"},
            {"kind": "notes", "label": "官方讲义（cs231n.github.io）", "url": "https://cs231n.github.io/"},
            {"kind": "video", "label": "视频 · 2026 春 B 站全集（中英字幕，18 讲）", "url": B26},
            {"kind": "video", "label": "视频 · 2017 春 B 站全集（中文字幕，33 段）", "url": B17},
            {"kind": "video", "label": "视频 · 2025 春 YouTube 播放列表（英文）", "url": YT25},
            {"kind": "assignments", "label": "作业（官方）", "url": "https://cs231n.github.io/assignments2026/assignment1/"},
        ],
        "modules": modules,
    }
    periods_total = sum(it["periods"] for m in modules for it in m["items"])
    # hours 沿用 csdiy 的人工估计 80 小时（git HEAD 原值，与 cs61a/mitla 口径一致），不由 periods 折算
    course["hours"] = "80 小时"
    with open(OUT, "w", encoding="utf8") as f:
        json.dump(course, f, ensure_ascii=False, indent=1)
    n_items = sum(len(m["items"]) for m in modules)
    n_practice = sum(len(it.get("practice", [])) for m in modules for it in m["items"])
    print("course.json 已生成：", len(modules), "个模块，", n_items, "个条目，", n_practice, "道练手题，", course["hours"])


if __name__ == "__main__":
    main()
