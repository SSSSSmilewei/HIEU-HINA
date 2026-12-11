#!/usr/bin/env python3
"""cmu10-414 课程包生成：写 content/courses/cmu10-414/course.json。

数据来源（换学期可重跑、可替换）：
- 官方课程网站 https://dlsyscourse.org（2026-12-11 经 Web Archive 快照核对课表）：
  HW0–HW4 发布节奏、讲次标题、幻灯片 PDF 相对路径（dlsyscourse.org/slides/…）。
  本机直连 dlsyscourse.org 不通，课表核对用 web.archive.org/web/20250116230449/https://dlsyscourse.org/lectures/。
- 公开在线课程视频（2022 版，官方 YouTube 频道 Deep Learning Systems Online Course）：
  B 站转载合集 BV1Zh4y1571W（24 分 P，2026-12-11 用 bilibili pagelist API 逐 P 核对标题）
  与 BV1Rg4y137jH（25 分 P，含预告片，p = 讲次 + 1）。
  官方 2022 公开课无第 22 讲录像（跳过不缺失）。
- 官方作业仓库 github.com/dlsyscourse/hw0 … hw4（Needle 框架），站内作业包按其精髓改编
  （见 content/oj/assignments/cmu10-414/）。
- 课程介绍来自 csdiy.wiki（MIT 许可）。

用法：python3 scripts/courses/cmu10-414/build.py
"""

import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "../../.."))
OUT = os.path.join(ROOT, "content/courses/cmu10-414/course.json")

BILI_ZH = "https://www.bilibili.com/video/BV1Zh4y1571W"  # 24 分 P：p1=L1 … p24=L24
SLIDES = "https://dlsyscourse.org/slides/"
HW = "https://github.com/dlsyscourse/"

# (页 id, 标题, periods, [(分P号, 视频标签)], 幻灯片 pdf 列表)
LECTURES = [
    ("l01-introduction", "第 1 讲 深度学习系统导论", 2,
     [(1, "Lecture 1 · Introduction and Logistics")], ["intro.pdf"]),
    ("l02-softmax-regression", "第 2 讲 机器学习复习与 Softmax 回归", 3,
     [(2, "Lecture 2 · ML Refresher / Softmax Regression")], ["2-softmax_regression.pdf"]),
    ("l03-manual-neural-nets", "第 3 讲 手动神经网络与反向传播", 4,
     [(3, "Lecture 3 Part I · Manual Neural Networks"), (4, "Lecture 3 Part II · Manual Neural Networks")],
     ["manual_neural_nets.pdf"]),
    ("l04-autodiff", "第 4–5 讲 自动微分及其实现", 4,
     [(5, "Lecture 4 · Automatic Differentiation"), (6, "Lecture 5 · Automatic Differentiation Implementation")],
     ["4-automatic-differentiation.pdf"]),
    ("l05-optimization", "第 6 讲 全连接网络、优化与初始化", 3,
     [(7, "Lecture 6 · Fully connected networks, optimization, initialization")], ["fc_init_opt.pdf"]),
    ("l06-nn-library", "第 7–8 讲 神经网络库抽象与实现", 4,
     [(8, "Lecture 7 · Neural Network Abstractions"), (9, "Lecture 8 · Neural Network Library Implementation")],
     ["7-nn-framework.pdf"]),
    ("l07-normalization", "第 9 讲 归一化与正则化", 2,
     [(10, "Lecture 9 · Normalization and Regularization")], ["norm_reg.pdf"]),
    ("l08-convnets", "第 10、14 讲 卷积网络与卷积实现", 4,
     [(11, "Lecture 10 · Convolutional Networks"), (15, "Lecture 14 · Implementing Convolutions")],
     ["conv_nets.pdf"]),
    ("l09-hardware", "第 11–13 讲 硬件加速、GPU 与实现", 4,
     [(12, "Lecture 11 · Hardware Acceleration"), (13, "Lecture 12 · GPU Acceleration"),
      (14, "Lecture 13 · Hardware Acceleration Implementation")],
     ["11-hardware-acceleration.pdf", "12-gpu-acceleration.pdf"]),
    ("l10-large-models", "第 15 讲 训练大模型", 2,
     [(16, "Lecture 15 · Training Large Models")], ["15-training-large-models.pdf"]),
    ("l11-generative", "第 16–17 讲 生成对抗网络及其实现", 3,
     [(17, "Lecture 16 · Generative Adversarial Networks"), (18, "Lecture 17 · GAN Implementation")],
     ["16-generative-models.pdf"]),
    ("l12-rnns", "第 18–19 讲 序列建模与循环网络实现", 4,
     [(19, "Lecture 18 · Sequence Modeling and Recurrent Networks"), (20, "Lecture 19 · RNN Implementation")],
     ["rnns.pdf"]),
    ("l13-transformers", "第 20–21 讲 Transformer 与注意力及其实现", 4,
     [(21, "Lecture 20 · Transformers and Attention"), (22, "Lecture 21 · Transformer Implementation")],
     ["transformers.pdf"]),
    ("l14-deployment", "第 23–24 讲 模型部署与机器学习编译", 3,
     [(23, "Lecture 23 · Model Deployment"), (24, "Lecture 24 · Machine Learning Compilation and Deployment Implementation")],
     ["23-model-deployment.pdf"]),
]

