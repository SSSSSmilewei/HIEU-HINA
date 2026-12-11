#!/usr/bin/env python3
"""cmu10-414 结课考核生成：content/exams/cmu10-414-final.json。

设计：改编自课程各讲核心概念与站内作业同型计算题（hiana-exam@1，20 题 100 分）。
逐题验算：全部数值题在脚本内独立计算核对（Adam、注意力、气泡率、卷积算术），
任何一题验算不过即中止、不写文件。

用法：python3 scripts/courses/cmu10-414/gen_exams.py
"""

import json
import math
import os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "../../.."))
OUT = os.path.join(ROOT, "content/exams/cmu10-414-final.json")


def choice(qid, prompt, options, answer, explain, points=5):
    return {"id": qid, "type": "choice", "points": points, "prompt": prompt,
            "choices": options, "answer": answer, "explain": explain}


def text(qid, prompt, accept, explain, points=5):
    return {"id": qid, "type": "text", "points": points, "prompt": prompt,
            "accept": accept, "explain": explain}


# ---------------------------------------------------------------- 验算

LSE_21 = 2 + math.log(1 + math.exp(-1))          # scores (2, 1) 的 logsumexp
assert abs(LSE_21 - 2.313262) < 5e-7

# Adam 一步：θ=1.0、g=1.0、α=0.1、默认超参
_m = 0.9 * 0 + 0.1 * 1.0
_v = 0.999 * 0 + 0.001 * 1.0
_mh = _m / (1 - 0.9 ** 1)
_vh = _v / (1 - 0.999 ** 1)
ADAM_1 = 1.0 - 0.1 * _mh / (math.sqrt(_vh) + 1e-8)
assert abs(ADAM_1 - 0.9) < 1e-6

# 卷积算术：32×32×3、5×5×3 的 6 个核、pad 2、stride 1
CONV_OUT = (32 + 2 * 2 - 5) // 1 + 1
assert CONV_OUT == 32
CONV_PARAMS = (5 * 5 * 3 + 1) * 6
assert CONV_PARAMS == 456

