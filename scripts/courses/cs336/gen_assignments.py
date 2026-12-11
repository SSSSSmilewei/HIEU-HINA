#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""CS336 站内 OJ 作业包生成脚本（改编自官方 Assignment 1–5，纯 Python、沙箱秒判）。

产物（全部由本脚本生成，不手改）：
  content/oj/assignments/cs336/<pack>/assignment.json     公开作业包（隐藏用例留空占位）
  content/oj/assignments/cs336/<pack>/files/*.py          学员起始代码（骨架）
  （读入）.staging/cs336-refs/<pack>/*.py                 参考解：只在本机私有目录，本脚本只读、不内嵌、不写出
  .local/judge-data/cs336__<pack>__<题>.json              完整测试数据（隐藏用例全文，判题用，不进仓库）

期望输出由参考解在宿主机实跑得出（纯 Python、IEEE 浮点确定性），生成器内逐题做
三重自检：参考解连跑 3 遍逐字节一致；骨架代码在至少一个公开用例上必然产生
NotImplementedError/错误输出（保证骨架 WA）；题面中英两侧小节标题序列一致。

用法：python3 scripts/courses/cs336/gen_assignments.py [--pack a1] [--only 题]
"""
import json
import math
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
PUB = ROOT / "content" / "oj" / "assignments" / "cs336"
REFS = ROOT / ".staging" / "cs336-refs"
JDATA = ROOT / ".local" / "judge-data"

PY = sys.executable if "python" in sys.executable else "python3"

HEADER = "#!/usr/bin/env python3\nimport math\nimport sys\n\n"

# ---------------------------------------------------------------- 工具


def skeleton(todo, main):
    return HEADER + todo + "\n\n" + main + '\n\nif __name__ == "__main__":\n    main()\n'


def load_ref(pack: str, file: str) -> str:
    """参考解不进公开仓库：从 .staging/cs336-refs/<pack>/<file> 读入（缺了就报错，绝不拿骨架顶替）。"""
    path = REFS / pack / file
    if not path.is_file():
        raise SystemExit(f"参考解缺失：{path}（出题材料只放本机 .staging，不进公开仓库）")
    return path.read_text(encoding="utf-8")


def run_py(code: str, stdin_text: str, tries: int = 3) -> str:
    """宿主机跑参考解；连跑 tries 遍要求逐字节一致（确定性自检）。"""
    outs = []
    with tempfile.NamedTemporaryFile("w", suffix=".py", delete=False) as f:
        f.write(code)
        path = f.name
    try:
        for _ in range(tries):
            r = subprocess.run([PY, path], input=stdin_text, capture_output=True, text=True, timeout=30)
            if r.returncode != 0:
                raise RuntimeError(f"参考解退出码 {r.returncode}：\n{r.stderr[:2000]}")
            outs.append(r.stdout)
        if outs[0] != outs[-1] or len(set(outs)) != 1:
            raise RuntimeError("参考解输出不确定（三次运行不一致）")
        return outs[0]
    finally:
        Path(path).unlink(missing_ok=True)


def fmt(vals, nd=4):
    return " ".join(f"{v:.{nd}f}" for v in vals)


PROBLEMS = []  # 每项：dict(pack, spec)


def prob(pack, pid, file, title, titleEn, difficulty, stmt, stmt_en, hints, tags, know,
         todo, main, cases, checker=("float", 1e-6), time_ms=2000, kind="function"):
    PROBLEMS.append({
        "pack": pack, "id": pid, "file": file, "title": title, "titleEn": titleEn,
        "difficulty": difficulty, "stmt": stmt, "stmt_en": stmt_en, "hints": hints,
        "tags": tags, "know": know, "skeleton": skeleton(todo, main),
        "solution": load_ref(pack, file), "cases": cases, "checker": checker,
        "time_ms": time_ms, "kind": kind,
    })


# ================================================================ 作业 1：a1-basics

PACK_A1 = {
    "id": "a1-basics", "item": "a1", "repo": "assignment/a1",
    "title": "作业 1：Basics——分词器与 Transformer 组件",
    "intro": (
        "对应官方 Assignment 1「Basics」的核心组件：字节对编码（BPE）分词器、RMSNorm 与 SwiGLU、"
        "RoPE 旋转位置编码、带因果掩码的缩放点积注意力、AdamW 优化器。\n\n"
        "**判题环境说明**：站内沙箱是纯 Python 3.11（没有 NumPy / PyTorch）。官方作业用 PyTorch 在 GPU 上训练；"
        "站内题把数据规模缩小，要求你用**原生列表与循环**实现同样的数学，这正是「从零构建」的本意——"
        "公式错一点，数值就跑不掉。浮点结果按 $10^{-4}$ 容差判题（输出 4 位小数），除非题面另有说明。\n\n"
        "官方完整作业（TinyStories 训练、LLaMA 架构拼装）请到[官方作业页](https://github.com/stanford-cs336/assignment1-basics)"
        "配合 GPU 环境完成；本站作业通过后再去看官方测试会非常眼熟。"
    ),
}

# ---------- A1-1 bpe-tokenizer ----------
bpe_todo = '''\
def count_pairs(words):
    """words: [(符号列表, 出现次数)]。返回 {符号对: 加权频次} 字典。"""
    # TODO: 统计每个相邻符号对的加权出现次数
    return {}


def most_frequent_pair(words):
    """返回当前最高频的相邻符号对 (a, b)；没有相邻对时返回 None。

    平票规则：取字典序最小的符号对（先比 a 再比 b），保证确定性。
    """
    # TODO: 选出频次最大的符号对；频次相同取字典序最小
    return None


def apply_merge(words, pair):
    """把符号对 pair (a, b) 合并成 ab，对每个词实例从左到右贪心应用。"""
    # TODO: 原地把 words 里所有相邻的 (a, b) 换成 "ab"
    return


def encode_query(word, merges):
    """word 从单字符开始，按 merges 的顺序逐个应用合并（每个合并做一趟从左到右贪心），
    返回最终 token 列表。"""
    # TODO: 用学到的合并规则编码查询词
    return []
'''

bpe_main = '''\
def main():
    lines = [ln.strip() for ln in sys.stdin.read().split("\\n")]
    ptr = 0

    def nxt():
        nonlocal ptr
        ln = lines[ptr]
        ptr += 1
        return ln

    m, w = map(int, nxt().split())
    words = []
    for _ in range(w):
        parts = nxt().split()
        words.append((list(parts[0]), int(parts[1])))
    merges = []
    for _ in range(m):
        pair = most_frequent_pair(words)
        if pair is None:
            break
        merges.append(pair)
        apply_merge(words, pair)
    for a, b in merges:
        print(f"{a} {b} -> {a}{b}")
    q = int(nxt())
    for _ in range(q):
        toks = encode_query(nxt(), merges)
        print(" ".join(toks))
'''

prob(
    "a1-basics", "bpe-tokenizer", "bpe.py",
    "第 1 题：BPE 分词器——训练、合并与编码",
    "Task 1: BPE Tokenizer - Training, Merges and Encoding",
    "medium",
    "实现字节对编码（Byte-Pair Encoding）分词器的训练与编码，对应官方 Assignment 1 的 `run_batched_train_bpe` / `BPE_Tokenizer`（见[讲义 1](/courses/cs336/learn/tokenization)）。\n\n"
    "**输入**（第一行是两个整数，之后每行一条记录）：\n\n"
    "- 第 1 行：`M W` —— 要学多少个合并、语料词表里有几个词；\n"
    "- 接下来 `W` 行：每行 `word count` —— 一个词和它在语料中的出现次数（初始把词拆成单字符）；\n"
    "- 下一行：`Q` —— 查询词个数；\n"
    "- 接下来 `Q` 行：每行一个要编码的查询词。\n\n"
    "**输出**：\n\n"
    "- 前 `M` 行：按学习顺序，每个合并一行 `a b -> ab`（`a`、`b` 是合并前后的符号）；训练中再无可合并的相邻对时允许提前结束；\n"
    "- 接下来 `Q` 行：每个查询词的编码结果，token 之间用空格分隔。\n\n"
    "**训练规则**（保证结果唯一）：每轮统计所有相邻符号对的加权频次（一个词贡献 `count` 次）；选频次最大的对合并；**平票时取字典序最小的对**（先比左符号、再比右符号）。编码查询词时从单字符开始，按学到的合并顺序逐条应用（每条合并做一趟从左到右的贪心扫描）。",
    "Implement byte-pair encoding (BPE) tokenizer training and encoding, corresponding to `run_batched_train_bpe` / `BPE_Tokenizer` of the official Assignment 1 (see [Lecture 1](/courses/cs336/learn/tokenization)).\n\n"
    "**Input** (first line holds two integers; then one record per line):\n\n"
    "- Line 1: `M W` — number of merges to learn, number of vocabulary words;\n"
    "- Next `W` lines: `word count` each — a word and its corpus frequency (words start split into single characters);\n"
    "- Next line: `Q` — number of query words;\n"
    "- Next `Q` lines: one query word per line.\n\n"
    "**Output**:\n\n"
    "- First `M` lines: one merge per line in learning order, `a b -> ab`; training may stop early when no adjacent pair remains;\n"
    "- Next `Q` lines: the encoding of each query word, tokens separated by spaces.\n\n"
    "**Training rules** (kept deterministic): each round counts weighted frequencies of all adjacent symbol pairs (a word contributes `count` times); the most frequent pair is merged; **ties break to the lexicographically smallest pair** (compare the left symbol first). To encode a query, start from single characters and apply the merges in order (one left-to-right greedy pass per merge).",
    [
        "频次统计就是「每个词内部相邻的两个符号」逐对计数，别忘了乘上这个词的出现次数 count。",
        "平票别乱选：把所有候选对放进 sorted() 再遍历，只严格大于当前最佳频次才替换，字典序最小自然胜出。",
        "合并要扫全部词实例、从左到右；i 命中一对就跳两位（i += 2），避免 abab 这种交错串被重复消费。",
    ],
    ["bpe", "分词", "tokenizer"],
    [{"label": "讲义 1：概述与分词", "href": "/courses/cs336/learn/tokenization"},
     {"label": "Sennrich et al. 2016（BPE 原论文）", "href": "https://arxiv.org/abs/1608.03025"}],
    bpe_todo, bpe_main,
    [
        ("5 4\nlow 5\nlower 2\nnewest 3\nwidest 1\n3\nlow\nlowest\nwidening\n", False),
        ("3 3\nabab 2\nab 1\nba 3\n2\nabab\nbab\n", False),
        ("6 2\naaa 3\nabb 2\n2\naaaa\nabba\n", True),
        ("4 3\nxyxy 2\nxyy 3\nxx 1\n3\nxyxyxy\nyxx\nxxx\n", True),
    ],
    checker=None, time_ms=2000,
)

# ---------- A1-2 rmsnorm-swiglu ----------
rms_todo = '''\
def rmsnorm(x, eps):
    """RMSNorm：x_i / sqrt(mean(x^2) + eps)，缩放权重 g = 1。"""
    # TODO: 按 RMSNorm 公式计算
    return []


def swiglu(u, v):
    """SwiGLU：silu(u_i) * v_i，其中 silu(t) = t * sigmoid(t)。"""
    # TODO: 元素级计算门控输出
    return []
'''

rms_main = '''\
def main():
    toks = sys.stdin.read().split()
    it = iter(toks)
    n = int(next(it)); eps = float(next(it))
    x = [float(next(it)) for _ in range(n)]
    m = int(next(it))
    u = [float(next(it)) for _ in range(m)]
    v = [float(next(it)) for _ in range(m)]
    print(" ".join(f"{t:.4f}" for t in rmsnorm(x, eps)))
    print(" ".join(f"{t:.4f}" for t in swiglu(u, v)))
'''

prob(
    "a1-basics", "rmsnorm-swiglu", "norm.py",
    "第 2 题：RMSNorm 与 SwiGLU 前向",
    "Task 2: RMSNorm and SwiGLU Forward",
    "easy",
    "实现现代 Transformer 块的两个数值组件：RMSNorm 与 SwiGLU（官方 Assignment 1 的 `RMSNorm` / `SwiGLU`，见[讲义 3：架构](/courses/cs336/learn/architecture)）。\n\n"
    "**输入**（全部空白分隔）：\n\n"
    "- `n eps` —— 向量长度与 $\\epsilon$；\n"
    "- `n` 个浮点数：向量 $x$；\n"
    "- `m` —— 门控向量的长度；\n"
    "- `m` 个浮点数：$u$（门分支）；再 `m` 个浮点数：$v$（值分支）。\n\n"
    "**输出**（各一行，保留 4 位小数）：\n\n"
    "- 第 1 行：$\\mathrm{RMSNorm}(x)$，即 $x_i / \\sqrt{\\mathrm{mean}(x^2) + \\epsilon}$（缩放权重 $g=1$）；\n"
    "- 第 2 行：SwiGLU 输出 $\\mathrm{SiLU}(u_i) \\cdot v_i$，其中 $\\mathrm{SiLU}(t) = \\dfrac{t}{1+e^{-t}}$。",
    "Implement two numerical components of a modern Transformer block: RMSNorm and SwiGLU (from the official Assignment 1 `RMSNorm` / `SwiGLU`; see [Lecture 3: Architectures](/courses/cs336/learn/architecture)).\n\n"
    "**Input** (whitespace-separated):\n\n"
    "- `n eps` — vector length and $\\epsilon$;\n"
    "- `n` floats: vector $x$;\n"
    "- `m` — length of the gating vectors;\n"
    "- `m` floats: $u$ (gate branch); then `m` floats: $v$ (value branch).\n\n"
    "**Output** (one line each, 4 decimal places):\n\n"
    "- Line 1: $\\mathrm{RMSNorm}(x)$, i.e. $x_i / \\sqrt{\\mathrm{mean}(x^2) + \\epsilon}$ (with $g=1$);\n"
    "- Line 2: the SwiGLU output $\\mathrm{SiLU}(u_i) \\cdot v_i$, where $\\mathrm{SiLU}(t) = \\dfrac{t}{1+e^{-t}}$.",
    [
        "RMSNorm 的分母是对整个向量求一个标量：先算 mean(x²)（平方的均值），再加 eps 后开方。",
        "SiLU 就是 sigmoid 加权：t·sigmoid(t)，用 math.exp 时注意负数指数不会溢出。",
        "两个输出都要和输入等长；格式化用 f\"{v:.4f}\"。",
    ],
    ["rmsnorm", "swiglu", "归一化"],
    [{"label": "讲义 3：架构与超参数", "href": "/courses/cs336/learn/architecture"}],
    rms_todo, rms_main,
    [
        ("4 0.0001\n1.0 -2.0 3.0 0.5\n3\n0.7 -1.2 2.0\n1.5 0.3 -0.8\n", False),
        ("2 0.01\n-3.0 4.0\n2\n1.0 -1.0\n2.0 2.0\n", False),
        ("5 1e-5\n0.2 -0.5 1.5 -2.5 3.0\n5\n1 2 3 4 5\n0.1 0.2 0.3 0.4 0.5\n", True),
        ("1 0.0\n7.0\n1\n-2.0\n3.0\n", True),
    ],
    checker=("float", 1e-6),
)

# ---------- A1-3 rope-rotation ----------
rope_todo = '''\
def rope_rotate(x, m):
    """对向量 x 按位置 m 做 RoPE 旋转（交错配对约定，见题面），返回旋转后的向量。"""
    # TODO: 按 (x[2i], x[2i+1]) 配对旋转
    return []
'''

rope_main = '''\
def main():
    toks = sys.stdin.read().split()
    d = int(toks[0]); m = int(toks[1])
    x = [float(t) for t in toks[2:2 + d]]
    print(" ".join(f"{t:.4f}" for t in rope_rotate(x, m)))
'''

prob(
    "a1-basics", "rope-rotation", "rope.py",
    "第 3 题：RoPE 旋转位置编码",
    "Task 3: RoPE Rotary Position Embedding",
    "medium",
    "实现旋转位置编码（RoPE）对一个查询向量施加位置旋转（官方 Assignment 1 的 `RotaryPositionalEmbedding`，见[讲义 3：架构](/courses/cs336/learn/architecture)）。\n\n"
    "**输入**：\n\n"
    "- 第 1 行：`d m` —— 向量维度 $d$（保证为偶数）与位置序号 $m$（整数，$0 \\le m < 2^{31}$）；\n"
    "- 第 2 行：$d$ 个浮点数，向量 $x$。\n\n"
    "**输出**（一行，保留 4 位小数）：旋转后的向量。\n\n"
    "**旋转规则**（交错配对约定）：对 $i = 0, 1, \\dots, d/2-1$，令 $\\theta_i = 10000^{-2i/d}$，把 $(x_{2i},\\, x_{2i+1})$ 视作二维平面上的点，绕原点旋转角度 $m\\theta_i$：\n\n"
    "$$x'_{2i} = x_{2i}\\cos(m\\theta_i) - x_{2i+1}\\sin(m\\theta_i)\\quad x'_{2i+1} = x_{2i}\\sin(m\\theta_i) + x_{2i+1}\\cos(m\\theta_i)$$",
    "Implement the rotary position embedding (RoPE) rotation applied to a query vector (the official Assignment 1 `RotaryPositionalEmbedding`; see [Lecture 3: Architectures](/courses/cs336/learn/architecture)).\n\n"
    "**Input**:\n\n"
    "- Line 1: `d m` — dimension $d$ (always even) and position index $m$ (integer, $0 \\le m < 2^{31}$);\n"
    "- Line 2: $d$ floats, the vector $x$.\n\n"
    "**Output** (one line, 4 decimal places): the rotated vector.\n\n"
    "**Rotation rule** (interleaved pairing): for $i = 0, 1, \\dots, d/2-1$, let $\\theta_i = 10000^{-2i/d}$ and treat $(x_{2i},\\, x_{2i+1})$ as a point on a 2-D plane, rotated by angle $m\\theta_i$:\n\n"
    "$$x'_{2i} = x_{2i}\\cos(m\\theta_i) - x_{2i+1}\\sin(m\\theta_i)\\quad x'_{2i+1} = x_{2i}\\sin(m\\theta_i) + x_{2i+1}\\cos(m\\theta_i)$$",
    [
        "每对 (x[2i], x[2i+1]) 是一次独立的二维旋转；theta 随 i 几何衰减（10000 的负指数）。",
        "m * theta 可能很大，math.cos/math.sin 直接吃大参数没问题（弧度制），不要自己取模。",
        "旋转保持向量二范数不变——算完可以自查 sqrt(sum(x'^2)) 是否等于原来的模长。",
    ],
    ["rope", "位置编码", "transformer"],
    [{"label": "讲义 3：架构与超参数", "href": "/courses/cs336/learn/architecture"},
     {"label": "RoFormer 原论文", "href": "https://arxiv.org/abs/2104.09864"}],
    rope_todo, rope_main,
    [
        ("4 3\n1.0 0.0 0.5 0.5\n", False),
        ("6 0\n1.5 -2.0 0.3 0.7 -1.1 2.2\n", False),
        ("8 100000\n0.1 -0.2 0.3 -0.4 0.5 -0.6 0.7 -0.8\n", True),
        ("2 12345\n3.0 -4.0\n", True),
    ],
    checker=("float", 1e-6),
)

# ---------- A1-4 scaled-dot-attention ----------
attn_todo = '''\
def softmax(scores):
    """数值稳定的 softmax：减去最大值再指数归一。"""
    # TODO
    return []


def causal_attention(Q, K, V, d):
    """单头缩放点积注意力，带因果掩码：位置 i 只能看 j <= i。
    返回 (T×T 注意力矩阵, T×d 输出矩阵)。"""
    # TODO: 得分 = Q·K / sqrt(d)；掩码后逐行 softmax；输出 = attn @ V
    return [], []
'''

attn_main = '''\
def main():
    toks = sys.stdin.read().split()
    it = iter(toks)
    T = int(next(it)); d = int(next(it))
    def mat(rows):
        return [[float(next(it)) for _ in range(d)] for _ in range(rows)]
    Q, K, V = mat(T), mat(T), mat(T)
    attn, out = causal_attention(Q, K, V, d)
    for row in attn:
        print(" ".join(f"{t:.4f}" for t in row))
    for row in out:
        print(" ".join(f"{t:.4f}" for t in row))
'''

prob(
    "a1-basics", "scaled-dot-attention", "attention.py",
    "第 4 题：因果掩码的缩放点积注意力",
    "Task 4: Causal Scaled Dot-Product Attention",
    "medium",
    "实现单头缩放点积自注意力（官方 Assignment 1 的 `scaled_dot_product_attention`，见[讲义 3：架构](/courses/cs336/learn/architecture)）。\n\n"
    "**输入**（全部空白分隔）：\n\n"
    "- `T d` —— 序列长度与特征维；\n"
    "- `T` 行，每行 `d` 个浮点数：查询矩阵 $Q$；\n"
    "- 再 `T` 行：键矩阵 $K$；再 `T` 行：值矩阵 $V$。\n\n"
    "**输出**（保留 4 位小数）：\n\n"
    "- 先 `T` 行：注意力矩阵——第 $i$ 行是 $\\mathrm{softmax}\\!\\left(\\dfrac{q_i k_j^\\top}{\\sqrt{d}}\\right)$ 在 $j \\le i$ 上的归一化概率（因果掩码：位置 $i$ 看不到 $j > i$，这些格子输出 0）；\n"
    "- 再 `T` 行：输出矩阵 $O = A\\,V$，每行 `d` 个数。\n\n"
    "**要求**：softmax 用数值稳定写法（先减最大值）；除以 $\\sqrt{d}$ 在掩码之前。",
    "Implement single-head scaled dot-product self-attention (the official Assignment 1 `scaled_dot_product_attention`; see [Lecture 3: Architectures](/courses/cs336/learn/architecture)).\n\n"
    "**Input** (whitespace-separated):\n\n"
    "- `T d` — sequence length and feature dimension;\n"
    "- `T` rows of `d` floats: the query matrix $Q$;\n"
    "- another `T` rows: keys $K$; another `T` rows: values $V$.\n\n"
    "**Output** (4 decimal places):\n\n"
    "- First `T` rows: the attention matrix — row $i$ is $\\mathrm{softmax}\\!\\left(\\dfrac{q_i k_j^\\top}{\\sqrt{d}}\\right)$ over $j \\le i$ (causal mask: position $i$ cannot see $j > i$; those cells are 0);\n"
    "- Then `T` rows: the output matrix $O = A\\,V$, `d` numbers per row.\n\n"
    "**Requirements**: use the numerically stable softmax (subtract the max first); divide by $\\sqrt{d}$ before masking.",
    [
        "得分矩阵一行行算：score[i][j] = sum(Q[i]*K[j]) / sqrt(d)，j 只到 i 为止。",
        "softmax 前把本行（合法部分）的最大值减掉，防止 exp 上溢。",
        "输出 = 注意力权重对 V 加权求和：O[i] = Σ_j A[i][j] * V[j]。",
    ],
    ["attention", "transformer", "softmax"],
    [{"label": "讲义 3：架构与超参数", "href": "/courses/cs336/learn/architecture"},
     {"label": "讲义 6：内核与 Triton", "href": "/courses/cs336/learn/kernels"}],
    attn_todo, attn_main,
    [
        ("3 2\n1 0\n0 1\n1 1\n1 0\n0 1\n1 1\n1 0\n0 1\n1 -1\n", False),
        ("4 2\n0.5 -0.5\n1.0 0.0\n-1.0 1.0\n0.2 0.3\n0.5 -0.5\n1.0 0.0\n-1.0 1.0\n0.2 0.3\n1 0\n0 1\n1 1\n0 0\n", False),
        ("5 3\n0.3 -0.2 0.1\n0.5 0.1 -0.4\n-0.2 0.7 0.6\n1.0 -0.5 0.2\n0.0 0.0 0.0\n0.9 0.1 -0.3\n-0.4 0.2 0.5\n0.6 -0.6 0.1\n0.2 0.3 -0.1\n0.0 0.1 0.2\n1 0 0\n0 1 0\n0 0 1\n1 1 1\n-1 0 2\n", True),
        ("2 4\n0.1 0.2 -0.3 0.4\n-0.5 0.6 0.7 -0.8\n0.2 -0.1 0.4 0.3\n-0.6 0.5 -0.7 0.8\n1 1 1 1\n0.5 -0.5 2 -1\n", True),
    ],
    checker=("float", 1e-6),
)

# ---------- A1-5 adamw-optimizer ----------
adamw_todo = '''\
def adamw_step(w, m, v, grad, t, lr, beta1, beta2, eps, lam):
    """PyTorch 式解耦权重衰减 AdamW 的一步更新，返回 (w, m, v)。

    m = beta1*m + (1-beta1)*grad          v = beta2*v + (1-beta2)*grad^2
    mhat = m / (1 - beta1^t)              vhat = v / (1 - beta2^t)
    w = w - lr * (lam * w + mhat / (sqrt(vhat) + eps))
    """
    # TODO
    return w, m, v
'''

adamw_main = '''\
def main():
    toks = sys.stdin.read().split()
    it = iter(toks)
    n = int(next(it)); steps = int(next(it))
    w = [float(next(it)) for _ in range(n)]
    lr = float(next(it)); beta1 = float(next(it)); beta2 = float(next(it))
    eps = float(next(it)); lam = float(next(it))
    m = [0.0] * n
    v = [0.0] * n
    for t in range(1, steps + 1):
        grad = [float(next(it)) for _ in range(n)]
        w, m, v = adamw_step(w, m, v, grad, t, lr, beta1, beta2, eps, lam)
    print(" ".join(f"{t:.6f}" for t in w))
'''

prob(
    "a1-basics", "adamw-optimizer", "adamw.py",
    "第 5 题：AdamW 优化器逐步更新",
    "Task 5: AdamW Optimizer Step-by-Step",
    "medium",
    "实现 AdamW 的一步更新（官方 Assignment 1 的 `AdamW`，见[讲义 2](/courses/cs336/learn/resource-accounting)与[讲义 11](/courses/cs336/learn/scaling-laws-2)里优化器的讨论）。\n\n"
    "**输入**（全部空白分隔）：\n\n"
    "- 第 1 行：`n steps` —— 参数个数与更新步数；\n"
    "- 第 2 行：`n` 个浮点数，初始参数 $w$；\n"
    "- 第 3 行：`lr beta1 beta2 eps lambda` —— 学习率、两个动量系数、数值稳定项与解耦权重衰减系数；\n"
    "- 接下来 `steps` 行：每行 `n` 个浮点数，该步的梯度。\n\n"
    "**输出**（一行，保留 6 位小数）：`steps` 步之后的所有参数。\n\n"
    "**每步公式**（$t$ 从 1 开始计；$m$、$v$ 初始为 0）：\n\n"
    "$$m \\leftarrow \\beta_1 m + (1-\\beta_1)\\,g \\quad v \\leftarrow \\beta_2 v + (1-\\beta_2)\\,g^2$$\n"
    "$$\\hat m = \\dfrac{m}{1-\\beta_1^{t}} \\quad \\hat v = \\dfrac{v}{1-\\beta_2^{t}} \\quad w \\leftarrow w - \\alpha\\left(\\lambda w + \\dfrac{\\hat m}{\\sqrt{\\hat v} + \\epsilon}\\right)$$",
    "Implement one step of the AdamW update (the official Assignment 1 `AdamW`; see [Lecture 2](/courses/cs336/learn/resource-accounting) and the optimizer discussion in [Lecture 11](/courses/cs336/learn/scaling-laws-2)).\n\n"
    "**Input** (whitespace-separated):\n\n"
    "- Line 1: `n steps` — number of parameters and number of steps;\n"
    "- Line 2: `n` floats, the initial parameters $w$;\n"
    "- Line 3: `lr beta1 beta2 eps lambda` — learning rate, two momentum coefficients, the numerical-stability epsilon, and the decoupled weight-decay coefficient;\n"
    "- Next `steps` lines: `n` floats each, the gradient for that step.\n\n"
    "**Output** (one line, 6 decimal places): all parameters after `steps` updates.\n\n"
    "**Per-step formulas** ($t$ counts from 1; $m$, $v$ start at 0):\n\n"
    "$$m \\leftarrow \\beta_1 m + (1-\\beta_1)\\,g \\quad v \\leftarrow \\beta_2 v + (1-\\beta_2)\\,g^2$$\n"
    "$$\\hat m = \\dfrac{m}{1-\\beta_1^{t}} \\quad \\hat v = \\dfrac{v}{1-\\beta_2^{t}} \\quad w \\leftarrow w - \\alpha\\left(\\lambda w + \\dfrac{\\hat m}{\\sqrt{\\hat v} + \\epsilon}\\right)$$",
    [
        "一阶/二阶矩的偏置修正用的 t 是步数（从 1 开始），不是参数下标。",
        "权重衰减是解耦的：先单独算 lam*w，与自适应步长 mhat/(sqrt(vhat)+eps) 相加后再乘学习率。",
        "eps 加在根号外面（sqrt(vhat)+eps），与 PyTorch 一致。",
    ],
    ["adamw", "优化器", "训练"],
    [{"label": "讲义 11：缩放定律二（优化器与调度）", "href": "/courses/cs336/learn/scaling-laws-2"}],
    adamw_todo, adamw_main,
    [
        ("2 3\n1.0 -1.0\n0.1 0.9 0.999 1e-8 0.01\n0.2 -0.3\n0.1 -0.1\n0.05 -0.05\n", False),
        ("1 1\n5.0\n0.01 0.9 0.999 1e-8 0.0\n1.0\n", False),
        ("3 5\n0.5 -0.5 0.0\n0.05 0.8 0.95 1e-9 0.1\n0.3 0.3 0.3\n0.1 -0.1 0.2\n-0.2 0.05 0.0\n0.01 0.01 -0.01\n0.4 -0.4 0.2\n", True),
        ("2 8\n0.0 0.0\n0.2 0.9 0.999 1e-8 0.05\n0.5 0.5\n0.5 0.5\n0.5 0.5\n0.5 0.5\n0.5 0.5\n0.5 0.5\n0.5 0.5\n0.5 0.5\n", True),
    ],
    checker=("float", 1e-6),
)

# ================================================================ 作业 2：a2-systems

PACK_A2 = {
    "id": "a2-systems", "item": "a2", "repo": "assignment/a2",
    "title": "作业 2：Systems——FlashAttention 与并行核算",
    "intro": (
        "对应官方 Assignment 2「Systems」里能在 CPU 上精确验证的部分：在线 softmax 的分块计算（FlashAttention 的核心）、"
        "训练显存的逐项核算、并行策略（DP / ZeRO / 流水线）的显存与通信计算。\n\n"
        "官方作业的重头戏（PyTorch 剖析、Triton 写 FlashAttention2、多机训练）需要 GPU，"
        "请到[官方作业页](https://github.com/stanford-cs336/assignment2-systems)完成；"
        "站内题把「在线 softmax」做成可精确对答案的数值题，把显存/并行的估算做成整数算术题。\n\n"
        "浮点题按 $10^{-4}$ 容差判题；整数题按逐字节精确比较。"
    ),
}

# ---------- A2-1 flash-attention ----------
fa_todo = '''\
def flash_attention_blocks(q, K, V, B, d):
    """单查询 FlashAttention：把 K、V 按 B 行分块流式处理，维护 running max m 与 running sum l。
    返回 (stats, out)：stats 是每个块处理完后的 (m, l) 列表；out 是最终输出向量（除以 l）。"""
    # TODO: online softmax——记住 rescale = exp(m_old - m_new)
    return [], []
'''

fa_main = '''\
def main():
    toks = sys.stdin.read().split()
    it = iter(toks)
    d = int(next(it)); T = int(next(it)); B = int(next(it))
    q = [float(next(it)) for _ in range(d)]
    def mat(rows):
        return [[float(next(it)) for _ in range(d)] for _ in range(rows)]
    K, V = mat(T), mat(T)
    stats, out = flash_attention_blocks(q, K, V, B, d)
    for m, l in stats:
        print(f"{m:.6f} {l:.6f}")
    print(" ".join(f"{t:.6f}" for t in out))
'''

prob(
    "a2-systems", "flash-attention", "flash.py",
    "第 1 题：FlashAttention 的在线 softmax",
    "Task 1: FlashAttention Online Softmax",
    "hard",
    "对单个查询向量实现 FlashAttention 的分块在线 softmax（官方 Assignment 2 的 FlashAttention2 内核里 CPU 上可复现的那部分数学，见[讲义 6：内核与 Triton](/courses/cs336/learn/kernels)）。\n\n"
    "**输入**（全部空白分隔）：\n\n"
    "- `d T B` —— 特征维、键值行数、块大小（保证 `B` 整除 `T`）；\n"
    "- `d` 个浮点数：查询向量 $q$；\n"
    "- `T` 行：键矩阵 $K$；再 `T` 行：值矩阵 $V$（每行 `d` 个数）。\n\n"
    "**输出**（保留 6 位小数）：\n\n"
    "- 前 `T/B` 行：每处理完第 $j$ 个块后的**运行统计** $m_j$ 与 $l_j$（$m$ 是到目前为止所有得分的最大值，$l$ 是按当前 $m$ 重缩放后的 $\\sum e^{s - m}$）；\n"
    "- 最后一行：最终输出向量 $o = a / l$。\n\n"
    "**算法**（对每个块）：先算本块得分 $s_i = q\\cdot k_i / \\sqrt{d}$；$m_\\text{new} = \\max(m, \\max_i s_i)$；旧的累加和与累加器按 $e^{m_\\text{old} - m_\\text{new}}$ 重缩放；再累加 $e^{s_i - m_\\text{new}}$ 与对应的值。初始 $m = -\\infty$、$l = 0$。数学上结果与普通 softmax 注意力完全一致——这正是 FlashAttention 的卖点：**不物化 $T\\times T$ 矩阵也不牺牲精度**。",
    "Implement FlashAttention's chunked online softmax for a single query vector (the CPU-reproducible math inside the FlashAttention2 kernel of the official Assignment 2; see [Lecture 6: Kernels and Triton](/courses/cs336/learn/kernels)).\n\n"
    "**Input** (whitespace-separated):\n\n"
    "- `d T B` — feature dimension, number of key/value rows, block size (`B` always divides `T`);\n"
    "- `d` floats: the query vector $q$;\n"
    "- `T` rows: keys $K$; then `T` rows: values $V$ (`d` numbers per row).\n\n"
    "**Output** (6 decimal places):\n\n"
    "- First `T/B` lines: the **running statistics** $m_j$ and $l_j$ after processing block $j$ ($m$ is the max score so far, $l$ is $\\sum e^{s - m}$ rescaled to the current $m$);\n"
    "- Last line: the final output vector $o = a / l$.\n\n"
    "**Algorithm** (per block): compute block scores $s_i = q\\cdot k_i / \\sqrt{d}$; $m_\\text{new} = \\max(m, \\max_i s_i)$; rescale the old sum and accumulator by $e^{m_\\text{old} - m_\\text{new}}$; then accumulate $e^{s_i - m_\\text{new}}$ and the matching values. Initially $m = -\\infty$, $l = 0$. The math is exactly equivalent to plain softmax attention — FlashAttention's selling point: **no $T\\times T$ materialization, no loss of precision**.",
    [
        "第一块的 rescale 是 e^(-inf) = 0，直接把 l 和 acc 置零即可（注意 float(\"-inf\") 不能进 math.exp 之外的位置）。",
        "每块两步：先用新 max 重缩放旧量，再无溢出地累加本块的 exp(s - m_new)。",
        "最终输出是 acc/l——l 从头到尾都是正的（只要有过至少一个块）。",
    ],
    ["flash-attention", "在线 softmax", "内核"],
    [{"label": "讲义 6：内核与 Triton", "href": "/courses/cs336/learn/kernels"},
     {"label": "FlashAttention 论文", "href": "https://arxiv.org/abs/2205.14135"}],
    fa_todo, fa_main,
    [
        ("2 4 2\n1.0 0.5\n1 0\n0 1\n1 1\n0 0\n1 0\n0 1\n0 0\n1 1\n", False),
        ("3 6 3\n0.2 -0.1 0.4\n1 0 0\n0 1 0\n0 0 1\n1 1 0\n0 1 1\n1 0 1\n0.5 0 0\n0 0.5 0\n0 0 0.5\n1 0.5 0\n0.2 1 0.3\n0 0 1\n", False),
        ("1 5 1\n0.7\n2.0\n-1.0\n0.5\n1.5\n-0.5\n1.0\n2.0\n3.0\n4.0\n5.0\n", True),
        ("2 8 4\n-0.3 0.8\n0.5 0.5\n-0.5 0.5\n1 0\n0 1\n-1 1\n1 -1\n0.2 0.2\n-0.2 0.2\n1 0\n0 1\n1 1\n0 0\n2 -1\n0.5 0.5\n-1 1\n1 1\n", True),
    ],
    checker=("float", 1e-6), time_ms=2000,
)

# ---------- A2-2 memory-accounting ----------
mem_todo = '''\
def count_params(L, d, V, h):
    """题面架构的总参数量（整数）：V*d + L*(4d^2 + 3*h*d + 2*d) + d。"""
    # TODO
    return 0


def training_memory_bytes(N, p, o):
    """权重 + 梯度 + 优化器状态的字节数（整数）：N*(p + p + o)。"""
    # TODO
    return 0


def activation_bytes(L, b, s, k, d, p):
    """激活显存（整数）：b*s*L*k*d*p。"""
    # TODO
    return 0
'''

mem_main = '''\
def main():
    toks = sys.stdin.read().split()
    L, d, V, h, b, s, p, o, k, G = (int(toks[i]) for i in range(10))
    mem_limit = int(toks[10])
    N = count_params(L, d, V, h)
    total = training_memory_bytes(N, p, o)
    act = activation_bytes(L, b, s, k, d, p)
    per_gpu_zero3 = total // G + act
    print(N)
    print(total)
    print(act)
    print("yes" if per_gpu_zero3 <= mem_limit * (1024 ** 3) else "no")
'''

prob(
    "a2-systems", "memory-accounting", "memory.py",
    "第 2 题：训练显存核算器",
    "Task 2: Training Memory Accounting",
    "medium",
    "给定架构与训练配置，算出参数量与显存占用（官方 Assignment 2 的 memory 部分，见[讲义 2：资源核算](/courses/cs336/learn/resource-accounting)）。全部是**整数算术**，按逐字节精确比较。\n\n"
    "**架构**（题面统一定义，权重按字节 $p$ 存 bf16，输出层与嵌入共享权重）：嵌入 $V d$；每层注意力（Q、K、V、O 四个 $d\\times d$ 投影）$4d^2$、前馈（三个 $h \\times d$ 矩阵）$3hd$、两个 RMSNorm 各 $d$；最后还有 1 个输出 RMSNorm 的 $d$。即 $N = Vd + L(4d^2 + 3hd + 2d) + d$。\n\n"
    "**输入**（一行 11 个整数）：`L d V h b s p o k G mem_limit`\n\n"
    "- $L$ 层数、$d$ 模型维、$V$ 词表大小、$h$ 前馈隐藏维、$b$ 批大小、$s$ 序列长度；\n"
    "- $p$ 每参数权重字节数、$o$ 每参数优化器状态字节数、$k$ 激活系数（每层每 token 保留 $k$ 份 $d$ 维向量）；\n"
    "- $G$ GPU 数、`mem_limit` 每卡显存上限（GiB）。\n\n"
    "**输出**（4 行）：\n\n"
    "1. 总参数量 $N$；\n"
    "2. 权重+梯度+优化器状态字节数 $N(p+p+o)$；\n"
    "3. 激活字节数 $b \\cdot s \\cdot L \\cdot k \\cdot d \\cdot p$；\n"
    "4. ZeRO-3 下（前两项之和按 $G$ 卡**整除分片**、激活不分片）每卡占用是否不超过上限，输出 `yes` 或 `no`。",
    "Given an architecture and training configuration, compute the parameter count and memory footprint (the memory part of the official Assignment 2; see [Lecture 2: Resource Accounting](/courses/cs336/learn/resource-accounting)). Everything is **integer arithmetic**, compared byte-exact.\n\n"
    "**Architecture** (fixed for this task; weights stored in bf16 of $p$ bytes; the output projection shares weights with the embedding): embedding $Vd$; per layer attention (Q, K, V, O, four $d\\times d$ projections) $4d^2$, feed-forward (three $h \\times d$ matrices) $3hd$, two RMSNorms of $d$ each; plus one final output RMSNorm of $d$. So $N = Vd + L(4d^2 + 3hd + 2d) + d$.\n\n"
    "**Input** (11 integers on one line): `L d V h b s p o k G mem_limit`\n\n"
    "- $L$ layers, $d$ model dimension, $V$ vocab size, $h$ FFN hidden size, $b$ batch size, $s$ sequence length;\n"
    "- $p$ weight bytes per param, $o$ optimizer-state bytes per param, $k$ activation factor ($k$ vectors of size $d$ kept per token per layer);\n"
    "- $G$ GPUs, `mem_limit` per-GPU memory budget in GiB.\n\n"
    "**Output** (4 lines):\n\n"
    "1. total parameters $N$;\n"
    "2. weight+gradient+optimizer bytes $N(p+p+o)$;\n"
    "3. activation bytes $b \\cdot s \\cdot L \\cdot k \\cdot d \\cdot p$;\n"
    "4. under ZeRO-3 (the first two terms sharded evenly — integer division — activations unsharded), whether per-GPU usage fits: `yes` or `no`.",
    [
        "参数量逐项加：嵌入 Vd、每层 4d²+3hd+2d、末尾的 d；别忘输出层与嵌入共享权重（只算一次）。",
        "显存三件套按「每参数字节数」乘：权重 p、梯度 p、优化器状态 o。",
        "ZeRO-3 用整除分片（//），激活不切分；比较时把 GiB 换成字节（* 1024^3）。",
    ],
    ["显存", "资源核算", "zero"],
    [{"label": "讲义 2：PyTorch 与资源核算", "href": "/courses/cs336/learn/resource-accounting"},
     {"label": "讲义 7：并行一（ZeRO）", "href": "/courses/cs336/learn/parallelism-1"}],
    mem_todo, mem_main,
    [
        ("32 1024 32000 2816 8 2048 2 12 10 8 75\n", False),
        ("12 512 8000 2048 4 1024 2 12 8 2 40\n", False),
        ("24 2048 50000 5632 4 4096 2 12 12 8 190\n", True),
        ("6 256 4000 1024 16 512 2 12 6 4 24\n", True),
    ],
    checker=None,
)

# ---------- A2-3 parallel-strategies ----------
par_todo = '''\
def dp_per_gpu_bytes(P, p, o):
    """纯数据并行：每卡都复制全套权重、梯度、优化器状态。"""
    # TODO
    return 0


def zero3_per_gpu_bytes(P, p, o, G):
    """ZeRO-3：三类显存按 G 卡整除分片（// 整除）。"""
    # TODO
    return 0


def bubble_percent(stages, microbatches):
    """流水线空泡占比：(stages-1)/(microbatches+stages-1) * 100。"""
    # TODO
    return 0.0
'''

par_main = '''\
def main():
    toks = sys.stdin.read().split()
    P = int(toks[0]); p = int(toks[1]); o = int(toks[2]); G = int(toks[3])
    stages = int(toks[4]); micro = int(toks[5])
    print(dp_per_gpu_bytes(P, p, o))
    print(zero3_per_gpu_bytes(P, p, o, G))
    print(f"{bubble_percent(stages, micro):.2f}")
'''

prob(
    "a2-systems", "parallel-strategies", "parallel.py",
    "第 3 题：并行策略的显存与空泡计算",
    "Task 3: Parallelism Memory and Bubble Accounting",
    "easy",
    "把第 7、8 讲的三条公式写成程序（见[讲义 7：并行一](/courses/cs336/learn/parallelism-1)与[讲义 8：并行二](/courses/cs336/learn/parallelism-2)）。前两行按**整数**精确比较，第三行按 $10^{-4}$ 容差。\n\n"
    "**输入**（一行 6 个整数）：`P p o G stages microbatches`\n\n"
    "- $P$ 参数量、$p$ 每参数权重字节数（bf16 为 2）、$o$ 每参数优化器状态字节数（AdamW fp32 通常 12）；\n"
    "- $G$ GPU 数（数据并行的副本数、也是 ZeRO 的分片数）；`stages` 流水级数；`microbatches` 一个 batch 切成的 micro-batch 数。\n\n"
    "**输出**（3 行）：\n\n"
    "1. 纯数据并行下**每卡**的「权重+梯度+优化器」字节数（全量复制，$P(p+p+o)$）；\n"
    "2. ZeRO-3 下每卡的这三类显存（$P(p+p+o)$ 除以 $G$，**向下取整**）；\n"
    "3. 流水线空泡占比 $\\dfrac{\\text{stages}-1}{\\text{microbatches}+\\text{stages}-1} \\times 100$，保留 2 位小数。",
    "Turn the three formulas from Lectures 7–8 into a program (see [Lecture 7: Parallelism I](/courses/cs336/learn/parallelism-1) and [Lecture 8: Parallelism II](/courses/cs336/learn/parallelism-2)). The first two lines are compared **byte-exact as integers**; the third uses a $10^{-4}$ tolerance.\n\n"
    "**Input** (6 integers on one line): `P p o G stages microbatches`\n\n"
    "- $P$ parameter count, $p$ weight bytes per param (2 for bf16), $o$ optimizer-state bytes per param (12 for fp32 AdamW);\n"
    "- $G$ number of GPUs (data-parallel replicas and ZeRO shards); `stages` pipeline stages; `microbatches` micro-batches per batch.\n\n"
    "**Output** (3 lines):\n\n"
    "1. per-GPU weight+gradient+optimizer bytes under pure data parallelism (full replication, $P(p+p+o)$);\n"
    "2. the same three terms per GPU under ZeRO-3 ($P(p+p+o)$ divided by $G$, **floor**);\n"
    "3. pipeline bubble fraction $\\dfrac{\\text{stages}-1}{\\text{microbatches}+\\text{stages}-1} \\times 100$, 2 decimal places.",
    [
        "纯 DP 是全量复制：每卡都拿完整的一份 P(p+p+o)。",
        "ZeRO-3 用整除（//）——输入保证不整除时也要按题面定义取下整。",
        "空泡公式的分母是 m+p-1，不是 m。",
    ],
    ["并行", "流水线", "zero"],
    [{"label": "讲义 7：并行一（数据并行与 ZeRO）", "href": "/courses/cs336/learn/parallelism-1"},
     {"label": "讲义 8：并行二（张量与流水线）", "href": "/courses/cs336/learn/parallelism-2"}],
    par_todo, par_main,
    [
        ("7000000000 2 12 8 8 56\n", False),
        ("1000000000 2 12 4 4 32\n", False),
        ("46000000000 2 12 64 16 256\n", True),
        ("200000000 2 12 2 2 2\n", True),
    ],
    checker=("float", 1e-6),
)

# ================================================================ 作业 3：a3-scaling

PACK_A3 = {
    "id": "a3-scaling", "item": "a3", "repo": "assignment/a3",
    "title": "作业 3：Scaling——Chinchilla 配比、FLOPs 计算器与缩放律拟合",
    "intro": (
        "对应官方 Assignment 3「Scaling」的可离线部分：Chinchilla 最优配比、训练 FLOPs 与墙钟时间的计算、"
        "缩放定律的幂律拟合（官方作业用 API 拉真实训练数据拟合，站内改为给定的合成数据，数学完全一样）。\n\n"
        "见[讲义 9：缩放定律一](/courses/cs336/learn/scaling-laws)。浮点题按 $10^{-4}$ 容差判题；"
        "FLOPs 一题是**大整数**精确算术（Python 大整数无溢出），最后一行时间按容差。"
    ),
}

# ---------- A3-1 chinchilla-optimal ----------
chi_todo = '''\
def optimal_params(C, r):
    """给定总 FLOPs C 与配比 r（每个参数配 r 个 token），按 C = 6*N*D、D = r*N 求 N 和 D。"""
    # TODO: 解出 N = sqrt(C / (6*r))，D = r*N
    return 0.0, 0.0


def train_hours(C, gpus, flops_per_gpu, mfu):
    """训练墙钟时间（小时）：C / (gpus * flops_per_gpu * mfu) / 3600。"""
    # TODO
    return 0.0
'''

chi_main = '''\
def main():
    toks = sys.stdin.read().split()
    C = float(toks[0]); r = float(toks[1])
    gpus = int(toks[2]); flops = float(toks[3]); mfu = float(toks[4])
    N, D = optimal_params(C, r)
    print(f"{N:.6f}")
    print(f"{D:.6f}")
    print(f"{train_hours(C, gpus, flops, mfu):.6f}")
'''

prob(
    "a3-scaling", "chinchilla-optimal", "chinchilla.py",
    "第 1 题：Chinchilla 最优配比与训练时间",
    "Task 1: Chinchilla-Optimal Allocation and Training Time",
    "medium",
    "按 Chinchilla 的算力最优配比做规划（官方 Assignment 3 的 scaling 规划题，见[讲义 9：缩放定律一](/courses/cs336/learn/scaling-laws)）。\n\n"
    "**输入**（一行 5 个数，空白分隔）：`C r gpus flops mfu`\n\n"
    "- `C`：总算力预算（FLOPs，可能到 $10^{23}$ 量级，读成浮点数即可）；`r`：每个参数配多少 token（Chinchilla 约 20）；\n"
    "- `gpus`：GPU 数量；`flops`：单卡峰值 FLOPs/s；`mfu`：算力利用率（如 0.4）。\n\n"
    "**输出**（3 行，各保留 6 位小数）：\n\n"
    "1. 最优参数量 $N$：把 $C = 6ND$ 与 $D = rN$ 联立，解得 $N = \\sqrt{C/(6r)}$；\n"
    "2. 最优数据量 $D = rN$；\n"
    "3. 用满这笔算力需要的墙钟时间（小时）：$C / (\\text{gpus} \\cdot \\text{flops} \\cdot \\text{mfu}) / 3600$。",
    "Plan a compute-optimal training run à la Chinchilla (the scaling-planning exercise of the official Assignment 3; see [Lecture 9: Scaling Laws](/courses/cs336/learn/scaling-laws)).\n\n"
    "**Input** (5 numbers on one line, whitespace-separated): `C r gpus flops mfu`\n\n"
    "- `C`: total compute budget in FLOPs (up to the $10^{23}$ scale; parse as float); `r`: tokens per parameter (about 20 for Chinchilla);\n"
    "- `gpus`: GPU count; `flops`: peak FLOPs/s per GPU; `mfu`: model FLOPs utilization (e.g. 0.4).\n\n"
    "**Output** (3 lines, 6 decimal places each):\n\n"
    "1. optimal parameter count $N$: combine $C = 6ND$ with $D = rN$, giving $N = \\sqrt{C/(6r)}$;\n"
    "2. optimal token count $D = rN$;\n"
    "3. wall-clock time to spend the budget, in hours: $C / (\\text{gpus} \\cdot \\text{flops} \\cdot \\text{mfu}) / 3600$.",
    [
        "两条方程两个未知数：C = 6·N·D 且 D = r·N，代进去得 6r·N² = C。",
        "单位别丢：flops 是每秒，除完要再除 3600 变小时。",
        "C 很大但 Python 浮点够用（double 到 1e308）。",
    ],
    ["chinchilla", "缩放定律", "算力"],
    [{"label": "讲义 9：缩放定律一", "href": "/courses/cs336/learn/scaling-laws"},
     {"label": "Chinchilla 论文", "href": "https://arxiv.org/abs/2203.15556"}],
    chi_todo, chi_main,
    [
        ("6e20 20 1024 989e12 0.4\n", False),
        ("1.2e21 20 512 312e12 0.5\n", False),
        ("3.6e23 20 20480 989e12 0.45\n", True),
        ("5.4e18 15 64 312e12 0.35\n", True),
    ],
    checker=("float", 1e-6),
)

# ---------- A3-2 flops-calculator ----------
fl_todo = '''\
def count_params(L, d, V, h):
    """与作业 2 相同的架构：N = V*d + L*(4d^2 + 3*h*d + 2*d) + d。"""
    # TODO
    return 0


def train_flops(N, D):
    """训练总 FLOPs = 6*N*D（大整数精确算术）。"""
    # TODO
    return 0
'''

fl_main = '''\
def main():
    toks = sys.stdin.read().split()
    L, d, V, h, b, s, steps, gpus, flops, mfu = (int(toks[i]) for i in range(10))
    N = count_params(L, d, V, h)
    D = b * s * steps
    total = train_flops(N, D)
    hours = total / (gpus * flops * mfu) / 3600
    print(N)
    print(D)
    print(total)
    print(f"{hours:.6f}")
'''

prob(
    "a3-scaling", "flops-calculator", "flops.py",
    "第 2 题：训练 FLOPs 与墙钟时间计算器",
    "Task 2: Training FLOPs and Wall-Clock Calculator",
    "medium",
    "把「参数量 → 训练 FLOPs → 墙钟时间」整条链路算清楚（见[讲义 2：资源核算](/courses/cs336/learn/resource-accounting)与[讲义 9](/courses/cs336/learn/scaling-laws)）。前三行是**整数**精确比较，第四行按 $10^{-4}$ 容差。\n\n"
    "**架构**：与作业 2 第 2 题相同——$N = Vd + L(4d^2 + 3hd + 2d) + d$（嵌入与输出共享、每层 4 个注意力投影 + 3 个前馈矩阵 + 2 个 RMSNorm、末尾 1 个 RMSNorm）。\n\n"
    "**输入**（一行 10 个整数）：`L d V h b s steps gpus flops mfu_ppt`\n\n"
    "- 架构四元组 $L, d, V, h$；训练配置 $b$（批大小）、$s$（序列长度）、`steps`（优化器步数）；\n"
    "- 集群三要素：`gpus` 卡数、`flops` 单卡峰值 FLOPs/s、`mfu_ppt` 利用率（千分数，如 400 表示 40%）。\n\n"
    "**输出**（4 行）：\n\n"
    "1. 参数量 $N$；\n"
    "2. 训练 token 数 $D = b \\cdot s \\cdot \\text{steps}$；\n"
    "3. 训练总 FLOPs $6ND$（大整数）；\n"
    "4. 墙钟时间（小时）$= \\dfrac{6ND}{\\text{gpus} \\cdot \\text{flops} \\cdot \\text{mfu}} / 3600$，其中 mfu = `mfu_ppt`/1000。",
    "Compute the full chain from parameters to training FLOPs to wall-clock time (see [Lecture 2: Resource Accounting](/courses/cs336/learn/resource-accounting) and [Lecture 9](/courses/cs336/learn/scaling-laws)). The first three lines compare **exactly as integers**; the fourth uses a $10^{-4}$ tolerance.\n\n"
    "**Architecture**: same as Task 2 of Assignment 2 — $N = Vd + L(4d^2 + 3hd + 2d) + d$ (tied embedding, 4 attention projections + 3 FFN matrices + 2 RMSNorms per layer, one final RMSNorm).\n\n"
    "**Input** (10 integers on one line): `L d V h b s steps gpus flops mfu_ppt`\n\n"
    "- architecture tuple $L, d, V, h$; training configuration $b$ (batch), $s$ (sequence length), `steps` (optimizer steps);\n"
    "- cluster triple: `gpus` GPU count, `flops` peak FLOPs/s per GPU, `mfu_ppt` utilization in per-mille (400 means 40%).\n\n"
    "**Output** (4 lines):\n\n"
    "1. parameter count $N$;\n"
    "2. training tokens $D = b \\cdot s \\cdot \\text{steps}$;\n"
    "3. total training FLOPs $6ND$ (big integer);\n"
    "4. wall-clock hours $= \\dfrac{6ND}{\\text{gpus} \\cdot \\text{flops} \\cdot \\text{mfu}} / 3600$ with mfu = `mfu_ppt`/1000.",
    [
        "D 不是 s，是批量×序列×步数——一个 step 吃 b*s 个 token。",
        "6ND 用 Python 整数乘，天然支持大数，别转浮点。",
        "最后一行才转浮点：除法里 mfu_ppt 要除以 1000。",
    ],
    ["flops", "算力核算", "训练"],
    [{"label": "讲义 2：PyTorch 与资源核算", "href": "/courses/cs336/learn/resource-accounting"},
     {"label": "讲义 9：缩放定律一", "href": "/courses/cs336/learn/scaling-laws"}],
    fl_todo, fl_main,
    [
        ("32 1024 32000 2816 8 2048 20000 1024 989000000000000 400\n", False),
        ("12 512 8000 2048 4 1024 5000 8 312000000000000 350\n", False),
        ("80 4096 128000 11264 4 4096 150000 20480 989000000000000 450\n", True),
        ("24 2048 50000 5632 16 1024 3000 512 312000000000000 300\n", True),
    ],
    checker=("float", 1e-6),
)

# ---------- A3-3 loss-fit ----------
fit_todo = '''\
def ols_fit(xs, ys):
    """普通最小二乘拟合 y = a + b*x。返回 (a, b)。
    b = sum((x-x̄)(y-ȳ)) / sum((x-x̄)^2)，a = ȳ - b*x̄。"""
    # TODO
    return 0.0, 0.0
'''

fit_main = '''\
def main():
    toks = sys.stdin.read().split()
    it = iter(toks)
    m = int(next(it))
    xs, ys = [], []
    for _ in range(m):
        xs.append(float(next(it))); ys.append(float(next(it)))
    a, b = ols_fit(xs, ys)
    print(f"{a:.6f} {b:.6f}")
    k = int(next(it))
    for _ in range(k):
        x = float(next(it))
        print(f"{a + b * x:.6f}")
'''

prob(
    "a3-scaling", "loss-fit", "fit.py",
    "第 3 题：缩放定律的幂律拟合",
    "Task 3: Power-Law Fit for Scaling Laws",
    "hard",
    "缩放定律 $L(N) \\approx a + b \\cdot N^{-\\alpha}$ 取对数后就是线性回归。官方 Assignment 3 用真实训练轨迹拟合；这里给变换后的点 $(x_i, y_i)$（即 $x = \\log N$），要求手写普通最小二乘（见[讲义 9](/courses/cs336/learn/scaling-laws)与[讲义 11](/courses/cs336/learn/scaling-laws-2)）。\n\n"
    "**输入**（全部空白分隔）：\n\n"
    "- 第 1 行：`M` —— 数据点个数；\n"
    "- `M` 行：每行 `x_i y_i` 两个浮点数；\n"
    "- 下一行：`K` —— 查询点个数；\n"
    "- `K` 行：每行一个浮点数 $x_q$。\n\n"
    "**输出**（保留 6 位小数）：\n\n"
    "- 第 1 行：拟合出的 $a$ 与 $b$（空格分隔）：$b = \\dfrac{\\sum (x_i - \\bar x)(y_i - \\bar y)}{\\sum (x_i - \\bar x)^2}$，$a = \\bar y - b\\bar x$；\n"
    "- 接下来 `K` 行：按拟合直线预测的 $\\hat y = a + b x_q$。",
    "A scaling law $L(N) \\approx a + b \\cdot N^{-\\alpha}$ becomes linear regression after the log transform. The official Assignment 3 fits real training trajectories; here you implement ordinary least squares on transformed points $(x_i, y_i)$ (with $x = \\log N$) by hand (see [Lecture 9](/courses/cs336/learn/scaling-laws) and [Lecture 11](/courses/cs336/learn/scaling-laws-2)).\n\n"
    "**Input** (whitespace-separated):\n\n"
    "- Line 1: `M` — number of data points;\n"
    "- `M` lines: two floats `x_i y_i` each;\n"
    "- Next line: `K` — number of query points;\n"
    "- `K` lines: one float $x_q$ per line.\n\n"
    "**Output** (6 decimal places):\n\n"
    "- Line 1: the fitted $a$ and $b$ (space-separated): $b = \\dfrac{\\sum (x_i - \\bar x)(y_i - \\bar y)}{\\sum (x_i - \\bar x)^2}$, $a = \\bar y - b\\bar x$;\n"
    "- Then `K` lines: predictions $\\hat y = a + b x_q$ on the fitted line.",
    [
        "先算两个均值，再分别累加分子分母——一遍循环里各存一个累加器即可。",
        "分母是 x 的离差平方和；数据保证至少两个不同的 x，不会除零。",
        "预测就是 a + b*x，输出和拟合系数一样保留 6 位小数。",
    ],
    ["最小二乘", "缩放定律", "回归"],
    [{"label": "讲义 9：缩放定律一", "href": "/courses/cs336/learn/scaling-laws"},
     {"label": "讲义 11：缩放定律二", "href": "/courses/cs336/learn/scaling-laws-2"}],
    fit_todo, fit_main,
    [
        ("5\n14.2 2.31\n15.1 2.25\n16.0 2.18\n16.9 2.12\n17.8 2.05\n2\n18.5\n20.0\n", False),
        ("4\n1.0 4.0\n2.0 3.5\n3.0 2.5\n4.0 1.0\n1\n5.0\n", False),
        ("8\n10.0 2.9\n11.0 2.85\n12.0 2.7\n13.0 2.65\n14.0 2.5\n15.0 2.42\n16.0 2.3\n17.0 2.2\n3\n18.0\n20.0\n25.0\n", True),
        ("3\n0.0 1.0\n1.0 3.0\n2.0 5.0\n2\n3.0\n-1.0\n", True),
    ],
    checker=("float", 1e-6),
)

# ================================================================ 作业 4：a4-data

PACK_A4 = {
    "id": "a4-data", "item": "a4", "repo": "assignment/a4",
    "title": "作业 4：Data——去重与质量过滤",
    "intro": (
        "对应官方 Assignment 4「Data」的核心算法：精确去重、MinHash 近似去重与 Gopher 式质量过滤"
        "（官方用真实 Common Crawl 转储，站内改为小规模确定性语料，算法不变）。\n\n"
        "见[讲义 14：数据二](/courses/cs336/learn/data-2)。全部输出为**整数与索引**，按逐字节精确比较。"
    ),
}

# ---------- A4-1 exact-dedup ----------
ed_todo = '''\
def normalize(text):
    """归一化：转小写；把连续空白压成单个空格；去首尾空白。"""
    # TODO
    return ""


def dedup_indices(texts):
    """返回保留文档的下标列表（0 基，升序）与被去掉的文档数。"""
    # TODO: 相同归一化文本只留最早出现的
    return [], 0
'''

ed_main = '''\
def main():
    raw = sys.stdin.read()
    lines = raw.split("\\n")
    m = int(lines[0].strip())
    texts = [lines[1 + i] for i in range(m)]
    keep, removed = dedup_indices(texts)
    print(" ".join(str(i + 1) for i in keep))
    print(removed)
'''

prob(
    "a4-data", "exact-dedup", "dedup.py",
    "第 1 题：精确去重（规范化后完全相同）",
    "Task 1: Exact Deduplication (After Normalization)",
    "easy",
    "实现文档级精确去重（官方 Assignment 4 的 exact dedup 阶段，见[讲义 14：数据二](/courses/cs336/learn/data-2)）。\n\n"
    "**输入**：\n\n"
    "- 第 1 行：`M` —— 文档数；\n"
    "- 接下来 `M` 行：每行一个文档（可能含空格；行内不会再有换行）。\n\n"
    "**规则**：先归一化——转小写、把连续空白（空格/制表符）压成单个空格、去首尾空白；归一化后完全相同的文档算重复，**只保留最早出现的那篇**。\n\n"
    "**输出**：\n\n"
    "- 第 1 行：保留下来的文档序号（1 基，按输入顺序，空格分隔）；\n"
    "- 第 2 行：被去掉的文档数。",
    "Implement document-level exact deduplication (the exact-dedup stage of the official Assignment 4; see [Lecture 14: Data II](/courses/cs336/learn/data-2)).\n\n"
    "**Input**:\n\n"
    "- Line 1: `M` — number of documents;\n"
    "- Next `M` lines: one document per line (may contain spaces; no embedded newlines).\n\n"
    "**Rule**: normalize first — lowercase, collapse consecutive whitespace (spaces/tabs) into single spaces, strip leading/trailing whitespace; documents with identical normalized text are duplicates and **only the earliest occurrence is kept**.\n\n"
    "**Output**:\n\n"
    "- Line 1: indices of kept documents (1-based, in input order, space-separated);\n"
    "- Line 2: number of removed documents.",
    [
        "归一化一行搞定：\" \".join(text.lower().split()) 顺带把首尾空白也去了。",
        "用字典存「归一化文本 → 首次出现的下标」，遍历一遍就能判定。",
        "输出是 1 基序号；M 个全保留时第二行输出 0。",
    ],
    ["去重", "数据工程", "预处理"],
    [{"label": "讲义 14：数据二（过滤与去重）", "href": "/courses/cs336/learn/data-2"}],
    ed_todo, ed_main,
    [
        ("5\nThe quick brown fox\nthe quick   brown fox\nA second document\nTHE QUICK BROWN FOX\nanother one\n", False),
        ("3\nhello world\nhello\tworld\nHELLO  WORLD\n", False),
        ("6\na b c\nx y z\nA B C\np q r\nX Y Z\nl m n\n", True),
        ("4\ntab\there\nspaces   here\nother\nTAB\tHERE\n", True),
    ],
    checker=None,
)

# ---------- A4-2 minhash-dedup ----------
mh_todo = '''\
PRIME = 1000003


def word_ids(docs):
    """全局词表：把所有文档出现过的词排序去重，返回 {词: 0 基编号}。"""
    # TODO
    return {}


def signature(words, ids, hashers):
    """MinHash 签名：第 i 个分量为 min over words of (a_i*w + b_i) mod PRIME。
    words 是词的集合（已去重）；ids 是词表；hashers 是 [(a, b), ...]。"""
    # TODO
    return []


def similarity(sig1, sig2):
    """签名相似度：相同分量的比例。"""
    # TODO
    return 0.0


def dedup_indices(docs, hashers, tau):
    """从左到右扫描：与任一已保留文档的相似度 >= tau 的文档判为重复。
    返回 (保留下标列表, 删除数)。"""
    # TODO
    return [], 0
'''

mh_main = '''\
def main():
    raw = sys.stdin.read().split("\\n")
    ptr = 0

    def nxt():
        nonlocal ptr
        ln = raw[ptr]
        ptr += 1
        return ln

    m, k = map(int, nxt().split())
    tau = float(nxt().split()[0])
    docs = []
    for _ in range(m):
        docs.append(nxt().split())
    hashers = []
    for _ in range(k):
        a, b = map(int, nxt().split())
        hashers.append((a, b))
    keep, removed = dedup_indices(docs, hashers, tau)
    print(" ".join(str(i + 1) for i in keep))
    print(removed)
'''

prob(
    "a4-data", "minhash-dedup", "minhash.py",
    "第 2 题：MinHash 近似去重",
    "Task 2: MinHash Approximate Deduplication",
    "hard",
    "实现 MinHash 签名 + 相似度去重（官方 Assignment 4 的 fuzzy dedup 核心，见[讲义 14：数据二](/courses/cs336/learn/data-2)）。\n\n"
    "**输入**：\n\n"
    "- 第 1 行：`M K` —— 文档数、哈希函数个数；第 2 行：`tau` —— 相似度阈值（保留 2 位小数的浮点数）；\n"
    "- 接下来 `M` 行：每行一个文档（空格分隔的词）；\n"
    "- 再 `K` 行：每行 `a b` 两个整数，定义哈希 $h(w) = (a \\cdot \\text{id}(w) + b) \\bmod 1000003$。\n\n"
    "**规则**：\n\n"
    "- 词表 = 全部文档出现过的词**排序去重**后的序列，词 `id` 是它的 0 基下标；\n"
    "- 每篇文档的签名：第 $i$ 个分量 $= \\min_{w \\in \\text{doc}} (a_i \\cdot \\text{id}(w) + b_i) \\bmod P$（$P = 1000003$，文档内词先去重）；\n"
    "- 两篇文档的相似度 = 签名中相等分量的比例；**从左到右**扫描，与任一已保留文档相似度 $\\ge \\tau$ 者判为重复（删除），否则保留。\n\n"
    "**输出**：第 1 行保留文档的 1 基序号（空格分隔）；第 2 行删除数。",
    "Implement MinHash signatures and similarity-based deduplication (the core of fuzzy dedup in the official Assignment 4; see [Lecture 14: Data II](/courses/cs336/learn/data-2)).\n\n"
    "**Input**:\n\n"
    "- Line 1: `M K` — number of documents, number of hash functions; line 2: `tau` — similarity threshold (a float);\n"
    "- Next `M` lines: one document per line (space-separated words);\n"
    "- Then `K` lines: `a b` each, defining $h(w) = (a \\cdot \\text{id}(w) + b) \\bmod 1000003$.\n\n"
    "**Rules**:\n\n"
    "- The vocabulary is the sorted set of all words across documents; a word's `id` is its 0-based index;\n"
    "- A document's signature: component $i$ equals $\\min_{w \\in \\text{doc}} (a_i \\cdot \\text{id}(w) + b_i) \\bmod P$ ($P = 1000003$; deduplicate words within a document first);\n"
    "- Similarity of two documents = the fraction of equal signature components; scan **left to right**: a document whose similarity to any kept document is $\\ge \\tau$ is a duplicate (removed), otherwise it is kept.\n\n"
    "**Output**: line 1 holds the 1-based indices of kept documents (space-separated); line 2 the removal count.",
    [
        "词表必须排序去重后再编号，否则 id 不唯一。",
        "签名是「每个哈希函数对整篇文档取最小」，先循环哈希、再循环词。",
        "比较是与「所有已保留文档」比，只要撞上一个超过阈值就算重复——注意是贪心从左到右，不是传递闭包。",
    ],
    ["minhash", "近似去重", "数据工程"],
    [{"label": "讲义 14：数据二（过滤与去重）", "href": "/courses/cs336/learn/data-2"},
     {"label": "MinHash / LSH 讲义（MMDS ch.3）", "href": "http://infolab.stanford.edu/~ullman/mmds/ch3.pdf"}],
    mh_todo, mh_main,
    [
        ("4 3\n0.60\nthe cat sat on the mat\ncat dog bird fish\nthe cat sat on a mat\ncar bus train plane\n7 11\n3 5\n13 2\n", False),
        ("3 2\n0.50\napple banana cherry\napple banana durian\nkiwi lime mango\n5 1\n2 9\n", False),
        ("5 4\n0.75\nalpha beta gamma delta\nalpha beta gamma epsilon\nalpha beta zeta eta\niota kappa lambda mu\nalpha beta gamma delta\n3 7\n11 13\n17 19\n23 29\n", True),
        ("6 3\n0.40\nred green blue\nred green yellow\nred green blue cyan magenta\ncyan magenta yellow\nblack white gray\nred green blue black\n1 1\n5 3\n9 7\n", True),
    ],
    checker=None,
)

# ---------- A4-3 quality-filter ----------
qf_todo = '''\
def doc_stats(words):
    """返回 (词数, 平均词长, 纯字母词比例)。"""
    # TODO
    return 0, 0.0, 0.0


def keep_document(words, wmin, wmax, lmin, lmax, alpha):
    """按题面三条规则判定文档是否保留（边界都是闭区间 / 闭阈值）。"""
    # TODO
    return False
'''

qf_main = '''\
def main():
    head = sys.stdin.read().split("\\n")
    m, wmin, wmax = map(int, head[0].split()[:3])
    lmin, lmax, alpha = head[0].split()[3], head[0].split()[4], head[0].split()[5]
    lmin = float(lmin); lmax = float(lmax); alpha = float(alpha)
    texts = head[1:1 + m]
    keep, removed = [], 0
    for i, line in enumerate(texts):
        if keep_document(line.split(), wmin, wmax, lmin, lmax, alpha):
            keep.append(i + 1)
        else:
            removed += 1
    print(" ".join(str(i) for i in keep))
    print(removed)
'''

prob(
    "a4-data", "quality-filter", "quality.py",
    "第 3 题：Gopher 式质量过滤",
    "Task 3: Gopher-Style Quality Filtering",
    "medium",
    "实现规则式质量过滤器（官方 Assignment 4 的 quality filtering，Gopher 规则的简化版，见[讲义 14：数据二](/courses/cs336/learn/data-2)）。\n\n"
    "**输入**：\n\n"
    "- 第 1 行：`M wmin wmax lmin lmax alpha` —— `M` 篇文档与四条阈值（`lmin`、`lmax`、`alpha` 是小数）；\n"
    "- 接下来 `M` 行：每行一篇文档（空格分隔的词）。\n\n"
    "**三条规则**（全部满足才保留；边界闭区间）：\n\n"
    "1. 词数在 $[w_{\\min}, w_{\\max}]$ 内；\n"
    "2. 平均词长（所有词的字符数均值）在 $[l_{\\min}, l_{\\max}]$ 内；\n"
    "3. 纯字母词（只含英文字母，`str.isalpha` 口径）的比例 $\\ge \\alpha$。\n\n"
    "**输出**：第 1 行保留文档的 1 基序号（空格分隔）；第 2 行过滤掉的文档数。",
    "Implement rule-based quality filtering (the quality-filtering stage of the official Assignment 4 — a simplified Gopher ruleset; see [Lecture 14: Data II](/courses/cs336/learn/data-2)).\n\n"
    "**Input**:\n\n"
    "- Line 1: `M wmin wmax lmin lmax alpha` — `M` documents and four thresholds (`lmin`, `lmax`, `alpha` are decimals);\n"
    "- Next `M` lines: one document per line (space-separated words).\n\n"
    "**Three rules** (keep a document only if all hold; bounds are inclusive):\n\n"
    "1. word count within $[w_{\\min}, w_{\\max}]$;\n"
    "2. mean word length (average number of characters per word) within $[l_{\\min}, l_{\\max}]$;\n"
    "3. fraction of purely alphabetic words (English letters only, per `str.isalpha`) $\\ge \\alpha$.\n\n"
    "**Output**: line 1 holds the 1-based indices of kept documents (space-separated); line 2 the filtered count.",
    [
        "三个统计量一次循环里都算得出：词数、字符总数、纯字母词计数。",
        "注意 isalpha 对带数字/标点的词为 False（如 web-scale）。",
        "阈值判断都是闭的：恰好等于边界也算满足。",
    ],
    ["质量过滤", "数据工程", "gopher"],
    [{"label": "讲义 14：数据二（过滤与去重）", "href": "/courses/cs336/learn/data-2"},
     {"label": "讲义 13：数据一（来源与数据集）", "href": "/courses/cs336/learn/data-1"}],
    qf_todo, qf_main,
    [
        ("4 3 10 2.0 8.0 0.5\nthe cat sat on mat\nok 123 the a b\nword word word\nxy\n", False),
        ("3 2 6 1.5 5.0 0.8\nhello world\nhi there friend now\na1 b2 c3 d4\n", False),
        ("5 4 12 3.0 9.0 0.6\nthis document looks like real prose text\nshort one\nthis text has numbers 42 and symbols !\nthe quick brown fox jumps over lazy dog today\nfour words only\n", True),
        ("4 1 20 1.0 20.0 0.0\na\nab\nabc\nabcd\n", True),
    ],
    checker=None,
)

# ================================================================ 作业 5：a5-alignment

PACK_A5 = {
    "id": "a5-alignment", "item": "a5", "repo": "assignment/a5",
    "title": "作业 5：Alignment——SFT 损失、DPO 与 GRPO",
    "intro": (
        "对应官方 Assignment 5「Alignment」的核心损失函数：带提示掩码的 SFT 交叉熵、DPO 的偏好损失、"
        "GRPO 的组内优势与策略梯度损失（官方作业在 GPU 上训练真实模型，站内题把「损失与梯度数学」拆成可精确验证的数值题）。\n\n"
        "见[讲义 15：SFT 与 RLHF](/courses/cs336/learn/alignment-sft-rlhf)与[讲义 16：RLVR 与 GRPO](/courses/cs336/learn/rlvr)。"
        "浮点结果按 $10^{-4}$ 容差判题（输出 6 位小数）。"
    ),
}

# ---------- A5-1 sft-loss ----------
sft_todo = '''\
def masked_ce_loss(logits, targets, prompt_len):
    """logits: T×V；targets: 长度 T 的 token 序号。只对 t >= prompt_len 的位置求交叉熵，
    返回平均值。用数值稳定的 log-softmax。"""
    # TODO
    return 0.0
'''

sft_main = '''\
def main():
    toks = sys.stdin.read().split()
    it = iter(toks)
    T = int(next(it)); P = int(next(it)); V = int(next(it))
    logits = []
    for _ in range(T):
        logits.append([float(next(it)) for _ in range(V)])
    targets = [int(next(it)) for _ in range(T)]
    print(f"{masked_ce_loss(logits, targets, P):.6f}")
'''

prob(
    "a5-alignment", "sft-loss", "sft.py",
    "第 1 题：SFT 的提示掩码交叉熵",
    "Task 1: Prompt-Masked SFT Cross-Entropy",
    "medium",
    "实现 SFT 损失（官方 Assignment 5 的 SFT loss，见[讲义 15：SFT 与 RLHF](/courses/cs336/learn/alignment-sft-rlhf)）。\n\n"
    "**输入**（全部空白分隔）：\n\n"
    "- `T P V` —— 序列长度、提示长度（损失只算 $t \\ge P$ 的位置）、词表大小；\n"
    "- `T` 行：每行 `V` 个浮点数，各位置的 logits；\n"
    "- 最后 `T` 个整数：每个位置的目标 token 序号（$0 \\le y_t < V$）。\n\n"
    "**输出**（保留 6 位小数）：对**回答部分**求平均的交叉熵\n\n"
    "$$\\mathcal{L} = \\frac{1}{T-P}\\sum_{t=P}^{T-1}\\left(\\log\\sum_v e^{z_{t,v}} - z_{t,y_t}\\right)$$\n\n"
    "**要求**：log-sum-exp 用数值稳定写法（先减最大值）。",
    "Implement the SFT loss (the SFT loss of the official Assignment 5; see [Lecture 15: SFT and RLHF](/courses/cs336/learn/alignment-sft-rlhf)).\n\n"
    "**Input** (whitespace-separated):\n\n"
    "- `T P V` — sequence length, prompt length (loss only over $t \\ge P$), vocab size;\n"
    "- `T` rows: `V` floats each, the logits per position;\n"
    "- finally `T` integers: the target token id per position ($0 \\le y_t < V$).\n\n"
    "**Output** (6 decimal places): the average cross-entropy over the **response** tokens\n\n"
    "$$\\mathcal{L} = \\frac{1}{T-P}\\sum_{t=P}^{T-1}\\left(\\log\\sum_v e^{z_{t,v}} - z_{t,y_t}\\right)$$\n\n"
    "**Requirement**: compute the log-sum-exp in the numerically stable way (subtract the max first).",
    [
        "log-sum-exp：lse(z) = max(z) + log(sum(exp(z - max(z)))，一行就能写完。",
        "每个位置只算两个数：lse 与目标 logit 之差；从 P 到 T-1 累加再除 (T-P)。",
        "别对提示位置求损失——那是这题的全部考点。",
    ],
    ["sft", "交叉熵", "微调"],
    [{"label": "讲义 15：SFT 与 RLHF", "href": "/courses/cs336/learn/alignment-sft-rlhf"}],
    sft_todo, sft_main,
    [
        ("4 2 3\n0.2 0.5 0.1\n1.0 0.2 0.3\n0.1 0.2 0.9\n0.4 0.1 0.5\n0 1 2 1\n", False),
        ("3 0 2\n1.0 0.0\n0.0 1.0\n0.5 0.5\n0 1 1\n", False),
        ("5 3 4\n0.1 0.2 0.3 0.4\n0.2 0.1 0.5 0.2\n0.3 0.3 0.3 0.1\n1.5 0.2 0.1 0.2\n0.1 1.2 0.1 0.6\n0 1 2 3 2\n", True),
        ("6 2 5\n0.0 0.1 0.2 0.3 0.4\n0.4 0.3 0.2 0.1 0.0\n0.5 0.5 0.5 0.5 0.5\n1.2 0.3 0.9 0.1 0.5\n0.2 0.8 0.1 1.5 0.3\n0.7 0.2 2.0 0.1 0.9\n0 0 1 2 3 4\n", True),
    ],
    checker=("float", 1e-6),
)

# ---------- A5-2 dpo-loss ----------
dpo_todo = '''\
def dpo_loss(pol_c, ref_c, pol_r, ref_r, beta):
    """DPO：-log sigmoid(beta * ((pol_c - ref_c) - (pol_r - ref_r)))。"""
    # TODO
    return 0.0
'''

dpo_main = '''\
def main():
    toks = sys.stdin.read().split()
    it = iter(toks)
    n = int(next(it)); beta = float(next(it))
    losses = []
    for _ in range(n):
        pc, rc, pr, rr = (float(next(it)) for _ in range(4))
        losses.append(dpo_loss(pc, rc, pr, rr, beta))
    for v in losses:
        print(f"{v:.6f}")
    print(f"{sum(losses) / len(losses):.6f}")
'''

prob(
    "a5-alignment", "dpo-loss", "dpo.py",
    "第 2 题：DPO 偏好损失",
    "Task 2: DPO Preference Loss",
    "medium",
    "实现 DPO 损失（官方 Assignment 5 可选部分的安全对齐方法，见[讲义 15：SFT 与 RLHF](/courses/cs336/learn/alignment-sft-rlhf)）。\n\n"
    "**输入**（全部空白分隔）：\n\n"
    "- 第 1 行：`N beta` —— 偏好对数与 $\\beta$；\n"
    "- 接下来 `N` 行：每行 4 个浮点数 `pol_c ref_c pol_r ref_r` —— 当前策略对选中回答的 log 概率、参考策略对选中回答的 log 概率、当前策略对被拒回答的 log 概率、参考策略对被拒回答的 log 概率。\n\n"
    "**输出**（保留 6 位小数）：\n\n"
    "- 前 `N` 行：每对的损失 $-\\log\\sigma\\!\\left(\\beta\\left[(\\text{pol}_c - \\text{ref}_c) - (\\text{pol}_r - \\text{ref}_r)\\right]\\right)$；\n"
    "- 最后一行：`N` 对的平均损失。",
    "Implement the DPO loss (the optional safety-alignment method of the official Assignment 5; see [Lecture 15: SFT and RLHF](/courses/cs336/learn/alignment-sft-rlhf)).\n\n"
    "**Input** (whitespace-separated):\n\n"
    "- Line 1: `N beta` — number of preference pairs and $\\beta$;\n"
    "- Next `N` lines: 4 floats each, `pol_c ref_c pol_r ref_r` — the policy log-probability of the chosen completion, the reference log-probability of the chosen completion, the policy log-probability of the rejected completion, the reference log-probability of the rejected completion.\n\n"
    "**Output** (6 decimal places):\n\n"
    "- First `N` lines: the loss per pair, $-\\log\\sigma\\!\\left(\\beta\\left[(\\text{pol}_c - \\text{ref}_c) - (\\text{pol}_r - \\text{ref}_r)\\right]\\right)$;\n"
    "- Last line: the mean loss over the `N` pairs.",
    [
        "先把 (pol_c − ref_c) − (pol_r − ref_r) 算出来，再乘 beta、过 sigmoid、取负 log。",
        "log σ(x) 有稳定等价式：−log(1+e^(−x))；x 很大时它趋近 0，不会溢出。",
        "平均损失就是对 N 个损失求均值，最后一行输出。",
    ],
    ["dpo", "偏好优化", "对齐"],
    [{"label": "讲义 15：SFT 与 RLHF", "href": "/courses/cs336/learn/alignment-sft-rlhf"},
     {"label": "DPO 论文", "href": "https://arxiv.org/abs/2305.18290"}],
    dpo_todo, dpo_main,
    [
        ("3 0.1\n-1.2 -1.1 -2.0 -1.8\n-0.5 -0.6 -0.9 -0.7\n-1.0 -1.0 -1.0 -1.0\n", False),
        ("2 0.5\n-2.0 -2.5 -3.0 -2.0\n-1.0 -1.2 -0.8 -1.5\n", False),
        ("4 0.3\n-1.5 -1.4 -1.6 -1.7\n-0.2 -0.1 -0.3 -0.25\n-2.2 -2.0 -2.1 -2.15\n-0.8 -0.85 -0.75 -0.7\n", True),
        ("1 2.0\n-1.0 -3.0 -4.0 -1.5\n", True),
    ],
    checker=("float", 1e-6),
)

# ---------- A5-3 grpo-advantage ----------
grpo_todo = '''\
def group_advantages(rewards):
    """组内归一化优势：(r - mean) / std；std < 1e-8 时全为 0。"""
    # TODO
    return []


def policy_gradient_loss(advantages, logprobs):
    """REINFORCE 损失：-mean(advantage * logprob)。"""
    # TODO
    return 0.0
'''

grpo_main = '''\
def main():
    toks = sys.stdin.read().split()
    it = iter(toks)
    G = int(next(it)); K = int(next(it))
    rewards = []
    for _ in range(G):
        rewards.append([float(next(it)) for _ in range(K)])
    logprobs = []
    for _ in range(G):
        logprobs.append([float(next(it)) for _ in range(K)])
    advs = []
    for r in rewards:
        advs.extend(group_advantages(r))
    lps = []
    for lp in logprobs:
        lps.extend(lp)
    for i in range(G):
        print(" ".join(f"{v:.6f}" for v in advs[i * K:(i + 1) * K]))
    print(f"{policy_gradient_loss(advs, lps):.6f}")
'''

prob(
    "a5-alignment", "grpo-advantage", "grpo.py",
    "第 3 题：GRPO 组内优势与策略梯度损失",
    "Task 3: GRPO Group Advantages and Policy-Gradient Loss",
    "medium",
    "实现 GRPO 的优势计算与最简单的策略梯度损失（官方 Assignment 5 的 RL 部分，见[讲义 16：RLVR 与 GRPO](/courses/cs336/learn/rlvr)）。\n\n"
    "**输入**（全部空白分隔）：\n\n"
    "- 第 1 行：`G K` —— 组数与每组采样数；\n"
    "- `G` 行：每行 `K` 个浮点数——该组的奖励；\n"
    "- 再 `G` 行：每行 `K` 个浮点数——各采样的 log 概率。\n\n"
    "**输出**（保留 6 位小数）：\n\n"
    "- 前 `G` 行：每组的优势 $A = \\dfrac{r - \\bar r}{\\mathrm{std}(r)}$（总体标准差，除以 $K$；若 $\\mathrm{std} < 10^{-8}$，全组优势为 0）；\n"
    "- 最后一行：损失 $-\\dfrac{1}{GK}\\sum_i A_i \\cdot \\log p_i$。",
    "Implement GRPO's advantage computation and the simplest policy-gradient loss (the RL part of the official Assignment 5; see [Lecture 16: RLVR and GRPO](/courses/cs336/learn/rlvr)).\n\n"
    "**Input** (whitespace-separated):\n\n"
    "- Line 1: `G K` — number of groups and samples per group;\n"
    "- `G` rows: `K` floats each — the rewards of that group;\n"
    "- another `G` rows: `K` floats each — the log-probabilities of the samples.\n\n"
    "**Output** (6 decimal places):\n\n"
    "- First `G` lines: per-group advantages $A = \\dfrac{r - \\bar r}{\\mathrm{std}(r)}$ (population standard deviation, dividing by $K$; if $\\mathrm{std} < 10^{-8}$, all advantages of the group are 0);\n"
    "- Last line: the loss $-\\dfrac{1}{GK}\\sum_i A_i \\cdot \\log p_i$.",
    [
        "一组一组归一化：均值和标准差都在组内算（除以 K，不是 K-1）。",
        "全 1 或全 0 的奖励组 std=0，优势全 0——这是刻意设计的除零保护。",
        "损失把所有 (A, logp) 摊平后求均值，注意负号。",
    ],
    ["grpo", "强化学习", "对齐"],
    [{"label": "讲义 16：RLVR 与 GRPO", "href": "/courses/cs336/learn/rlvr"},
     {"label": "DeepSeekMath（GRPO 出处）", "href": "https://arxiv.org/abs/2402.03300"}],
    grpo_todo, grpo_main,
    [
        ("2 4\n1 1 0 0\n0 0 1 1\n-1.2 -1.1 -1.3 -1.0\n-0.5 -0.4 -0.6 -0.3\n", False),
        ("1 8\n1 1 0 0 0 0 0 0\n-0.5 -0.6 -0.7 -0.8 -0.9 -1.0 -1.1 -1.2\n", False),
        ("3 3\n0 1 0\n1 1 1\n0 0 1\n-1.0 -0.9 -1.1\n-2.0 -2.1 -1.9\n-0.3 -0.4 -0.2\n", True),
        ("2 5\n1 0 1 0 1\n2 2 2 2 2\n-1.5 -1.4 -1.6 -1.3 -1.7\n-1.0 -1.1 -0.9 -1.2 -1.05\n", True),
    ],
    checker=("float", 1e-6),
)

# ================================================================ 写出

PACKS = [PACK_A1, PACK_A2, PACK_A3, PACK_A4, PACK_A5]


def build_pack(pack, only_pid=None):
    problems = [p for p in PROBLEMS if p["pack"] == pack["id"]]
    if only_pid:
        problems = [p for p in problems if p["id"] == only_pid]
    prob_jsons = []
    for p in problems:
        # 计算期望输出（参考解实跑 + 三次确定性自检）
        cases_full = []
        for inp, hidden in p["cases"]:
            out = run_py(p["solution"], inp)
            cases_full.append({"input": inp, "output": out, "hidden": hidden})
        # 骨架必须失败：拿第一个公开用例喂骨架，要求非零退出或输出与期望不同
        skel_out = None
        skel_fail = False
        try:
            skel_out = run_py(p["skeleton"], p["cases"][0][0], tries=1)
        except Exception:
            skel_fail = True
        if not skel_fail:
            expect = run_py(p["solution"], p["cases"][0][0], tries=1)
            if skel_out is not None and skel_out.strip() == expect.strip():
                raise RuntimeError(f"{p['id']}：骨架在第一个用例上的输出与参考解相同，骨架不可能判 WA——请检查 TODO 深度")
        # 题面双语结构对齐：粗体小节数量一致
        zh_secs = [ln for ln in p["stmt"].split("\n") if ln.startswith("**")]
        en_secs = [ln for ln in p["stmt_en"].split("\n") if ln.startswith("**")]
        if len(zh_secs) != len(en_secs):
            raise RuntimeError(f"{p['id']}：题面小节数不一致 zh={len(zh_secs)} en={len(en_secs)}")

        prob_json = {
            "format": "hiana-problem@1",
            "id": p["id"],
            "title": p["title"],
            "titleEn": p["titleEn"],
            "kind": p["kind"],
            "languages": ["python"],
            "difficulty": p["difficulty"],
            "statement": p["stmt"],
            "statementEn": p["stmt_en"],
            "editable": [p["file"]],
            "focus": {"file": p["file"]},
            "tests": {
                "kind": "io",
                "cases": [
                    {"input": c["input"], "output": c["output"] if not c["hidden"] else "", "hidden": c["hidden"]}
                    for c in cases_full
                ],
                "compare": "exact",
                **({"checker": {"kind": "float", "epsilon": p["checker"][1]}} if p["checker"] else {}),
            },
            "timeMs": p["time_ms"],
            "memoryMb": 256,
            "knowledge": [
                {"label": k["label"], **({"href": k["href"]} if k["href"].startswith("/") else {})}
                for k in p["know"]
            ],
            "hints": p["hints"],
            "tags": p["tags"],
        }
        prob_jsons.append((p, prob_json, cases_full))

    if only_pid:
        return

    # ---- 写公开作业包 ----
    pub_dir = PUB / pack["id"]
    files_dir = pub_dir / "files"
    files_dir.mkdir(parents=True, exist_ok=True)
    for p, _, _ in prob_jsons:
        (files_dir / p["file"]).write_text(p["skeleton"], encoding="utf-8")
    assignment = {
        "format": "hiana-assignment@1",
        "course": "cs336",
        "id": pack["id"],
        "title": pack["title"],
        "semester": "sp26",
        "language": "zh",
        "source": f"https://github.com/stanford-cs336/assignment{pack['id'][1]}",
        "license": "题目改编自 Stanford CS336 官方作业（stanford-cs336，MIT 许可）；站内判题改造（纯 Python、数据规模裁剪）海纳协会。仅供本校师生内部非商业学习交流使用。",
        "item": pack["item"],
        "repoDir": pack["repo"],
        "intro": pack["intro"],
        "problems": [pj for _, pj, _ in prob_jsons],
    }
    (pub_dir / "assignment.json").write_text(json.dumps(assignment, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")

    # ---- 写参考解（.staging，绝不进公开仓库） ----
    # ---- 写判题数据（.local/judge-data，隐藏用例全文） ----
    JDATA.mkdir(parents=True, exist_ok=True)
    for p, _, cases_full in prob_jsons:
        flat = f"cs336__{pack['id']}__{p['id']}"
        data = {"id": f"cs336/{pack['id']}/{p['id']}", "tests": {
            "kind": "io",
            "cases": [{"input": c["input"], "output": c["output"], "hidden": c["hidden"]} for c in cases_full],
            "compare": "exact",
            **({"checker": {"kind": "float", "epsilon": p["checker"][1]}} if p["checker"] else {}),
        }}
        (JDATA / f"{flat}.json").write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")

    n_pub = sum(1 for _, _, cs in prob_jsons for c in cs if not c["hidden"])
    n_hidden = sum(1 for _, _, cs in prob_jsons for c in cs if c["hidden"])
    print(f"✓ {pack['id']}：{len(prob_jsons)} 题 / 公开 {n_pub} + 隐藏 {n_hidden} 用例；判题数据已写出（参考解读自 .staging）")


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    selected = [p for p in PACKS if p["id"] in args] or PACKS
    for pack in selected:
        build_pack(pack)
    print(f"共 {len(PROBLEMS)} 道题")


if __name__ == "__main__":
    main()