# 站内作业包（assignment.json 的 item 字段对到这里），对应官方 HW0–HW4
ASSIGNMENTS = [
    ("hw0-softmax", "作业 0：Softmax 回归与数值稳定性", 4, "l02-softmax-regression",
     "HW0：背景复习与 Softmax 回归", "hw0"),
    ("hw1-autodiff", "作业 1：自动微分框架", 5, "l04-autodiff",
     "HW1：自动微分框架（Scalar、算子、计算图、nn 模块）", "hw1"),
    ("hw2-nn-library", "作业 2：神经网络模块与优化器", 6, "l07-normalization",
     "HW2：神经网络模块、初始化、优化器与数据加载", "hw2"),
    ("hw3-ndarray", "作业 3：NDArray 库（CPU/CUDA 后端）", 6, "l09-hardware",
     "HW3：NDArray 库、CPU/CUDA 后端与高效算子", "hw3"),
    ("hw4-kernels", "作业 4：卷积、RNN 与高级架构内核", 6, "l08-convnets",
     "HW4：卷积、RNN/LSTM/GRU、注意力与残差网络", "hw4"),
]


def vid(p, label):
    return {"kind": "video", "label": f"B 站 · {label}", "url": f"{BILI_ZH}?p={p}"}


def lecture_item(lid, title, periods, parts, pdfs):
    return {
        "id": lid,
        "kind": "lecture",
        "title": title,
        "periods": periods,
        "pages": [{"id": lid, "title": title}],
        "videos": [vid(p, lab) for (p, lab) in parts],
        "links": [{"kind": "slides", "label": "官方幻灯片（英文，PDF）", "url": SLIDES + pdf}
                  for pdf in pdfs],
        "practice": [],
    }


def assignment_item(aid, title, periods, note, repo):
    return {
        "id": aid,
        "kind": "assignment",
        "title": title,
        "periods": periods,
        "pages": [],
        "videos": [],
        "links": [
            {"kind": "repo", "label": f"官方作业仓库（{note}）", "url": HW + repo},
            {"kind": "assignments", "label": "官方作业说明（Needle 框架）", "url": f"https://dlsyscourse.org/assignments/"},
        ],
        "practice": [],
    }


def choice(qid, prompt, options, answer, explain):
    return {"id": qid, "type": "choice", "origin": "review", "prompt": prompt,
            "options": options, "answer": answer, "explain": explain}


def blank(qid, prompt, answer, explain):
    return {"id": qid, "type": "text", "origin": "review", "prompt": prompt,
            "answer": answer, "explain": explain}