# im2col 行数：4×4 图、2×2 核、stride 1、pad 0
IM2COL_ROWS = ((4 - 2) // 1 + 1) ** 2
assert IM2COL_ROWS == 9

# 注意力：2 个 token、dk=1，Q=[[1],[2]]，K 同
def softmax(xs):
    m = max(xs)
    es = [math.exp(x - m) for x in xs]
    z = sum(es)
    return [e / z for e in es]

ATTN_ROW1 = softmax([1 * 1 / math.sqrt(1), 1 * 2 / math.sqrt(1)])
assert abs(ATTN_ROW1[0] - 0.2689) < 5e-5 and abs(ATTN_ROW1[1] - 0.7311) < 5e-5

# 流水线气泡率：p=4 级、m=8 个微批
BUBBLE = (4 - 1) / (8 + 4 - 1)
assert abs(BUBBLE - 0.2727) < 5e-5

# 门模式：f = x·y 在 (4, 3)
assert 4 * 3 == 12 and 3 * 4 == 12


def build():
    s1 = {
        "title": "第 1 大题：Softmax 与自动微分（20 分）",
        "intro": "",
        "questions": [
            choice("f-softmax-grad", "Softmax + 交叉熵损失对得分 $s$ 的梯度是？",
                   ["$p - y$（概率减 one-hot 标签）", "$p \\times y$", "$s - y$"], 0,
                   "$\\partial L/\\partial s = p - \\mathbb{1}_y$：这个简洁形式是整门课反向传播的起点。"),
            text("f-lse", "两类得分为 $(2, 1)$，它的 LogSumExp $= m + \\log\\sum e^{s_k - m}$ 是多少？（保留 6 位小数）",
                 ["2.313262", "2.3133", "2.31", "2.31326"], "减最大值 2 后 $\\mathrm{lse} = 2 + \\log(1 + e^{-1}) \\approx 2.313262$。"),
            choice("f-stable", "数值稳定的 softmax 在做指数前要做哪一步？",
                   ["每个得分减去该行最大值", "对得分取对数", "把得分归一化到单位长度"], 0,
                   "减最大值后最大项为 $e^0=1$、分母至少为 1，指数不会上溢；数学上完全等价。"),
            text("f-mulgate", "$f = x \\cdot y$ 在 $(x, y) = (4, 3)$ 处，$\\partial f/\\partial y$ 等于多少？",
                 ["4", "4.0"], "乘法门互换：$\\partial f/\\partial y = x = 4$、$\\partial f/\\partial x = y = 3$。"),
        ],
    }
    s2 = {
        "title": "第 2 大题：网络模块与优化器（20 分）",
        "intro": "",
        "questions": [
            choice("f-adam-beta", "Adam 优化器的默认（论文推荐）$\\beta_1$ 是多少？",
                   ["0.9", "0.99", "0.999"], 0, "$\\beta_1 = 0.9$、$\\beta_2 = 0.999$ 是官方默认组合。"),
            text("f-adam-step", "参数 $\\theta = 1.0$，梯度 $g = 1.0$，学习率 $\\alpha = 0.1$，$\\beta_1 = 0.9$、$\\beta_2 = 0.999$、$\\epsilon = 10^{-8}$。"
                 "做一步 Adam 更新后 $\\theta$ 是多少？（保留 6 位小数）",
                 ["0.9", "0.90", "0.900000"],
                 "$m_1 = 0.1$、$v_1 = 0.001$，偏差修正 $\\hat m = 1.0$、$\\hat v = 1.0$，"
                 "$\\theta = 1.0 - 0.1 \\cdot 1/(1+10^{-8}) \\approx 0.900000$——第一步几乎就是走一个完整学习率。"),
            choice("f-ln-dim", "LayerNorm 沿哪个维度计算均值与方差？",
                   ["特征维：每个样本自己归一化", "批维：每个特征跨样本统计", "时间维"], 0,
                   "LayerNorm 逐样本、沿特征；BatchNorm 相反。序列模型与小批场景 LayerNorm 更稳，是 Transformer 的标配。"),
            choice("f-he", "配合 ReLU 的初始化应该用哪个方案、方差取多少？",
                   ["Xavier：$1/n_{in}$", "He：$2/n_{in}$（ReLU 只激活一半，方差要加倍）", "全零初始化"], 1,
                   "He 初始化（Kaiming）让 ReLU 网络每层输出方差保持稳定；全零会让所有神经元学成一样。"),
        ],
    }
    s3 = {
        "title": "第 3 大题：卷积与硬件（20 分）",
        "intro": "",
        "questions": [
            text("f-conv-size", "输入 $32 \\times 32 \\times 3$，卷积核 $5 \\times 5$，padding 2，stride 1，输出的空间尺寸（高=宽）是多少？",
                 ["32", "32×32", "32 x 32"],
                 "$O = \\lfloor (32 + 2\\cdot2 - 5)/1 \\rfloor + 1 = 32$：padding 2 恰好保持尺寸。"),
            text("f-conv-params", "上一题的卷积层有 6 个输出通道（输入 3 通道、含偏置），它一共有多少个参数？",
                 ["456"], "$(5\\cdot5\\cdot3 + 1) \\times 6 = 456$：每个核 75 个权重加 1 个偏置，共 6 组。"),
            text("f-im2col-rows", "$4 \\times 4$ 图像、$2 \\times 2$ 卷积核、stride 1、无填充，im2col 矩阵有多少行？",
                 ["9"], "$R = 3$ 个输出位置，im2col 每个位置一行，共 $R^2 = 9$ 行、每行 $K^2 = 4$ 列。"),
            choice("f-tiling", "分块（tiling）矩阵乘法加速的根本原因是？",
                   ["减少了乘法次数",
                    "块内数据装进缓存被反复复用，访存次数大幅下降（计算/访存比上升）",
                    "让 CPU 频率更高"], 1,
                   "朴素三重循环每次乘加都要重新访存；分块把访存量降到 $\\Theta(NMK/\\sqrt{S})$，是第 11 讲的核心推导。"),
        ],
    }
    s4 = {
        "title": "第 4 大题：序列与注意力（20 分）",
        "intro": "",
        "questions": [
            choice("f-lstm-gates", "下面哪个**不是** LSTM 的门？",
                   ["遗忘门", "输入门", "乘法门", "输出门"], 2,
                   "LSTM 三门：遗忘 $f_t$、输入 $i_t$、输出 $o_t$；细胞状态 $c_t = f_t \\odot c_{t-1} + i_t \\odot \\tilde c_t$ 沿时间近似恒等传递，缓解梯度消失。"),
            choice("f-attn-scale", "缩放点积注意力除以 $\\sqrt{d_k}$ 的原因是？",
                   ["防止点积随维度增大而过大、softmax 饱和导致梯度消失",
                    "让概率和为 1", "减少计算量"], 0,
                   "点积是 $d_k$ 项求和、方差随 $d_k$ 线性增长；除 $\\sqrt{d_k}$ 把方差拉回常数。"),
            text("f-attn-weights", "两个 token 的查询与键：$q_1 = k_1 = [1]$、$q_2 = k_2 = [2]$（即 $d_k = 1$）。"
                 "第 1 个查询的注意力权重是多少？（两个数，保留 4 位小数，空格分隔）",
                 ["0.2689 0.7311"], "得分 $[1, 2]$，$\\mathrm{softmax} = [0.2689, 0.7311]$——缩放因子 $\\sqrt{1} = 1$ 不影响。"),
            choice("f-posenc", "Transformer 必须加位置编码，因为？",
                   ["自注意力对词序天然不变（打乱输入顺序输出不变），位置信息要显式注入",
                    "为了加速训练", "为了省显存"], 0,
                   "自注意力是集合操作；正弦或可学习的位置编码加到词嵌入上补回顺序信息。"),
        ],
    }
    s5 = {
        "title": "第 5 大题：训练大模型与部署（20 分）",
        "intro": "",
        "questions": [
            choice("f-fusion", "算子融合（operator fusion）直接优化的是？",
                   ["访存：多个相邻算子合成一个 kernel，中间结果不落显存",
                    "浮点精度", "模型结构"], 0,
                   "访存是推理的主要瓶颈；融合把多次读写变一次，conv+BN+ReLU 是经典组合。"),
            text("f-bubble", "4 级流水线、8 个微批的流水线并行，气泡率 $(p-1)/(m+p-1)$ 是多少？（保留 4 位小数）",
                 ["0.2727", "3/11", "0.273"], "$(4-1)/(8+4-1) = 3/11 \\approx 0.2727$：微批越多气泡占比越小。"),
            choice("f-lossscale", "fp16 混合精度训练要配损失缩放（loss scaling），它解决什么？",
                   ["小梯度在 fp16 下下溢为 0：放大损失让梯度用满动态范围，更新前再缩回",
                    "梯度爆炸", "学习率过大"], 0,
                   "fp16 动态范围小；缩放保住小梯度的表示，权重用 fp32 主副本累积。"),
            text("f-datapar", "数据并行训练中，每一步反向传播后各卡要对梯度做一次什么操作？（两个字的中文或英文术语）",
                 ["平均", "求平均", "all-reduce", "all-reduce 平均", "归约平均"],
                 "梯度 all-reduce 平均后各卡同步更新，模型副本保持一致。"),
        ],
    }
    exam = {
        "format": "hiana-exam@1",
        "id": "cmu10-414-final",
        "course": "cmu10-414",
        "item": "exam-final",
        "title": "结课考核（改编自课程核心概念与 Needle 作业同型题）",
        "source": "CMU 10-414/714 Deep Learning Systems（dlsyscourse.org）讲义与官方作业 HW0–HW4",
        "license": "题目改编自 CMU 10-414/714 课程材料与 Needle 官方作业（仅供学习交流）；站内改编与判题口径 海纳协会",
        "minutes": 90,
        "pass": 0.7,
        "certificate": True,
        "intro": "范围：全部 14 个主题页——Softmax 与数值稳定、反向传播与自动微分、优化器与初始化、归一化、卷积算术与 im2col、缓存分块与 GPU、RNN/LSTM、注意力与位置编码、分布式训练与部署。\n\n- 限时 90 分钟，点「开始」后计时，到时自动交卷；作答自动保存。\n- 可以看讲义和自己的笔记，**不能**用 AI，也不要和别人讨论；测验进行中作业台的 AI 助教会停用。\n- 计算题算出准确值；填空题忽略首尾空白。交卷后能看到每题得分、答案和讲解，可以重考，成绩取最好的一次。",
        "sections": [s1, s2, s3, s4, s5],
    }
    n = sum(len(s["questions"]) for s in exam["sections"])
    pts = sum(q["points"] for s in exam["sections"] for q in s["questions"])
    assert n == 20 and pts == 100, (n, pts)
    with open(OUT, "w", encoding="utf8") as f:
        json.dump(exam, f, ensure_ascii=False, indent=1)
    print(f"cmu10-414-final.json：{len(exam['sections'])} 大题、{n} 小题、{pts} 分、限时 {exam['minutes']} 分钟")


if __name__ == "__main__":
    build()
