#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""CS336 结课考核生成（content/exams/cs336-final.json，hiana-exam@1）。

覆盖官方 17 讲核心考点，24 题、5 大题、共 100 分。每道数值题的答案在本脚本内
用 Python 重算校验（CHECKS 表），不过不写文件。改编口径：题目为海纳协会依据
官方讲座内容与官方作业改编，仅协会内部学习交流。

用法：python3 scripts/courses/cs336/gen_exam.py
"""
import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "content" / "exams" / "cs336-final.json"

CHECKS = []


def _reg(qid, declared, expr):
    CHECKS.append((qid, declared, expr))


def text(qid, pts, prompt, accept, explain):
    return {"id": qid, "type": "text", "points": pts, "prompt": prompt, "accept": accept, "explain": explain}


def choice(qid, pts, prompt, options, answer, explain):
    return {"id": qid, "type": "choice", "points": pts, "prompt": prompt, "choices": options, "answer": answer, "explain": explain}


def multi(qid, pts, prompt, options, answers, explain):
    return {"id": qid, "type": "multi", "points": pts, "prompt": prompt, "choices": options, "answers": answers, "explain": explain}


S1 = "第 1 大题：分词与资源核算（20 分）"
S2 = "第 2 大题：架构与专家混合（20 分）"
S3 = "第 3 大题：系统与并行（20 分）"
S4 = "第 4 大题：缩放定律与数据（20 分）"
S5 = "第 5 大题：后训练与对齐（20 分）"

EXAM = {
    "format": "hiana-exam@1",
    "id": "cs336-final",
    "course": "cs336",
    "item": "exam-final",
    "title": "结课考核（覆盖 CS336 第 1–17 讲核心考点）",
    "source": "Stanford CS336 Language Modeling from Scratch（2026 春，官方讲座与作业改编）",
    "license": "题目为海纳协会依据斯坦福 CS336 官方讲座内容改编（stanford-cs336，MIT 许可）；仅协会内部学习交流使用。",
    "minutes": 75,
    "pass": 0.7,
    "certificate": False,
    "intro": (
        "范围：分词与算力核算、Transformer 架构与 MoE、GPU 与 FlashAttention、并行训练、缩放定律、推理与 KV 缓存、"
        "评估与数据工程、SFT/RLHF/RLVR 与 GRPO——对应讲义 1–17 与站内作业 1–5。\n\n"
        "- 限时 75 分钟，点「开始」后计时，到时自动交卷；作答自动保存。\n"
        "- 可以看讲义和自己的笔记，**不能**用 AI，也不要和别人讨论；测验进行中作业台的 AI 助教会停用。\n"
        "- 数值题算出准确值（按题目要求保留位数）；填空题忽略首尾空白。交卷后能看到每题得分、答案和讲解，可以重考，成绩取最好的一次。"
    ),
    "sections": [
        {
            "title": S1,
            "intro": "",
            "questions": [
                text("q1", 4,
                     "官方作业 1 的字节级 BPE 初始词表有 256 个字节值。训练时再学 50 个合并，最终词表大小是多少？",
                     ["306"],
                     "每个合并给词表加一个新符号：256 + 50 = 306（特殊符号另计）。这是官方作业 1 的直接考点。"),
                choice("q2", 5,
                       "参数量 $N = 1.5\\times 10^9$ 的模型训练 $D = 2\\times 10^9$ 个 token，总训练 FLOPs $\\approx 6ND$ 是多少？",
                       ["$1.8\\times 10^{19}$", "$9\\times 10^{18}$", "$1.8\\times 10^{18}$", "$3\\times 10^{19}$"],
                       0,
                       "$6 \\times 1.5\\times 10^9 \\times 2\\times 10^9 = 1.8\\times 10^{19}$。6ND 是第 2 讲资源核算的出发点。"),
                text("q3", 5,
                     "一个 $13\\times 10^9$ 参数的模型，权重按 bf16（2 字节/参数）存放，仅权重就要多少 GiB 显存（保留 1 位小数）？",
                     ["24.2", "24.2 GiB"],
                     "$13\\times 10^9 \\times 2 / 2^{30} = 24.19$ GiB。经验速记：$10^9$ 参数 bf16 约 2 GiB。"),
                choice("q4", 3,
                       "反向传播的 FLOPs 大约是前向传播的几倍？",
                       ["约 2 倍", "约 1 倍", "约 4 倍", "取决于词表大小"], 0,
                       "反向要算权重与输入两条链路，经验上约 2 倍前向，合计训练 $\\approx$ 前向 3 倍、即每 token 每参数 6 FLOPs。"),
                choice("q5", 3,
                       "「算术强度」的定义是？",
                       ["每读写一字节显存所完成的 FLOPs 数", "每秒浮点运算数", "张量核心个数乘频率", "显存带宽的倒数"], 0,
                       "算术强度 = 计算量 / 访存量，决定算子在 roofline 上是计算受限还是带宽受限。"),
            ],
        },
        {
            "title": S2,
            "intro": "",
            "questions": [
                choice("q6", 4,
                       "现代开源大模型（Llama、Qwen 等）的归一化层普遍采用什么组合？",
                       ["Pre-Norm + RMSNorm", "Post-Norm + LayerNorm", "BatchNorm", "不加归一化"], 0,
                       "Pre-Norm 让残差主干梯度直通、深层训练稳定；RMSNorm 去掉均值与偏置项，更省算，效果不减。"),
                text("q7", 4,
                     "RMSNorm 公式 $\\mathrm{RMSNorm}(x) = x/\\sqrt{\\mathrm{mean}(x^2)+\\epsilon}$。向量 $x=(1,2,3)$（$g=1$）：分母里的 $\\sqrt{\\mathrm{mean}(x^2)}$ 等于多少（保留 4 位小数）？",
                     ["2.1602", "2.16"],
                     "$\\mathrm{mean}(x^2) = (1+4+9)/3 = 14/3 \\approx 4.6667$，开方 $\\approx 2.1602$。"),
                choice("q8", 4,
                       "RoPE 旋转位置编码最重要的性质是？",
                       ["内积只依赖相对位置 $m-n$", "把位置加进 embedding", "让位置编码可训练", "只对最后一层生效"], 0,
                       "$\\langle R_m q, R_n k\\rangle$ 只含 $m-n$：注意力天然获得相对位置感知，且可对角度做插值外推。"),
                text("q9", 4,
                     "8 个等规模专家、Top-2 路由（忽略路由与共享参数）。总参数量 92B 的 MoE 模型推理一个 token 激活多少 B 参数？",
                     ["23", "23B"],
                     "每专家 $92/8 = 11.5$B，激活 2 个：$11.5\\times 2 = 23$B。总参数存知识、激活参数算算力。"),
                multi("q10", 4,
                      "关于 MoE（专家混合），下列说法正确的有哪些？",
                      ["需要辅助负载均衡损失，否则路由会赢者通吃", "每个 token 只激活一小部分专家，算力远小于总参数量",
                       "专家之间彼此串联、逐个处理同一个 token", "推理一个 token 时所有专家都要各算一遍前向"],
                      [0, 1],
                      "负载均衡损失防「赢者通吃」；稀疏激活正是 MoE 省算力的机制。后两个说法与 Top-k 稀疏路由矛盾。"),
            ],
        },
        {
            "title": S3,
            "intro": "",
            "questions": [
                text("q11", 4,
                     "KV 缓存显存：batch=1，$L=24$ 层，每层 8 头、每头 $d_h=64$，序列长 1024，fp16 存 K、V。共多少 MiB？",
                     ["48"],
                     "每 token 每层 $2\\times 8\\times 64$ 个元素 $\\times$ 2 字节 = 2048 B；全层 $\\times 24$ = 48 KB/token；$\\times 1024$ token = 48 MiB。"),
                multi("q12", 4,
                      "关于 FlashAttention，正确的说法有哪些？",
                      ["把 softmax 分块在线计算，从不把 $T\\times T$ 注意力矩阵写回 HBM", "计算结果是精确的，不是对注意力的近似",
                       "比标准注意力更省 FLOPs（渐近阶更低）", "需要维护运行最大值与运行和两个统计量"],
                      [0, 1, 3],
                      "FlashAttention 省的是显存与访存（IO），FLOPs 渐近阶不变；它靠 online softmax 的 $m$、$l$ 两个统计量保证精确。"),
                text("q13", 4,
                     "流水线并行：$p=4$ 个流水级、一个 batch 切成 $m=28$ 个 micro-batch。空泡占比 $\\dfrac{p-1}{m+p-1}$ 是百分之几（保留 2 位小数）？",
                     ["9.68", "9.68%", "9.7"],
                     "$(4-1)/(28+4-1) = 3/31 = 9.68\\%$。加大 micro-batch 数能把空泡摊薄。"),
                choice("q14", 4,
                       "ZeRO 的三档里，把「优化器状态、梯度、参数」全都按卡分片的是哪一档？",
                       ["ZeRO-3", "ZeRO-1", "ZeRO-2", "ZeRO-0.5"], 0,
                       "ZeRO-1 只分片优化器状态，ZeRO-2 加梯度，ZeRO-3 连参数一起分（FSDP 即这一档）。"),
                text("q15", 4,
                     "纯数据并行，8 卡，$10^9$ 参数、bf16（2 B/参数）。环形 all-reduce 一步要搬运的总字节数 $= \\dfrac{2(N-1)}{N}\\cdot P\\cdot p$，其中 $N=8$。合多少 GiB（保留 2 位小数）？",
                     ["3.26", "3.25"],
                     "$\\frac{2\\times 7}{8}\\times 2\\times 10^9 = 3.5\\times 10^9$ B $= 3.26$ GiB。all-reduce = reduce-scatter + all-gather 两趟。"),
            ],
        },
        {
            "title": S4,
            "intro": "",
            "questions": [
                text("q16", 4,
                     "按 Chinchilla 配比 $D = 20N$、$C = 6ND$。总算力 $C = 1.2\\times 10^{20}$ FLOPs 时的最优参数量 $N$ 是多少（写成 $a\\times 10^b$ 或纯数字）？",
                     ["1e9", "1×10^9", "1*10^9", "1000000000", "1.0e9"],
                     "$C = 6rN^2 \\Rightarrow N = \\sqrt{C/(6r)} = \\sqrt{1.2\\times 10^{20}/120} = 10^9$。此时 $D = 2\\times 10^{10}$ token，恰好 20 token/参数。"),
                choice("q17", 4,
                       "Kaplan 2020 与 Chinchilla 2022 的关键分歧是？",
                       ["Kaplan 主张优先扩模型（$N\\propto C^{0.73}$）；Chinchilla 证明参数与数据应同步扩（各 $\\propto C^{0.5}$）",
                        "两者结论一致", "Kaplan 认为数据最重要", "Chinchilla 推翻了幂律"], 0,
                       "Kaplan 的学习率与数据配比没调到位，高估了「模型优先」；Chinchilla 拟合出 $\\approx$20 token/参数的算力最优配比。"),
                text("q18", 4,
                     "模型交叉熵损失为 3.2 nats/token，困惑度 $\\mathrm{PPL} = e^{L}$ 是多少（保留 2 位小数）？",
                     ["24.53", "24.5"],
                     "$e^{3.2} = 24.53$。困惑度把损失指数化成「每步等效候选词数」。"),
                choice("q19", 4,
                       "「逐字节相同的文档」与「改动过几个字的相似文档」分别用什么手段去重？",
                       ["精确去重（哈希）；近似去重（MinHash + LSH）", "都用精确去重", "都用 MinHash",
                        "精确去重靠模型，近似去重靠人工"], 0,
                       "哈希抓完全相同；MinHash 签名 + 局部敏感哈希按 Jaccard 相似度抓「近重复」。"),
                multi("q20", 4,
                      "下列哪些是 Gopher 式质量过滤的真实启发式规则？",
                      ["文档词数落在合理区间", "平均词长落在合理区间", "重复行占比过高则剔除", "按点赞数排序保留热门文档"],
                      [0, 1, 2],
                      "词数、平均词长、重复行占比都是经典规则；点赞数不在 Gopher 规则里（网页快照根本没有这个信号）。"),
            ],
        },
        {
            "title": S5,
            "intro": "",
            "questions": [
                choice("q21", 5,
                       "SFT（监督微调）的损失只对哪些 token 求？",
                       ["助手回答部分的 token（提示部分用损失掩码盖住）", "全部 token", "只对第一个 token", "只对标点符号"], 0,
                       "只教「怎么答」不教「背提示」，所以提示区 mask 掉、对 completion 求交叉熵。"),
                text("q22", 5,
                     "DPO 损失 $-\\log\\sigma\\left(\\beta\\left[(\\text{pol}_c-\\text{ref}_c)-(\\text{pol}_r-\\text{ref}_r)\\right]\\right)$。$\\beta=0.2$，四个 log 概率依次为 $-1.0,\\,-1.2,\\,-1.5,\\,-0.9$。损失是多少（保留 4 位小数）？",
                     ["0.6163", "0.616"],
                     "括号内 $= (0.2) - (-0.6) = 0.8$，乘 $\\beta$ 得 0.16；$-\\ln\\sigma(0.16) = 0.6163$。"),
                text("q23", 5,
                     "GRPO 组内 8 个采样的奖励 $[1,1,1,0,0,0,0,0]$。按「减组均值」计算第一个样本的优势是多少？",
                     ["0.625"],
                     "组均值 $= 3/8 = 0.375$，首样本优势 $= 1 - 0.375 = 0.625$。组内归一化正是 GRPO 名字的由来。"),
                choice("q24", 5,
                       "GRPO 相对 PPO 的关键简化是？",
                       ["去掉价值网络（critic），用同 prompt 一组采样的平均奖励当基线", "去掉奖励信号", "不需要策略网络", "只用监督学习"], 0,
                       "critic 又贵又难训；组内均值替代基线后省一半显存与计算，数学上仍是策略梯度。"),
            ],
        },
    ],
}

# ---------------- 数值答案自检（不过不写出） ----------------
_reg("q1", 306.0, "256 + 50")
_reg("q2", 1.8e19, "6*1.5e9*2e9")
_reg("q3", 24.2, "round(13e9*2/2**30, 1)")
_reg("q7", 2.1602, "round(math.sqrt(14/3), 4)")
_reg("q9", 23.0, "92/8*2")
_reg("q11", 48.0, "2*24*1024*8*64*2/2**20")
_reg("q13", 9.68, "round(3/31*100, 2)")
_reg("q15", 3.26, "round(2*7/8*2e9/2**30, 2)")
_reg("q16", 1e9, "math.sqrt(1.2e20/120)")
_reg("q18", 24.53, "round(math.e**3.2, 2)")
_reg("q22", 0.6163, "round(-math.log(1/(1+math.exp(-0.2*(((-1.0)-(-1.2)) - ((-1.5)-(-0.9)))))), 4)")
_reg("q23", 0.625, "1-3/8")


def verify():
    bad = 0
    ns = {"math": math}
    for qid, declared, expr in CHECKS:
        got = float(eval(expr, ns))  # noqa: S307
        if abs(got - float(declared)) > 1e-9 * max(1.0, abs(float(declared))):
            print(f"✗ {qid}: 声明 {declared}，重算 {got}")
            bad += 1
    # 结构自检：分数合计 100、题数、item 一致、下标合法、multi 升序
    n_q = 0
    total = 0.0
    seen = set()
    for s in EXAM["sections"]:
        for q in s["questions"]:
            n_q += 1
            total += q["points"]
            if q["id"] in seen:
                print(f"✗ 题号重复 {q['id']}")
                bad += 1
            seen.add(q["id"])
            if q["type"] == "choice" and not (0 <= q["answer"] < len(q["choices"])):
                print(f"✗ {q['id']} choice 下标越界")
                bad += 1
            if q["type"] == "multi" and (not q["answers"] or any(a >= len(q["choices"]) for a in q["answers"])):
                print(f"✗ {q['id']} multi 下标越界")
                bad += 1
            if q["type"] == "text" and not q["accept"]:
                print(f"✗ {q['id']} text 无 accept")
                bad += 1
    if abs(total - 100) > 1e-9:
        print(f"✗ 总分 {total} ≠ 100")
        bad += 1
    if n_q < 20:
        print(f"✗ 题数 {n_q} < 20")
        bad += 1
    course = json.loads((ROOT / "content/courses/cs336/course.json").read_text(encoding="utf-8"))
    items = [it["id"] for m in course["modules"] for it in m["items"]]
    if EXAM["item"] not in items:
        print(f"✗ item {EXAM['item']} 不在 course.json 条目里")
        bad += 1
    return bad, n_q, total


def main():
    bad, n_q, total = verify()
    if bad:
        print(f"{bad} 个自检问题，不写出")
        sys.exit(1)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(EXAM, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"✓ cs336-final.json 写出：{len(EXAM['sections'])} 大题 / {n_q} 小题 / 共 {total} 分 / 限时 {EXAM['minutes']} 分钟；数值答案全部重算通过")


if __name__ == "__main__":
    main()