P = {}

P["l01-introduction"] = [
    choice("dlsys-goal", "这门课最终要亲手搭出来的东西是什么？",
           ["一个类似 PyTorch 的完整深度学习库 Needle：自动微分、算子、GPU 加速、网络模块一应俱全",
            "一个图像分类器", "一个编译器"], 0,
           "Needle（Necessary Elements of Deep Learning）是贯穿五次作业的项目：从标量运算、自动微分，一路长成支持 CNN/RNN/Transformer 的库。"),
    choice("fullstack-layers", "「深度学习系统全栈」在这门课里指哪些层？",
           ["上层建模 → 自动微分实现 → 底层高效算子（CPU/GPU）→ 部署",
            "前端、后端、数据库", "只指 GPU 编程"], 0,
           "课程按「算法讲 + 实现讲」成对推进：先讲数学与算法，再讲它在硬件与框架里怎么实现，最后到部署与编译。"),
    blank("needle-name", "课程自建深度学习库的名字叫什么？（英文单词，是 Necessary Elements of Deep Learning 的缩写）",
          ["Needle", "needle"], "Needle = Necessary Elements of Deep Learning。"),
]

P["l02-softmax-regression"] = [
    choice("softmax-grad", "Softmax + 交叉熵损失对得分 s 的梯度是？",
           ["p − y（概率减去 one-hot 标签）", "p × y", "s − y"], 0,
           "$\\partial L/\\partial s = p - \\mathbb{1}_y$：概率向量减去正确类的 one-hot，这个简洁形式是整个深度学习反向传播的起点。"),
    choice("softmax-stability", "数值稳定的 softmax 要先做哪一步？",
           ["每个得分减去该行最大值再取指数", "取对数", "归一化到单位长度"], 0,
           "先减最大值，指数不会上溢（最大项变成 $e^0=1$），分母至少为 1；结果与数学定义完全一致。"),
    blank("softmax-loss-xent", "二分类 softmax 得分 (3, 1) 的交叉熵损失（自然对数、正确类是第 1 类）保留 4 位小数是多少？",
          ["0.1269", "0.127"], "损失 $= -\\log\\frac{e^3}{e^3+e^1} = \\log(1+e^{-2}) \\approx 0.1269$。减最大值后即 $-\\log(\\frac{1}{1+e^{-2}})$。"),
]

P["l03-manual-neural-nets"] = [
    choice("backprop-essence", "反向传播本质上是在做什么？",
           ["沿计算图逆序应用链式法则，把损失对各中间量的梯度逐级传回",
            "数值差分求梯度", "把网络倒过来再算一遍前向"], 0,
           "反向传播 = 链式法则的动态规划：每个算子只需知道自己的局部导数，框架负责沿边传递；计算复杂度与前向同阶。"),
    choice("addgate-mulgate", "加法门与乘法门在反向传播中的行为是？",
           ["加法门把上游梯度原样分给每个输入；乘法门把上游梯度乘上另一个输入（互换）",
            "都是均分", "都是互换"], 0,
           "$f=x+y$：$\\partial f/\\partial x=\\partial f/\\partial y=1$（梯度原样流过）；$f=xy$：$\\partial f/\\partial x=y$、$\\partial f/\\partial y=x$（互换再乘上游梯度）。"),
    blank("sigmoid-grad", "$\\sigma(x)=\\frac{1}{1+e^{-x}}$ 的导数用 $\\sigma$ 本身怎么写？",
          ["σ(1-σ)", "σ(x)(1-σ(x))", "σ(1−σ)"], "导数 $\\sigma'(x)=\\sigma(x)(1-\\sigma(x))$——前向存下激活值，反向一步就能算局部梯度。"),
]

