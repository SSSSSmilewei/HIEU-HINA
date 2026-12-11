#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""CS336（Stanford：Language Modeling from Scratch）课程包生成脚本。

学期口径：Stanford 2026 春（cs336.stanford.edu，官方课程表 19 行：17 讲 + 2 场客座讲座；
2025 春全套录像仍在官方频道，作为备用视频源）。

产物：content/courses/cs336/course.json（hiana-course@1），并把 scripts/courses/cs336/pages/
下的 <页 id>.md / <页 id>.en.md 同步过去（页面源文件在本目录维护，不手改产物）。

练习题的数值答案在构建时逐题用 Python 重算校验（check 表），不靠手算。

用法：python3 scripts/courses/cs336/build.py
"""
import json
import math
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
SRC = Path(__file__).resolve().parent
DEST = ROOT / "content" / "courses" / "cs336"

BILI_26 = "https://www.bilibili.com/video/BV12gLx6xEcq"  # 2026 春（中配+中字），分 P = 讲次
BILI_25 = "https://www.bilibili.com/video/BV14X41zZEPh"  # 2025 春（中英字幕），分 P = 讲次
YT_26 = "https://www.youtube.com/playlist?list=PLoROMvodv4rMqXOcazWaTUHhq-yembLCV"
YT_25 = "https://www.youtube.com/playlist?list=PLoROMvodv4rOY23Y0BoGoBGgQ1zmU_MT_"

CHECKS = []  # (题号, 声明值, 重算值)


def _reg(qid, declared, expr):
    CHECKS.append((qid, declared, expr))


def T(qid, prompt, accept, explain, origin="review"):
    return {"id": qid, "type": "text", "prompt": prompt, "answer": accept, "explain": explain, "origin": origin}


def C(qid, prompt, options, answer, explain, origin="review"):
    return {"id": qid, "type": "choice", "prompt": prompt, "options": options, "answer": answer, "explain": explain, "origin": origin}


def videos(n, zh_title):
    """一个讲座条目的视频源：2026 春 B 站分 P（=讲次）、2025 春 B 站备选、官方 YouTube。"""
    return [
        {"kind": "video", "label": f"讲座录像 · 2026 春 第 {n} 讲（中配+中字，B 站）", "url": f"{BILI_26}?p={n}"},
        {"kind": "video", "label": f"讲座录像 · 2025 春 第 {n} 讲（中英字幕，B 站）", "url": f"{BILI_25}?p={n}"},
        {"kind": "video", "label": "官方 2026 春季录像（英文，YouTube 播放列表）", "url": YT_26},
        {"kind": "video", "label": "官方 2025 春季录像（英文，YouTube 播放列表）", "url": YT_25},
    ]


TRACE = "https://cs336.stanford.edu/lectures/?trace=lecture_%02d"
PDF = "https://github.com/stanford-cs336/lectures/blob/main/lecture_%02d.pdf"


def lecture_item(n, item_id, page_id, page_title, title, periods, practice, extra_links, zh_video_note=None):
    mat = {"kind": "notes", "label": "官方讲座材料：可执行讲座（英文）", "url": TRACE % n} if n in (1, 2, 6, 7, 10, 12, 13, 14, 17) else {"kind": "slides", "label": "官方讲座幻灯片（英文 PDF）", "url": PDF % n}
    return {
        "id": item_id,
        "kind": "lecture",
        "title": title,
        "periods": periods,
        "pages": [{"id": page_id, "title": page_title}],
        "videos": videos(n, zh_video_note or ""),
        "links": [mat] + extra_links,
        "practice": practice,
    }


# ---------------- 第 1 讲：概述与分词 ----------------
p_tok = [
    C("tok-q1", "官方作业 1 的字节级 BPE 初始词表有多大？",
      ["256 个字节值", "512 个 unicode 字符", "取决于语料词表", "所有英文单词"], 0,
      "字节级 BPE 用全部 256 个字节值作初始词表，配合特殊符号（如 <|endoftext|>）从零学合并，任何字符串都能表示，不存在 OOV。"),
    T("tok-q2", "语料词 `a a a b`（初始按单字符切分）。相邻符号对 `(a, a)` 出现多少次？",
      ["2"], "三对相邻：a·a、a·a、a·b，所以 (a,a) 出现 2 次。BPE 每轮统计的就是这种相邻对频次。", "official"),
    C("tok-q3", "BPE 训练的每一轮选择什么合并？",
      ["出现次数最多的相邻符号对（计数相同按官方规范取字典序最小者）",
       "任意一个新对", "出现在最长单词里的对", "字符编码值最大的对"], 0,
      "选最高频对合并能最快压短常见词；官方 A1 规定平票时按 (left, right) 元组字典序破平，保证确定性。", "official"),
    C("tok-q4", "用子词（subword）而不是整词做词表，最直接的原因是？",
      ["整词表遇到没见过的词就无能为力，子词能用有限词表拼出任意新词",
       "子词分词训练更快", "整词无法转成 embedding", "子词 token 更短、省显存"], 0,
      "BPE/SentencePiece 学到的常见词整词保留、罕见词拆成子词，词表固定大小却覆盖一切输入——这是官方第 1 讲讲分词的出发点。", "official"),
]

# ---------------- 第 2 讲：PyTorch 与资源核算 ----------------
p_ra = [
    C("ra-q1", "参数量 $N=10^9$ 的模型训练 $D=10^9$ 个 token，按经验公式总训练 FLOPs $\\approx 6ND$ 是多少？",
      ["$6\\times 10^{18}$", "$3\\times 10^{18}$", "$6\\times 10^{15}$", "$1.2\\times 10^{19}$"], 0,
      "$6ND = 6\\times 10^9 \\times 10^9 = 6\\times 10^{18}$。系数 6 = 前向 2 + 反向 4（约 2 倍前向）。这是第 2 讲「resource accounting」的核心估算公式。",
      "official", ),
    T("ra-q2", "bf16 一个参数占 2 字节。忽略实现开销，一个 $7\\times 10^9$ 参数的模型仅权重就要多少 GiB 显存（保留 1 位小数）？",
      ["13.0", "13.0 GiB", "13", "13.04"], "字节总数 $7\\times 10^9 \\times 2$，除以 $2^{30}$ 得 13.04 GiB。参数量常按 $10^9$ 参数 ≈ 2 GiB（bf16）速记。"),
    C("ra-q3", "反向传播的 FLOPs 大约是前向的几倍？",
      ["约 2 倍", "约 1 倍", "约 4 倍", "取决于层数"], 0,
      "反向要算权重与输入两条链路的梯度，经验上约 2 倍前向；训练合计每 token 每参数约 6 FLOPs（2 前向 + 4 反向）。", "official"),
    C("ra-q4", "「算术强度」（arithmetic intensity）的定义是？",
      ["每读写一字节显存所完成的 FLOPs 数（FLOPs / Bytes）",
       "每秒完成的浮点运算数", "张量核心的时钟频率", "显存带宽乘以核心数"], 0,
      "算术强度 = 计算量 / 访存量。它决定算子在 roofline 图上落在计算受限还是带宽受限一侧——矩阵乘高、逐元素操作低。", "official"),
]

# ---------------- 第 3 讲：架构与超参数 ----------------
p_arch = [
    C("arch-q1", "现代开源大模型（Llama、Qwen 等）的归一化用哪种组合？",
      ["Pre-Norm + RMSNorm", "Post-Norm + LayerNorm", "Pre-Norm + BatchNorm", "不加归一化"], 0,
      "Pre-Norm 让残差主干上梯度直通、深层训练稳定；RMSNorm 去掉均值中心化与偏置，比 LayerNorm 省计算，效果不打折。", "official"),
    C("arch-q2", "RoPE（旋转位置编码）最重要的性质是？",
      ["两个位置向量的内积只依赖相对位置 $m-n$",
       "把位置加到 embedding 上", "只对偶数维生效", "让绝对位置编码可学习"], 0,
      "RoPE 把 q、k 按角度 $m\\theta_i$ 旋转，内积 $\\langle R_m q, R_n k\\rangle$ 只含 $m-n$，注意力天然获得相对位置感知，且外推时可延拓。", "official"),
    T("arch-q3", "RMSNorm 的公式是 $\\mathrm{RMSNorm}(x) = \\dfrac{x}{\\sqrt{\\mathrm{mean}(x^2)+\\epsilon}} \\odot g$。向量 $x=(3,4)$（$g=1$）：分母里的 $\\sqrt{\\mathrm{mean}(x^2)}$ 等于多少（保留 4 位小数）？",
      ["3.5355", "3.54", "3.5355339"], "$\\mathrm{mean}(x^2) = (9+16)/2 = 12.5$，开方 $= 3.53553\\ldots$。RMSNorm 比 LayerNorm 少一步减均值。"),
    C("arch-q4", "SwiGLU 前馈层相对普通两层 MLP 的差异是？",
      ["用门控分支对中间表示做乘性调制，同算力下实证更好",
       "参数量减半", "不需要激活函数", "把两个矩阵合成一个"], 0,
      "SwiGLU 输出 $W_2\\,(\\mathrm{SiLU}(W_1 x) \\odot W_3 x)$：一支过激活当「门」，另一支线性提供「内容」，乘性通路让表达更强；现代模型普遍采用。", "official"),
]

# ---------------- 第 4 讲：注意力替代方案与 MoE ----------------
p_moe = [
    T("moe-q1", "8 个等规模专家、Top-2 路由，忽略路由与共享参数。总参数量 46B 的 MoE 模型推理一个 token 实际激活多少 B 参数（一个数）？",
      ["11.5"], "每个专家 46/8 = 5.75B，激活 2 个：$5.75\\times 2 = 11.5$B。MoE 用总参数量存知识、按激活参数量算算力，这是它省算力的方式。", "official"),
    C("moe-q2", "MoE 训练为什么需要辅助负载均衡损失（auxiliary load-balancing loss）？",
      ["不加的话路由会「赢者通吃」：少数专家越练越强，其余闲置，专家容量与显存全浪费",
       "为了提高单专家的计算量", "为了让每个 token 都被所有专家处理", "为了让路由器输出概率和为 1"], 0,
      "自注意力式路由有正反馈：强的专家分到更多样本、变得更强。辅助损失按各专家负载惩罚不均，让梯度把 token 流量摊平。", "official"),
]

# ---------------- 第 5 讲：GPU ----------------
p_gpu = [
    C("gpu-q1", "GPU 上的大矩阵乘法属于哪种瓶颈？",
      ["计算受限（compute-bound）", "带宽受限（memory-bound）", "延迟受限", "随机 I/O 受限"], 0,
      "大 GEMM 每读一字节权重能完成大量乘加，算术强度高，把张量核心喂饱才是关键。", "official"),
    C("gpu-q2", "逐元素操作（bias 相加、激活函数）一般属于？",
      ["带宽受限（memory-bound）", "计算受限", "两者都不是", "取决于 GPU 型号"], 0,
      "每个数据只做一两次运算就要整块读写一遍，算术强度极低，时间全花在搬数据上。", "official"),
    T("gpu-q3", "A100 的 bf16 峰值算力约 312 TFLOPS。某训练任务实测 MFU（算力利用率）为 50%，实际每秒完成多少 FLOPs（用 TFLOPS 作答，只要数字）？",
      ["156", "156 TFLOPS"], "$312 \\times 0.5 = 156$。MFU = 实际 FLOPs /（6ND 秒数）/ 峰值，是训练效率的第一指标，大模型训练典型 30%–60%。", "official"),
]

# ---------------- 第 6 讲：内核与 Triton ----------------
p_kern = [
    C("kern-q1", "FlashAttention 的核心思想是？",
      ["softmax 分块在线计算（online softmax），全序遍历 K/V，但从不把 $T\\times T$ 注意力矩阵写回 HBM",
       "用稀疏注意力跳过大部分位置", "把注意力矩阵压缩成低秩", "用整数近似浮点"], 0,
      "标准注意力的显存瓶颈是 $O(T^2)$ 矩阵的物化读写；FlashAttention 借 running max/sum 把 softmax 分块增量算完，显存降到 $O(T)$，计算精确不变。", "official"),
    T("kern-q2", "单头注意力、序列长度 $T=4096$，fp16 存储，batch=1：把整个注意力矩阵物化要多少 MiB（只要数字）？",
      ["32"], "$4096^2 \\times 2\\ \\mathrm{B} = 2^{24}\\ \\mathrm{B} = 32$ MiB。每层每头都这么大，长上下文下显存爆炸——这就是 FlashAttention 要消灭的东西。",
      "official"),
    C("kern-q3", "online softmax 必须随分块维护哪两个统计量？",
      ["运行最大值 $m$ 与运行和 $l$", "均值与方差", "行号与列号", "q 的范数与 k 的范数"], 0,
      "softmax 分母 $\\sum_j e^{s_j}$ 不能直接增量累加（会溢出），必须跟踪当前块内最大值 $m$ 并按 $e^{m_\\text{old} - m_\\text{new}}$ 重缩放累加和 $l$。", "official"),
]

# ---------------- 第 7 讲：并行一（DP / ZeRO） ----------------
p_par1 = [
    C("par1-q1", "纯数据并行（DDP）每步训练要同步什么？",
      ["各副本的梯度（all-reduce 求平均）", "模型激活值", "优化器动量就够了", "输入数据"], 0,
      "每张卡持有完整模型副本、吃不同数据；反向后把梯度 all-reduce 平均，保证所有副本参数同步更新。", "official"),
    T("par2-q2b", "一个 $4\\times 10^9$ 参数的模型：权重 bf16（2 B/参数）、梯度 bf16（2 B）、优化器状态 12 B（fp32 master + 动量 + 方差）。三类显存合计 $16\\ \\mathrm{B/参数}$，ZeRO-3 按 8 卡均分后每卡分到多少 GiB（保留 2 位小数）？",
      ["7.45"], "总量 $4\\times 10^9 \\times 16\\ \\mathrm{B} = 64\\ \\mathrm{GB} = 59.6\\ \\mathrm{GiB}$，除以 8 卡 $= 7.45$ GiB。ZeRO-3 连权重带优化器状态全部分片，这是省显存最狠的一档。",
      "official"),
    C("par1-q3", "梯度累积（用 k 个小批量模拟大 batch）能省什么、不能省什么？",
      ["省激活显存；总计算量与时间基本不变", "省时间", "省梯度显存", "省通信"], 0,
      "每次只跑一个小批量的激活，省的是激活显存；梯度攒 k 步再更新，计算量一样多，时间不省。", "official"),
]

# ---------------- 第 8 讲：并行二（TP / PP） ----------------
p_par2 = [
    C("par2-q1", "Megatron 式张量并行（TP）在一层 Transformer 里引入什么通信？",
      ["注意力块与 MLP 块的出口各一次 all-reduce（前向共 2 次，反向再各一次）",
       "整个模型只在最后通信一次", "只在第一层通信", "不需要通信"], 0,
      "TP 把 QKV 投影与 MLP 按列/行切开，行/列分片结果要跨卡求和（all-reduce）；每层两处，通信量随层数线性增长，所以只适合放在 NVLink 域内。", "official"),
    T("par2-q2", "流水线并行：$p$ 个流水级、一个 batch 切成 $m$ 个 micro-batch，空泡占比 $\\dfrac{p-1}{m+p-1}$。$p=8$、$m=56$ 时空泡占百分之几（保留 1 位小数）？",
      ["11.1", "11.1%"], "$(8-1)/(56+8-1) = 7/63 = 11.11\\%$。加大 micro-batch 数（或 1F1B 调度）能把空泡摊薄。", "official"),
    C("par2-q3", "3D 并行（DP×TP×PP）里张量并行为什么放在单机内？",
      ["TP 的 all-reduce 又频繁又大，吃 NVLink 高带宽；跨机网卡带宽撑不住",
       "TP 不需要带宽", "PP 的通信更大", "DP 只能在单机"], 0,
      "经验法则：TP 缩在 NVLink 域内（如 8 卡一机），PP 用大块通信可以跨机，DP 在最外层随便扩。", "official"),
]

# ---------------- 第 9 讲：缩放定律一 ----------------
p_sl1 = [
    T("sl1-q1", "按 Chinchilla 的结论，算力预算 $C$ 增长 4 倍时，最优参数量与最优数据量各增长多少倍（一个数，两者相同）？",
      ["2", "2 倍"], "Chinchilla：$N_\\text{opt} \\propto C^{0.5}$、$D_\\text{opt} \\propto C^{0.5}$，所以算力翻两番、模型和数据各翻一番（$N/D \\approx 20$ 不变）。", "official"),
    C("sl1-q2", "Kaplan 2020 与 Chinchilla 2022 的主要分歧是？",
      ["Kaplan 认为该优先扩模型（$N \\propto C^{0.73}$）；Chinchilla 用调好的学习率与数据配比证明参数和数据应同步扩",
       "两者结论完全一致", "Kaplan 认为该优先扩数据", "Chinchilla 反对幂律"], 0,
      "Kaplan 曲线在学习率与数据上没调到位，高估了「模型优先」；Chinchilla 重拟后 $N, D \\propto C^{0.5}$，并给出 $\\approx 20$ token/参数的配比。", "official"),
    C("sl1-q3", "「算力最优」训练出的模型在部署上的缺点是？",
      ["同等算力下训练损失最低，但参数大、推理贵；生产常故意「过训」小模型换便宜推理",
       "训练损失不是最低", "数据配比必须 1:1", "没法评估"], 0,
      "LLaMA 系列都是「过训」模型：远超 Chinchilla 配比的 token 数喂小参数，损失曲线仍在降，推理成本却低得多——第 9 讲和第 11 讲都强调了这一点。", "official"),
]

# ---------------- 第 10 讲：推理 ----------------
p_inf = [
    T("inf-q1", "KV 缓存显存：batch=1，$L=32$ 层，每层 8 头、每头 $d_h=64$，序列长 2048，fp16 存 K、V。共需多少 MiB（只要数字）？",
      ["128"], "每 token 每层 $2 \\times 8 \\times 64$ 个元素 × 2 B = 2048 B，全层 $\\times 32$ = 64 KB/token，$\\times 2048$ token = 128 MiB。KV 缓存随序列线性长，是长上下文推理的显存大头。",
      "official"),
    C("inf-q2", "自回归解码每步的瓶颈是？",
      ["显存带宽：每生成一个 token 都要把激活的权重全读一遍，算术强度低",
       "算力：矩阵乘太大", "网络", "磁盘"], 0,
      "解码是 batched GEMV，每字节权重只做少量乘加，FLOPs 利用率很低（<10%），卡在搬权重上——所以推理引擎都在 batching 与显存布局上下功夫。", "official"),
    C("inf-q3", "vLLM 的 PagedAttention 主要解决什么？",
      ["KV 缓存按页分配复用，消除内部/外部碎片，提高并发吞吐",
       "让注意力矩阵算得更快", "让模型更准", "降低参数量"], 0,
      "把 KV 缓存像操作系统虚拟内存一样分页管理，配合 continuous batching，服务吞吐成倍提升。", "official"),
]

# ---------------- 第 11 讲：缩放定律二 ----------------
p_sl2 = [
    C("sl2-q1", "μP（maximal update parametrization）的用处是？",
      ["把小模型上调好的超参（如学习率）迁移到大模型仍近似最优",
       "让模型更小", "替换 AdamW", "自动生成数据"], 0,
      "标准参数化（SP）下最优学习率随宽度变；μP 按宽度重整初始化与学习率缩放，让「在代理小模型上扫参 → 直接搬到大模型」成为可能。", "official"),
    C("sl2-q2", "学习率调度里 WSD（warmup-stable-decay）相对 cosine 的优点是？",
      ["稳定段随时可停、可续训，最后一段短衰减即可收敛，适合算力不确定的训练",
       "收敛永远更快", "不需要 warmup", "学习率可以设得任意大"], 0,
      "cosine 全程都在衰减、中途停下损失不收敛；WSD 把「何时收尾」解耦成最后一小段，训练中断/续训都从容。", "official"),
]

# ---------------- 第 12 讲：评估 ----------------
p_ev = [
    T("ev-q1", "模型交叉熵损失为 $3.0$ nats/token，困惑度是多少（$e^3$，保留 1 位小数）？",
      ["20.1", "20.09", "20.085"], "$\\mathrm{PPL} = e^{\\mathrm{loss}} = e^3 = 20.0855$。困惑度就是「每步等效候选词数」，把损失指数化方便直觉比较。"),
    C("ev-q2", "关于基准数据「污染」（benchmark contamination），正确的说法是？",
      ["测试集混进训练数据，榜单虚高而真实能力没跟上；要用去污（decontamination）与私有持有集",
       "污染让模型更准", "污染只影响小模型", "无法检测"], 0,
      "预训练语料抓自网络，基准题很容易混进去；标准做法是拿测试集 n-gram 对训练数据做排除，另留从未公开的私有评估集。", "official"),
    C("ev-q3", "为什么大模型评估越来越依赖「基于能力的分类学」（如 MMLU 各科目）而不是单一分数？",
      ["单一榜单易被污染与过拟合，按能力维度分解才能定位短板与回归",
       "单一分数算不出来", "分类学更便宜", "法律要求"], 0,
      "第 12 讲用大量案例说明：只盯总分会被 Goodhart 定律反噬，按能力/任务族分解的评估面板（含人工抽查）才反映真实进展。", "official"),
]

# ---------------- 第 13 讲：数据一（来源与数据集） ----------------
p_d1 = [
    C("d1-q1", "Common Crawl 作为预训练数据源的最大麻烦是？",
      ["体量巨大但噪音多、质量参差，必须过滤、清洗、去重才可用",
       "体积太小", "只有英文", "没有许可证"], 0,
      "网页快照含模板、垃圾、重复与坏内容；RedPajama / RefinedWeb / Dolma 都是在它之上做大规模清洗的管线。", "official"),
    C("d1-q2", "StackExchange 数据转储的许可证是 CC BY-SA（署名-相同方式共享）。据此，用它训练的模型要注意什么？",
      ["署名与相同方式共享的义务会沿衍生作品传播，商用前必须做许可合规审查",
       "没有限制", "只要不署名就没事", "只限制学术使用"], 0,
      "CC BY-SA 的 copyleft 条款对「是否把模型当衍生作品」仍有争议，第 13 讲把它当作数据许可风险管理的典型例子。", "official"),
]

# ---------------- 第 14 讲：数据二（过滤、去重与混合） ----------------
p_d2 = [
    C("d2-q1", "精确去重与近似去重（MinHash + LSH）各适合抓什么？",
      ["精确抓逐字节相同的文档；近似抓轻微改动过的相似文档",
       "都只能抓相同文档", "近似去重更快所以全用它", "两者都只看 HTML 标签"], 0,
      "哈希精确匹配 O(1) 查完全相同的副本；改动几个字的「近重复」要靠 MinHash 签名 + 局部敏感哈希，把 Jaccard 相似度阈值化。", "official"),
    C("d2-q2", "Gopher 式质量过滤依靠什么？",
      ["启发式规则：文档词数、平均词长、重复行占比、省略号/指示词比例等「像不像正经文章」的统计",
       "人工逐篇标注", "用 GPT-4 打分", "只看语言置信度"], 0,
      "规则过滤便宜、可解释、可离线重放；Gopher/C4 的规则表是数据管线的经典起点，后续工作再学权重补它的偏差。", "official"),
    C("d2-q3", "数据混合（mixture）权重的常见做法是？",
      ["先在小的代理模型上试配比或学出各组元权重（如 DoReMi），再放大到正式训练",
       "平均分配即可", "越多样本越少越好", "随机"], 0,
      "直接在大模型上扫配比烧不起；代理模型上的配比（或按损失学出来的权重）能显著改善各组元上的表现。", "official"),
]

# ---------------- 第 15 讲：SFT / RLHF ----------------
p_sft = [
    C("sft-q1", "SFT（监督微调）的损失只对哪些 token 求？",
      ["助手回答部分的 token（提示部分用损失掩码盖住）",
       "全部 token", "只对第一个 token", "只对标点"], 0,
      "我们只想教模型「怎么答」，不教它「背提示」，所以提示区 mask 掉、只对 completion 算交叉熵。", "official"),
    C("sft-q2", "经典 RLHF 的三个阶段是？",
      ["SFT → 训练奖励模型 → 用 PPO 按奖励微调策略",
       "预训练 → SFT → 量化", "SFT → DPO → 蒸馏", "只做 SFT"], 0,
      "InstructGPT 确立的三段式：先模仿示范，再把人类偏好拟合成标量奖励，最后用 RL 最大化奖励（带 KL 约束防跑偏）。", "official"),
    C("sft-q3", "「奖励过优化」（reward hacking / over-optimization）指什么？",
      ["策略钻奖励模型的空子拿高分，真实质量反而下降；靠 KL 惩罚与早停压制",
       "奖励太大模型训不动", "奖励模型训练损失为 0", "策略完美"], 0,
      "奖励模型只是真实偏好的代理，无限优化它必然过拟合代理本身；KL 惩罚把策略拴在参考模型附近。", "official"),
]

# ---------------- 第 16 讲：RLVR ----------------
p_rlvr = [
    C("rlvr-q1", "RLVR（可验证奖励强化学习）的奖励从哪来？",
      ["规则判分器：答案对错、单测通过与否直接给分，不需要学奖励模型",
       "训出来的奖励模型", "人类逐条打分", "模型自评"], 0,
      "数学（答案比对）与代码（单测）有客观判分器，跳过 RM 这一环，可大规模并行——DeepSeek-R1 的做法。", "official"),
    C("rlvr-q2", "GRPO 与 PPO 的关键区别是？",
      ["去掉价值网络（critic），用同一 prompt 一组采样的平均奖励当基线",
       "不用策略梯度", "没有奖励", "只能用于数学"], 0,
      "critic 又贵又难训；GRPO 对组内 G 个采样做 (r − mean)/std 归一化当优势，省一半显存与计算。", "official"),
    T("rlvr-q3", "GRPO 组内 8 个采样的奖励为 $[1,1,0,0,0,0,0,0]$。按「减组均值」计算第一个样本的优势是多少？",
      ["0.75"], "组均值 $= 2/8 = 0.25$，第一个样本优势 $= 1 - 0.25 = 0.75$。组内归一化正是 GRPO 的名字来源。",
      "official"),
]

# ---------------- 第 17 讲：对齐与多模态 ----------------
p_mm = [
    C("mm-q1", "LLaVA 这类视觉语言模型怎么把图像喂给语言模型？",
      ["视觉编码器（CLIP ViT）抽出特征，经线性投影对齐到词嵌入空间，当一串「视觉 token」插进序列",
       "把像素直接当 token", "只在提示里写图片 URL", "单独训练一个图像模型再拼接"], 0,
      "视觉塔产出的每块特征 = 一个向量，投影到与词向量同维同空间，语言模型把它当外语 token 处理——多模态融合的最小方案。", "official"),
    C("mm-q2", "高分辨率图与多图输入的常见做法（如 LLaVA-1.5 的 AnyRes）是？",
      ["把大图切成若干块分别编码再按网格序拼起来，控制视觉 token 数量",
       "把图缩到 224×224 就完了", "丢掉高清图", "把每张图都编成 1 个 token"], 0,
      "切块编码保留细节、网格排列保留空间感；这样视觉序列长度可控，高分辨率文档与多页截图也能进上下文。", "official"),
]

L = []


def lec(n, item_id, page_id, page_title, title, periods, practice, extra_links):
    L.append(lecture_item(n, item_id, page_id, page_title, title, periods, practice, extra_links))


lec(1, "tokenization", "tokenization", "概述、语言建模与 BPE 分词", "讲义 1：概述与分词（Tokenization）", 3, p_tok,
    [{"kind": "notes", "label": "Sennrich et al. 2016：BPE 压缩用于神经机器翻译（论文）", "url": "https://arxiv.org/abs/1608.03025"},
     {"kind": "repo", "label": "openai/tiktoken（官方第 1 讲演示用的 BPE 分词器）", "url": "https://github.com/openai/tiktoken"}])
lec(2, "resource-accounting", "resource-accounting", "PyTorch 记忆布局与算力 / 显存核算", "讲义 2：PyTorch 与资源核算（Resource Accounting）", 3, p_ra,
    [{"kind": "notes", "label": "前向约 2ND、反向再加 4ND 的经验公式出处：Kaplan et al. 2020 附录", "url": "https://arxiv.org/abs/2001.08361"}])
lec(3, "architecture", "architecture", "Transformer 架构：RMSNorm、RoPE、SwiGLU 与 Pre-Norm", "讲义 3：架构与超参数（Architectures）", 3, p_arch,
    [{"kind": "notes", "label": "Attention Is All You Need（Transformer 原论文）", "url": "https://arxiv.org/abs/1706.03762"},
     {"kind": "notes", "label": "Roformer：RoPE 原论文", "url": "https://arxiv.org/abs/2104.09864"},
     {"kind": "notes", "label": "Llama 2：现代开源架构的参考实现", "url": "https://arxiv.org/abs/2307.09288"}])
lec(4, "moe", "moe", "注意力替代方案与专家混合（MoE）", "讲义 4：注意力替代方案与专家混合", 3, p_moe,
    [{"kind": "notes", "label": "Switch Transformers", "url": "https://arxiv.org/abs/2101.03961"},
     {"kind": "notes", "label": "Mixtral of Experts", "url": "https://arxiv.org/abs/2401.04088"}])
lec(5, "gpus", "gpus", "GPU 与 TPU：执行模型、带宽与算力", "讲义 5：GPU 与 TPU", 3, p_gpu,
    [{"kind": "other", "label": "NVIDIA A100 白皮书（官方第 5 讲参考）", "url": "https://images.nvidia.com/aem-dam/en-zz/Solutions/data-center/a100/pdf/nvidia-a100-datasheet-us-nvidia-1758950-r4-web.pdf"}])
lec(6, "kernels", "kernels", "内核与 Triton：FlashAttention 的在线 softmax", "讲义 6：内核与 Triton（Kernels）", 3, p_kern,
    [{"kind": "notes", "label": "FlashAttention 论文", "url": "https://arxiv.org/abs/2205.14135"},
     {"kind": "repo", "label": "openai/triton（GPU 编程语言）", "url": "https://github.com/openai/triton"}])
lec(7, "parallelism-1", "parallelism-1", "数据并行与 ZeRO", "讲义 7：并行一（数据并行与 ZeRO）", 3, p_par1,
    [{"kind": "notes", "label": "ZeRO 论文", "url": "https://arxiv.org/abs/1910.02054"},
     {"kind": "notes", "label": "PyTorch FSDP 文档", "url": "https://pytorch.org/docs/stable/fsdp.html"}])
lec(8, "parallelism-2", "parallelism-2", "张量并行、流水线并行与 3D 组合", "讲义 8：并行二（张量与流水线并行）", 3, p_par2,
    [{"kind": "notes", "label": "Megatron-LM：张量并行原论文", "url": "https://arxiv.org/abs/1909.08053"},
     {"kind": "notes", "label": "GPipe：流水线并行原论文", "url": "https://arxiv.org/abs/1811.06965"}])
lec(9, "scaling-laws", "scaling-laws", "缩放定律：Kaplan、Chinchilla 与算力最优配比", "讲义 9：缩放定律一（Scaling Laws）", 3, p_sl1,
    [{"kind": "notes", "label": "Kaplan et al. 2020：神经缩放定律", "url": "https://arxiv.org/abs/2001.08361"},
     {"kind": "notes", "label": "Chinchilla（Hoffmann et al. 2022）", "url": "https://arxiv.org/abs/2203.15556"}])
lec(10, "inference", "inference", "推理：KV 缓存、采样与投机解码", "讲义 10：推理（Inference）", 3, p_inf,
    [{"kind": "notes", "label": "vLLM：PagedAttention 论文", "url": "https://arxiv.org/abs/2309.06180"},
     {"kind": "notes", "label": "投机解码（Speculative Decoding）", "url": "https://arxiv.org/abs/2211.17192"}])
lec(11, "scaling-laws-2", "scaling-laws-2", "缩放定律二：μP 超参迁移与学习率调度", "讲义 11：缩放定律二（Scaling Laws 续）", 2, p_sl2,
    [{"kind": "notes", "label": "Tensor Programs V：μP 论文", "url": "https://arxiv.org/abs/2203.03466"},
     {"kind": "notes", "label": "MiniPile 上的 μP 迁移实验", "url": "https://arxiv.org/abs/2406.05692"}])
lec(12, "evaluation", "evaluation", "评估：困惑度、基准与污染", "讲义 12：评估（Evaluation）", 3, p_ev,
    [{"kind": "notes", "label": "Holistic Evaluation of Language Models（HELM）", "url": "https://arxiv.org/abs/2211.09110"}])
lec(13, "data-1", "data-1", "数据一：来源、语料库与许可", "讲义 13：数据一（来源与数据集）", 3, p_d1,
    [{"kind": "notes", "label": "The Pile 论文", "url": "https://arxiv.org/abs/2101.00027"},
     {"kind": "notes", "label": "RedPajama-Data", "url": "https://arxiv.org/abs/2411.12372"}])
lec(14, "data-2", "data-2", "数据二：过滤、去重、混合与合成数据", "讲义 14：数据二（过滤与去重）", 3, p_d2,
    [{"kind": "notes", "label": "MinHash + LSH 讲义（斯坦福 CS246 配套材料）", "url": "http://infolab.stanford.edu/~ullman/mmds/ch3.pdf"},
     {"kind": "notes", "label": "RefinedWeb（FujWeb）论文", "url": "https://arxiv.org/abs/2306.01116"}])
lec(15, "alignment-sft-rlhf", "alignment-sft-rlhf", "SFT 与 RLHF：从模仿到偏好优化", "讲义 15：对齐一（SFT 与 RLHF）", 3, p_sft,
    [{"kind": "notes", "label": "InstructGPT 论文", "url": "https://arxiv.org/abs/2203.02155"}])
lec(16, "rlvr", "rlvr", "RLVR 与 GRPO：可验证奖励的强化学习", "讲义 16：对齐二（RLVR 与 GRPO）", 3, p_rlvr,
    [{"kind": "notes", "label": "DeepSeek-R1：RLVR 实践", "url": "https://arxiv.org/abs/2501.12948"},
     {"kind": "notes", "label": "DeepSeekMath：GRPO 原始出处", "url": "https://arxiv.org/abs/2402.03300"}])
lec(17, "multimodality", "multimodality", "对齐与多模态：视觉语言模型", "讲义 17：对齐三（多模态）", 2, p_mm,
    [{"kind": "notes", "label": "LLaVA 论文", "url": "https://arxiv.org/abs/2304.08485"},
     {"kind": "notes", "label": "CLIP：对比式视觉-语言对齐", "url": "https://arxiv.org/abs/2103.00020"}])

# 数值答案自检（构建时重算，防手算错误）
_reg("ra-q2", 13.0, "round(7e9*2/2**30, 1)")
_reg("arch-q3", 3.5355, "round(math.sqrt(12.5), 4)")
_reg("moe-q1", 11.5, "46/8*2")
_reg("gpu-q3", 156.0, "312*0.5")
_reg("kern-q2", 32.0, "4096*4096*2/2**20")
_reg("par2-q2b", 7.45, "round(4e9*16/2**30/8, 2)")
_reg("par2-q2", 11.1, "round(7/63*100, 1)")
_reg("sl1-q1", 2.0, "4**0.5")
_reg("inf-q1", 128.0, "2*32*2048*8*64*2/2**20")
_reg("ev-q1", 20.1, "round(math.e**3, 1)")
_reg("rlvr-q3", 0.75, "1-2/8")

COURSE = {
    "format": "hiana-course@1",
    "slug": "cs336",
    "title": "Stanford CS336：从零构建大语言模型（Language Modeling from Scratch）",
    "titleEn": "CS336: Language Modeling from Scratch",
    "category": "深度生成模型",
    "provider": "Stanford",
    "instructors": ["Percy Liang", "Tatsunori Hashimoto"],
    "language": "Python（PyTorch）",
    "prerequisites": "熟练的 Python 与深度学习工程经验（PyTorch）、线性代数与微积分、基础概率统计、机器学习基础（如 CS229 / CS231n）",
    "difficulty": 5,
    "hours": "100 小时",
    "summary": "斯坦福的「大模型造物课」：像操作系统课从零写一个操作系统那样，从分词器、Transformer 架构、优化器开始亲手构建一个大语言模型，一路走到 GPU 内核、分布式训练、缩放定律、数据工程与对齐。",
    "tags": ["大语言模型", "Transformer", "分布式训练", "缩放定律", "对齐"],
    "license": "官方讲座材料与作业框架 © 斯坦福 CS336 课程组（GitHub stanford-cs336，MIT 许可）；站内讲义为海纳协会依据官方 2026 春课程表与讲座大纲自行编写（非官方，仅供本校师生内部非商业学习交流）；作业题改编自官方 Assignment 1–5，站内判题改造（纯 Python 实现、数据规模裁剪）海纳协会；转载需注明原出处。",
    "mapBiome": "night",
    "intro": {
        "community": "## 课程简介\n\nCS336（Language Modeling from Scratch，从零构建语言模型）是斯坦福 2024 年起开设的「大模型全科课」：以「把一个大语言模型完整造一遍」为主线，从 BPE 分词器、Transformer 架构、AdamW 优化器一路亲手实现，再覆盖 GPU 硬件与 Triton 内核、数据/张量/流水线并行、缩放定律、数据工程、评估与对齐（SFT、RLHF、RLVR）。 Percy Liang 与 Tatsu Hashimoto 联合授课，课件里的可执行讲座（executable lectures）会当场跑真实代码，是全站工程量最大的 AI 课之一。\n\n**适合谁**：已学过机器学习基础（CS229 / CS231n 级别）、想真正吃透大模型训练全栈的同学。**不适合零基础**：这是少有的「先修要求里写明需要深度学习工程经验」的课。\n\n站内按 2026 春季课程表组织：17 讲官方录像（B 站有中配中字版）+ 站内讲义（中英双语）+ 5 份纯 Python OJ 作业包（从 BPE 训练到 GRPO 优势计算，沙箱秒判）+ 结课考核。",
        "official": "本课程带领学生完整经历开发一个大语言模型的全部过程。就像操作系统课程带领学生从零构建一个完整的操作系统一样，我们将走过语言模型创造的每一个环节：预训练数据的收集与清洗、Transformer 模型的构建、模型训练，以及部署前的评估。语言模型是现代自然语言处理应用的基石，也开创了用一个通用系统解决一系列下游任务的新范式。",
        "officialSource": {"kind": "website", "label": "cs336.stanford.edu", "url": "https://cs336.stanford.edu/"},
    },
    "links": [
        {"kind": "website", "label": "官方课程网站（2026 春）", "url": "https://cs336.stanford.edu/"},
        {"kind": "video", "label": "视频 · 2026 春 B 站全集（中配+中字，18 分 P）", "url": BILI_26},
        {"kind": "video", "label": "视频 · 2025 春 B 站全集（中英字幕，17 分 P）", "url": BILI_25},
        {"kind": "video", "label": "视频 · 2026 春官方 YouTube 播放列表", "url": YT_26},
        {"kind": "repo", "label": "官方 GitHub 组织（lectures / assignment1–5）", "url": "https://github.com/stanford-cs336"},
        {"kind": "assignments", "label": "官方作业 1：Basics（分词器、架构、优化器）", "url": "https://github.com/stanford-cs336/assignment1-basics"},
        {"kind": "assignments", "label": "官方作业 2：Systems（剖析、FlashAttention、分布式）", "url": "https://github.com/stanford-cs336/assignment2-systems"},
        {"kind": "assignments", "label": "官方作业 3：Scaling（缩放定律拟合）", "url": "https://github.com/stanford-cs336/assignment3-scaling"},
        {"kind": "assignments", "label": "官方作业 4：Data（Common Crawl 清洗）", "url": "https://github.com/stanford-cs336/assignment4-data"},
        {"kind": "assignments", "label": "官方作业 5：Alignment（SFT 与 RL）", "url": "https://github.com/stanford-cs336/assignment5-alignment"},
    ],
    "modules": [
        {
            "id": "prep",
            "title": "开始之前",
            "items": [
                {
                    "id": "guide",
                    "kind": "reading",
                    "title": "学习指南：课程怎么学、作业怎么交",
                    "periods": 1,
                    "pages": [{"id": "guide", "title": "学习指南"}],
                    "videos": [],
                    "links": [
                        {"kind": "website", "label": "官方课程网站", "url": "https://cs336.stanford.edu/"},
                        {"kind": "video", "label": "课程导论 · 2026 春 第 1 讲（中配+中字）", "url": BILI_26 + "?p=1"},
                    ],
                    "practice": [],
                },
            ],
        },
        {
            "id": "basics",
            "title": "模块一：语言建模与架构（官方第 1–4 讲）",
            "summary": "分词、算力核算与 Transformer 架构：从零实现 BPE、RMSNorm、RoPE、SwiGLU 与注意力。",
            "items": L[0:4] + [
                {
                    "id": "a1",
                    "kind": "assignment",
                    "title": "作业 1：Basics——分词器与 Transformer 组件（BPE、RMSNorm、RoPE、注意力、AdamW）",
                    "periods": 8,
                    "pages": [],
                    "videos": [],
                    "links": [
                        {"kind": "assignments", "label": "官方作业 1 页面（英文）", "url": "https://github.com/stanford-cs336/assignment1-basics"},
                        {"kind": "notes", "label": "官方作业 1 讲义 PDF（英文）", "url": "https://github.com/stanford-cs336/assignment1-basics/blob/main/cs336_assignment1_basics.pdf"},
                    ],
                    "practice": [],
                },
            ],
        },
        {
            "id": "systems",
            "title": "模块二：GPU 系统与并行训练（官方第 5–8 讲）",
            "summary": "GPU 执行模型、FlashAttention 与 Triton 内核、数据/张量/流水线并行。",
            "items": L[4:8] + [
                {
                    "id": "a2",
                    "kind": "assignment",
                    "title": "作业 2：Systems——FlashAttention 与显存 / 并行核算",
                    "periods": 6,
                    "pages": [],
                    "videos": [],
                    "links": [
                        {"kind": "assignments", "label": "官方作业 2 页面（英文）", "url": "https://github.com/stanford-cs336/assignment2-systems"},
                        {"kind": "notes", "label": "官方作业 2 讲义 PDF（英文）", "url": "https://github.com/stanford-cs336/assignment2-systems/blob/main/cs336_assignment2_systems.pdf"},
                    ],
                    "practice": [],
                },
            ],
        },
        {
            "id": "scaling",
            "title": "模块三：缩放定律与推理（官方第 9–11 讲）",
            "summary": "Kaplan 与 Chinchilla 缩放定律、μP 超参迁移、KV 缓存与推理优化。",
            "items": L[8:11] + [
                {
                    "id": "a3",
                    "kind": "assignment",
                    "title": "作业 3：Scaling——Chinchilla 配比、FLOPs 计算器与缩放律拟合",
                    "periods": 6,
                    "pages": [],
                    "videos": [],
                    "links": [
                        {"kind": "assignments", "label": "官方作业 3 页面（英文）", "url": "https://github.com/stanford-cs336/assignment3-scaling"},
                        {"kind": "notes", "label": "官方作业 3 讲义 PDF（英文）", "url": "https://github.com/stanford-cs336/assignment3-scaling/blob/main/cs336_assignment3_scaling.pdf"},
                    ],
                    "practice": [],
                },
            ],
        },
        {
            "id": "data",
            "title": "模块四：评估与数据工程（官方第 12–14 讲）",
            "summary": "困惑度与基准污染；数据来源与许可、过滤、去重与混合。",
            "items": L[11:14] + [
                {
                    "id": "a4",
                    "kind": "assignment",
                    "title": "作业 4：Data——精确去重、MinHash 近似去重与质量过滤",
                    "periods": 6,
                    "pages": [],
                    "videos": [],
                    "links": [
                        {"kind": "assignments", "label": "官方作业 4 页面（英文）", "url": "https://github.com/stanford-cs336/assignment4-data"},
                        {"kind": "notes", "label": "官方作业 4 讲义 PDF（英文）", "url": "https://github.com/stanford-cs336/assignment4-data/blob/main/cs336_assignment4_data.pdf"},
                    ],
                    "practice": [],
                },
            ],
        },
        {
            "id": "alignment",
            "title": "模块五：后训练与对齐（官方第 15–17 讲）",
            "summary": "SFT 与 RLHF、可验证奖励强化学习（GRPO）、多模态对齐。",
            "items": L[14:17] + [
                {
                    "id": "a5",
                    "kind": "assignment",
                    "title": "作业 5：Alignment——SFT 损失、DPO 与 GRPO 优势",
                    "periods": 6,
                    "pages": [],
                    "videos": [],
                    "links": [
                        {"kind": "assignments", "label": "官方作业 5 页面（英文）", "url": "https://github.com/stanford-cs336/assignment5-alignment"},
                        {"kind": "notes", "label": "官方作业 5 讲义 PDF（英文）", "url": "https://github.com/stanford-cs336/assignment5-alignment/blob/main/cs336_spring2026_assignment5_alignment.pdf"},
                    ],
                    "practice": [],
                },
            ],
        },
        {
            "id": "final",
            "title": "结课考核",
            "items": [
                {
                    "id": "exam-final",
                    "kind": "exam",
                    "title": "结课考核（限时测验）",
                    "periods": 3,
                    "pages": [],
                    "videos": [],
                    "links": [],
                    "practice": [],
                },
            ],
        },
    ],
}


def run_checks():
    bad = 0
    ns = {"math": math}
    for qid, declared, expr in CHECKS:
        got = float(eval(expr, ns))  # noqa: S307 — 构建期自检表达式，全部由本文件硬编码
        if abs(got - float(declared)) > 1e-9 * max(1.0, abs(float(declared))):
            print(f"✗ {qid}: 声明答案 {declared}，重算 {got}")
            bad += 1
    return bad


def main():
    bad = run_checks()
    if bad:
        print(f"{bad} 个练习题答案自检不过，不写出 course.json")
        sys.exit(1)

    DEST.mkdir(parents=True, exist_ok=True)
    out = json.dumps(COURSE, ensure_ascii=False, indent=1) + "\n"
    (DEST / "course.json").write_text(out, encoding="utf-8")

    # 同步页面源文件（scripts/courses/cs336/pages → content/courses/cs336）
    pages_dir = SRC / "pages"
    want = {(it["pages"][0]["id"]) for m in COURSE["modules"] for it in m["items"] if it["pages"]}
    have = set()
    if pages_dir.exists():
        for f in sorted(pages_dir.iterdir()):
            if f.suffix == ".md":
                shutil.copyfile(f, DEST / f.name)
                have.add(f.name[:-3])
    missing = sorted(pid for pid in want if pid not in have)
    missing_en = sorted(pid for pid in want if not (pages_dir / f"{pid}.en.md").exists())

    n_items = sum(len(m["items"]) for m in COURSE["modules"])
    n_practice = sum(len(it.get("practice", [])) for m in COURSE["modules"] for it in m["items"])
    print(f"✓ course.json 写出：{len(COURSE['modules'])} 模块 / {n_items} 条目 / {n_practice} 练习题")
    print(f"✓ 页面已同步 {len(have)} 对；缺中文 {missing or '无'}；缺英文 {missing_en or '无'}")


if __name__ == "__main__":
    main()