P["l04-autodiff"] = [
    choice("reverse-vs-forward", "反向模式自动微分（reverse-mode AD）相对前向模式的优势是？",
           ["一次反向扫全图就能得到损失对全部参数的梯度；前向模式一次只能得对一个输入的导数",
            "数值上一定更稳定", "不需要构造计算图"], 0,
           "深度学习里参数（输入）成千上万、输出（损失）只有一个，reverse-mode 正好「一次传播、全部梯度」，这就是 PyTorch backward 的原理。"),
    choice("topo-why", "反向传播前先对计算图做拓扑排序，是为了？",
           ["保证按依赖顺序反向遍历：一个结点的梯度收齐（所有出边的贡献到齐）后才计算它",
            "让图更好看", "减少内存"], 0,
           "逆拓扑序保证处理每个结点时它的下游梯度都已累计完毕； Needle 里就是 autodiff.py 的 compute_gradient_of_graph。"),
    blank("needle-topo", "Needle 的自动微分里，拓扑排序输出的序列用于反向计算；写出这一步在官方代码里调用的函数名（或说出它属于哪个文件）：函数（　）。",
          ["compute_gradient_of_graph", "find_topo_sort"], "官方 HW1：find_topo_sort 得到拓扑序，compute_gradient_of_graph 沿逆序累计 adjoint。"),
]

P["l05-optimization"] = [
    choice("sgd-momentum", "带动量的 SGD 更新公式 $v_{t+1} = \\rho v_t + g$、$x \\mathrel{-}= \\alpha v_{t+1}$ 里 $\\rho$ 的作用？",
           ["惯性：把上一步的速度保留一部分，冲过小坑与噪声、在峡谷方向加速",
            "学习率衰减", "正则化"], 0,
           "动量项让历史梯度以 $\\rho$ 的比例延续（物理直觉：重球滚下山），实践中常取 $\\rho=0.9$。"),
    choice("xavier-why", "Xavier/He 初始化的目标是？",
           ["让每层输出的方差大体保持不变（不随层数爆炸或消失），He 对 ReLU 再放大 $\\sqrt{2}$",
            "让权重尽量小", "让权重随机分布于 [-1,1]"], 0,
           "初始化决定前向激活方差与反向梯度方差能否稳住：Xavier 配 tanh（gain 按激活选），He 配 ReLU。"),
    blank("gd-update", "最朴素的梯度下降一步更新：$x_{t+1} = x_t - $（　）$\\nabla f(x_t)$，括号里是学习率。",
          ["α", "alpha", "学习率"], "$x_{t+1}=x_t-\\alpha\\nabla f(x_t)$；学习率 $\\alpha$ 是深度学习里最值得先调的超参数。"),
]

P["l06-nn-library"] = [
    choice("module-abstract", "Needle 里 Module 抽象的核心约定是？",
           ["子类在 __init__ 里注册 Parameter，实现 forward；框架负责收集参数、自动反向",
            "所有层必须继承自 Python 的 list", "forward 里手动调 backward"], 0,
           "Parameter 包装张量并登记进模块树，Loss 与 Optimizer 之间通过 parameter() 列表衔接；这是 PyTorch 同款设计哲学。"),
    choice("dataloader-role", "DataLoader 在训练循环里解决什么？",
           ["按批切分数据、打乱顺序（shuffle）、拼成批张量并做切片对齐",
            "下载网络数据", "梯度计算"], 0,
           "NDArrayDataset 存原始数据，DataLoader 负责 batching/shuffling/random_split；批张量的第 0 维对齐是批处理的要点。"),
    blank("loss-backward", "训练一步的标准顺序（框架视角）：loss = loss_fn(model(x), y) → loss.backward() → optimizer.step()。中间那一步 backward 做的事用四个字概括：反向（　）。",
          ["传播", "求梯度", "传播求梯度"], "backward 沿计算图回传并填好每个 Parameter.grad，step 再按梯度更新。"),
]

P["l07-normalization"] = [
    choice("layernorm-why", "LayerNorm 与 BatchNorm 的区别，对的一句是？",
           ["LayerNorm 沿特征维归一化（每个样本自己算均值方差），BatchNorm 沿批维（对每个特征跨样本统计）",
            "两者完全相同", "LayerNorm 只能用于图像"], 0,
           "LayerNorm 对每个样本独立归一化，不依赖批大小、训练推理行为一致，是 Transformer 的标配；BatchNorm 依赖批内统计，小批或序列任务上不稳。"),
    choice("dropout-train-test", "Dropout 在训练与测试时的行为？",
           ["训练按概率随机置零并放大存活项，测试不丢弃、权重按保留概率缩放",
            "训练测试都随机丢弃", "测试丢弃更多"], 0,
           "训练时以概率 $p$ 丢弃激活、其余放大 $1/(1-p)$ 补期望；测试关闭随机性并等价缩放，保证期望一致。"),
    blank("bn-gamma-beta", "归一化之后还有可学习参数 $\\gamma$（缩放）与（　）（平移），让网络自己决定要不要把分布挪回去。填那个字母。",
          ["β", "beta", "β"], "$\\hat{x}\\gamma+\\beta$：归一化层把数值稳定住，可学习的仿射变换恢复表达能力。"),
]

P["l08-convnets"] = [
    choice("conv-vs-fc", "卷积层相对全连接层的两点关键区别是？",
           ["局部连接 + 权值共享（同一卷积核滑遍全图），大幅减少参数并带来平移等变性",
            "卷积没有参数", "卷积必须用 GPU"], 0,
           "全连接把图像拉平丢掉空间结构、参数量 $O(HW\\cdot C)$；卷积核只在局部窗口连接、参数量 $O(k^2C)$ 且跨位置共享。"),
    choice("conv-out-shape", "输入 32×32、卷积核 5×5、padding 2、stride 1，输出尺寸是？",
           ["32×32", "28×28", "30×30"], 0,
           "$O = \\lfloor (32+2\\times2-5)/1\\rfloor+1 = 32$：padding 2 恰好保持尺寸不变（「same」卷积）。"),
    blank("im2col-idea", "把卷积化为一次大矩阵乘法的经典技巧叫（　）（连字符英文），它把每个滑动窗口展开成矩阵的一行。",
          ["im2col", "im2col（image to column）"], "im2col 展开后卷积 = im2col 矩阵 × 展平的卷积核，直接复用高度优化的 GEMM。"),
]

P["l09-hardware"] = [
    choice("cache-tile", "分块（tiling）矩阵乘法为什么快？",
           ["把子块装进缓存/寄存器，提高数据复用率、降低访存次数（计算/访存比大幅上升）",
            "减少了乘法次数", "让 CPU 频率更高"], 0,
           "朴素三重循环对 C 的每次乘加都要重新访存；分块让一个子块的数据被复用 $O(N)$ 次，访存量降为 $1/\\sqrt{M}$（M 为块大小对应的缓存能装下的元素数）。"),
    choice("simd-reduce", "GPU 上做 sum-reduction 的经典做法是？",
           ["树形归约：线程两两配对累加，每轮活跃线程减半，$\\log n$ 轮完成",
            "每个线程读完全部数据", "顺序累加"], 0,
           "并行归约是 GPU 编程第一课：块内先共享内存树形归约，再跨块归约；每轮活跃线程减半。"),
    blank("strided-matmul", "矩阵乘法里 B 的访存模式是沿（　）维跳跃的（行主序下），这正是转置/交换布局能提速的原因。",
          ["k"], "$C[i,j]=\\sum_k A[i,k]B[k,j]$：B 沿 k 前进、沿 j 跳列，跨列步长是整行；把 B 转置或分块后访存连续。"),
]

P["l10-large-models"] = [
    choice("parallel-which", "把一个装不下的模型按层切开、各卡算不同层的并行方式叫？",
           ["流水线并行（pipeline parallelism）", "数据并行", "张量并行"], 0,
           "三种基本并行：数据并行（各卡同一份模型不同批）、流水线并行（按层切分接力）、张量并行（把单层矩阵乘切开）；大模型训练三者叠加。"),
    choice("mixed-precision", "混合精度训练的关键配套技术是？",
           ["损失缩放（loss scaling）：把损失放大避免小梯度下溢成 0，更新前再缩回",
            "随机舍入", "把所有数乘以 2"], 0,
           "fp16 表示范围小、小梯度会变 0；loss scaling 放大梯度利用 fp16 的动态范围，权重更新用 fp32 主副本累积。"),
    blank("big-model-parallel", "数据并行每张卡各有一份完整模型、各自算梯度，最后一步要做的操作是把所有卡的梯度（　）。",
          ["平均", "求平均", "all-reduce 平均"], "梯度 all-reduce 平均后各卡同步更新，模型副本保持一致。"),
]

P["l11-generative"] = [
    choice("gan-two-nets", "GAN 的两个网络与它们的训练目标？",
           ["生成器让判别器把自己造的样本判为真；判别器学着分辨真伪（极小极大博弈）",
            "两个网络都学着生成图像", "判别器直接输出图像"], 0,
           "$\\min_G \\max_D V(D,G)$：D 最大化分辨力，G 最小化被识破概率；JS 散度视角下两者在对抗中共同进化。"),
    choice("gan-mode-collapse", "模式崩塌（mode collapse）指的是？",
           ["生成器只会输出少数几种样本，丢掉了数据分布的多样性",
            "训练发散到 NaN", "判别器过拟合"], 0,
           "对抗训练不稳定的典型病症：G 找到几个能骗过 D 的「安全」输出就反复生成；DCGAN 等结构设计与训练技巧缓解之。"),
    blank("gan-loss-name", "判别器的损失通常写成二分类交叉熵：把真样本判为真的项 + 把假样本判为（　）的项。填那个字。",
          ["假", "伪"], "$L_D = -\\log D(x) - \\log(1-D(G(z)))$：两项分别拉高真样本、压低假样本的判真概率。"),
]

P["l12-rnns"] = [
    choice("rnn-cell", "「RNN 单元」指的是？",
           ["一个时间步的计算：$h_t = \\tanh(W_h h_{t-1} + W_x x_t + b)$",
            "整条序列的网络", "只有一层没有循环"], 0,
           "RNN 沿时间展开后每步同一个单元、同一组权重：这就是参数共享在序列上的形态；BPTT 沿展开图反传。"),
    choice("lstm-why", "LSTM 相对朴素 RNN 解决的核心问题？",
           ["长程依赖：门控与细胞状态让梯度沿时间稳定流动，缓解梯度消失",
            "参数更少", "不需要激活函数"], 0,
           "细胞状态 $c_t$ 沿时间近似恒等传递（加法路径），遗忘/输入门控制读写；梯度有「高速公路」可走。"),
    blank("lstm-gates", "LSTM 的三个门：遗忘门、输入门、（　）门（控制细胞状态有多少输出给隐藏状态）。填中文门名。",
          ["输出"], "遗忘门 $f_t$、输入门 $i_t$、输出门 $o_t$；$c_t = f_t \\odot c_{t-1} + i_t \\odot \\tilde{c}_t$，$h_t = o_t \\odot \\tanh(c_t)$。"),
]

P["l13-transformers"] = [
    choice("attention-formula", "缩放点积注意力 $\\mathrm{Attention}(Q,K,V)=\\mathrm{softmax}(\\frac{QK^T}{\\sqrt{d_k}})V$ 里除以 $\\sqrt{d_k}$ 的原因？",
           ["防止点积随维度增大而变大，softmax 进入饱和区梯度消失",
            "让概率和为 1", "减少计算量"], 0,
           "点积是 $d_k$ 项求和，方差随 $d_k$ 线性增长；除以 $\\sqrt{d_k}$ 把方差拉回常数，softmax 保持温和的分布。"),
    choice("mha-why", "多头注意力相对单头的好处？",
           ["每组头在不同子空间学不同关系（有的盯语法、有的盯位置），信息路径更多",
            "计算量更小", "不需要位置信息"], 0,
           "多头把 $d_{model}$ 切成 $h$ 份子空间并行做注意力再拼接；单头很难同时拟合多种依赖模式。"),
    blank("pos-encoding-why", "自注意力本身对位置无感，Transformer 靠（　）（三个字）把位置信息注入输入表示。",
          ["位置编码"], "位置编码（正弦版或可学习版）加到词嵌入上；没有它，打乱词序注意力输出不变。"),
]

P["l14-deployment"] = [
    choice("mlc-idea", "机器学习编译（MLC）的核心思想是？",
           ["把「模型计算」当编译问题：算子融合、内存规划、目标代码生成，端到端优化成可部署产物",
            "把 Python 编译成 C++ 就完了", "只能做模型压缩"], 0,
           "MLC 把计算图 lowering 到目标后端：fuse 算子减少中间张量与访存、规划内存复用、再生成 CPU/GPU/专用硬件代码——TVM 式路线。"),
    choice("operator-fusion", "算子融合（operator fusion）直接优化的是什么？",
           ["访存：把多个相邻算子合成一个 kernel，中间结果留在寄存器/缓存，不写回显存",
            "浮点精度", "模型结构"], 0,
           "访存是深度学习推理的主要瓶颈；逐算子调度时中间张量写回内存再读出，融合后一次读写完成多步计算。"),
    blank("deploy-flow", "训练好的模型部署前的典型流水线：导出计算图 → 编译优化（融合、量化、内存规划）→（　）到目标设备执行。括号里两个字的动词。",
          ["生成", "lowering", "编译生成"], "graph IR → 融合/量化/规划 → 目标代码（TIR/LLVM/CUDA）→ 设备执行；部署侧还常配动态批处理与服务化接口。"),
]

P["guide"] = []
P["hw0-softmax"] = []
P["hw1-autodiff"] = []
P["hw2-nn-library"] = []
P["hw3-ndarray"] = []
P["hw4-kernels"] = []


def build():
    items_by_id = {}
    for (lid, title, periods, parts, pdfs) in LECTURES:
        it = lecture_item(lid, title, periods, parts, pdfs)
        it["practice"] = P.get(lid, [])
        items_by_id[lid] = it
    for (aid, title, periods, _after, note, repo) in ASSIGNMENTS:
        items_by_id[aid] = assignment_item(aid, title, periods, note, repo)

    exam = {
        "id": "exam-final", "kind": "exam", "title": "结课考核（限时测验）", "periods": 2,
        "pages": [{"id": "exam-final", "title": "结课考核：范围与复习指引"}],
        "videos": [], "links": [], "practice": [],
    }

    guide = {
        "id": "guide", "kind": "reading", "title": "学习指南：这门课怎么学、作业怎么交",
        "periods": 1,
        "pages": [{"id": "guide", "title": "学习指南"}],
        "videos": [vid(1, "第 1 讲试看 · Lecture 1 · Why Deep Learning Systems?")],
        "links": [
            {"kind": "website", "label": "官方课程主页（课程表、录像、幻灯片与作业入口）", "url": "https://dlsyscourse.org/"},
            {"kind": "labs", "label": "官方作业仓库（HW0–HW4，Needle 框架源码）", "url": "https://github.com/dlsyscourse"},
        ],
        "practice": [],
    }
    m1 = {"id": "foundations", "title": "模块一：基础与自动微分",
          "summary": "导论、Softmax 回归、手动反向传播、自动微分框架（第 1–5 讲 + 作业 0、1）",
          "items": [guide] + [items_by_id[x] for x in
                    ["l01-introduction", "l02-softmax-regression", "hw0-softmax", "l03-manual-neural-nets",
                     "l04-autodiff", "hw1-autodiff"]]}
    m2 = {"id": "nn-library", "title": "模块二：神经网络库",
          "summary": "优化与初始化、库抽象、归一化与正则化（第 6–9 讲 + 作业 2）",
          "items": [items_by_id[x] for x in
                    ["l05-optimization", "l06-nn-library", "l07-normalization", "hw2-nn-library"]]}
    m3 = {"id": "cnn-hardware", "title": "模块三：卷积与硬件加速",
          "summary": "卷积网络与实现、硬件/GPU 加速、NDArray 底层（第 10–14 讲 + 作业 3、4）",
          "items": [items_by_id[x] for x in
                    ["l08-convnets", "hw4-kernels", "l09-hardware", "hw3-ndarray"]]}
    m4 = {"id": "advanced", "title": "模块四：大模型、序列与部署",
          "summary": "训练大模型、生成模型、序列建模、Transformer、部署与机器学习编译（第 15–24 讲）",
          "items": [items_by_id[x] for x in
                    ["l10-large-models", "l11-generative", "l12-rnns", "l13-transformers", "l14-deployment"]]}
    m5 = {"id": "final", "title": "结课考核", "summary": "覆盖全部讲次的限时测验",
          "items": [exam]}
    modules = [m1, m2, m3, m4, m5]

    old = json.load(open(OUT, encoding="utf8"))
    pkg = {
        "format": "hiana-course@1",
        "slug": "cmu10-414",
        "title": "CMU 10-414/714：深度学习系统（Deep Learning Systems: Algorithms and Implementation）",
        "titleEn": "CMU 10-414/714: Deep Learning Systems",
        "category": old.get("category", "机器学习系统"),
        "provider": "CMU",
        "instructors": ["Zico Kolter", "Tianqi Chen（陈天奇）"],
        "language": old.get("language", "Python, C++"),
        "prerequisites": old.get("prerequisites", ""),
        "difficulty": 4,
        "hours": "100 小时",
        "summary": old.get("summary", ""),
        "tags": ["深度学习系统", "自动微分", "GPU", "编译", "机器学习框架"],
        "license": ("课程材料 © CMU 10-414/714 课程组（dlsyscourse.org，公开讲义与 Needle 作业框架）；"
                    "B 站录像为 2022 公开课官方视频的转载（up 主转载自官方 YouTube 频道）；"
                    "站内讲义为海纳协会依据课程幻灯片与讲义整理编写的中文学习笔记，附机器辅助翻译的英文对照，非官方译文；"
                    "介绍文字 © csdiy.wiki（MIT 许可）"),
        "intro": old.get("intro", {}),
        "links": [
            {"kind": "website", "label": "官方课程网站（dlsyscourse.org）", "url": "https://dlsyscourse.org"},
            {"kind": "notes", "label": "官方讲次页（幻灯片与视频）", "url": "https://dlsyscourse.org/lectures/"},
            {"kind": "video", "label": "视频 · B 站转载合集（2022 公开课 24 讲）", "url": BILI_ZH},
            {"kind": "video", "label": "视频 · B 站转载合集（含预告片 25 分 P）", "url": "https://www.bilibili.com/video/BV1Rg4y137jH"},
            {"kind": "video", "label": "视频 · 官方 YouTube 频道（Deep Learning Systems Online Course）", "url": "https://www.youtube.com/@deeplearningsystemscourse1116/videos"},
            {"kind": "assignments", "label": "官方作业（HW0–HW4，Needle 框架）", "url": "https://dlsyscourse.org/assignments/"},
        ],
        "modules": modules,
    }
    with open(OUT, "w", encoding="utf8") as f:
        json.dump(pkg, f, ensure_ascii=False, indent=1)
    n_items = sum(len(m["items"]) for m in modules)
    n_pr = sum(len(it["practice"]) for m in modules for it in m["items"])
    n_periods = sum(it["periods"] for m in modules for it in m["items"])
    print(f"course.json：{len(modules)} 模块、{n_items} 条目、{n_pr} 练手题、{n_periods} 节（约 {round(n_periods*45/60)} 小时）")


if __name__ == "__main__":
    build()
