#!/usr/bin/env python3
"""CS231n 讲义双语化管线：官方英文原文（<id>.en.md）→ 中文（<id>.md），或反向。

引擎移植自 scripts/courses/cs61c/translate.py（同一套分块规则，才能和
src/client/bilingual.ts 的 splitMdBlocks 逐段对齐）：
- 分块：代码块、独立公式、注释原样保留；文本块调便宜模型
  （deepseek-v4.1-flash，OpenAI-compatible API，key 在 .dev.vars）翻译；
  行内代码 / 公式 / 链接目标 / HTML 标签用 ⟦Tn⟧ 占位符保护，译文必须原样保留。
- 免责声明：英文页带英文声明（fetch_notes.py 生成），中文页由本脚本加中文声明。
- check：代码/公式锚点逐字一致、标题层级序列一致、逐锚点段文本块数一致、
  占位符无残留、$ 配对完整、漏译检测（中英两个方向都查）。

用法（仓库根目录）：
    python3 scripts/courses/cs231n/translate.py en2zh classification   # 英→中一篇
    python3 scripts/courses/cs231n/translate.py all [id ...]           # 全部英→中（4 线程）
    python3 scripts/courses/cs231n/translate.py zh2en guide            # 中→英一篇（自编页）
    python3 scripts/courses/cs231n/translate.py check                   # 全部 .md/.en.md 对齐校验
"""

import json
import os
import re
import sys
import threading
import time
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "../../.."))
OUT = os.path.join(ROOT, "content/courses/cs231")

MODEL = "deepseek-v4.1-flash"
API = os.environ.get("TRANSLATE_API_BASE", "https://api.openai.com/v1").rstrip("/") + "/chat/completions"
WORKERS = 4

# 机器可翻的官方笔记页（fetch_notes.py 产出的英文原文）
NOTE_IDS = [
    "python-numpy", "classification", "linear-classify", "optimization-1", "optimization-2",
    "neural-networks-1", "neural-networks-2", "neural-networks-3", "case-study",
    "convolutional-networks", "transfer-learning", "rnn", "attention", "transformers",
    "understanding-cnn", "adversary-attacks", "generative-models",
]
# 自编页（中文为准 → 英文对照）
SELF_IDS = ["guide", "detection-segmentation"]

ZH_DISCLAIMER = (
    "> 本页上半部分为英文原文、下半部分为中文翻译，或按你的语言设置只显示其一。"
    "英文原文来自斯坦福 CS231n 官方课程讲义（cs231n.github.io，课程组维护；作者 Andrej Karpathy、"
    "Justin Johnson、李飞飞等），由抓取脚本自官方仓库原样获取、未作改写；"
    "中文翻译由海纳协会借助机器翻译批量完成、经抽查修订，技术名词、代码与公式和原文逐段对应，"
    "如有出入以英文原文为准。网站与讲义 © 斯坦福 CS231n 课程组，MIT 许可；"
    "原文见 cs231n.github.io，本条目链接里有对应入口。"
    "本翻译是非官方译文，版权归原作者所有，仅供本校师生内部非商业学习交流使用，不得对外转载。\n"
)
EN_DISCLAIMER = (
    "> This page carries the original English text of the official Stanford CS231n course notes "
    "(cs231n.github.io, maintained by the CS231n teaching staff; notes by Andrej Karpathy, "
    "Justin Johnson, Fei-Fei Li and others), fetched verbatim from the course repository. "
    "The site and notes are MIT-licensed (© 2015 Andrej Karpathy). A Simplified Chinese "
    "translation (machine-assisted, produced by the HINA Association and spot-checked) is "
    "available via the language toggle or shown paragraph-by-paragraph below the English; "
    "if the two disagree, the English original prevails. The translation is unofficial and "
    "for internal, non-commercial study use of this association only.\n"
)

# ---------------------------------------------------------------- 分块（移植 bilingual.ts）

FENCE_RE = re.compile(r"^ {0,3}(`{3,}|~{3,})")
HEADING_RE = re.compile(r"^ {0,3}(#{1,6})\s+")
HR_RE = re.compile(r"^ {0,3}(?:[-*_]\s*){3,}$")
LIST_RE = re.compile(r"^ {0,3}(?:[-*+]|\d+[.)])\s+")
TABLE_RE = re.compile(r"^ {0,3}\|.*\|")


def split_blocks(md):
    """和 src/client/bilingual.ts 的 splitMdBlocks 行为一致：返回 [(kind, text), ...]。"""
    lines = md.replace("\r\n", "\n").replace("\r", "\n").split("\n")
    blocks = []
    i, n = 0, len(lines)
    while i < n:
        line = lines[i]
        if not line.strip():
            i += 1
            continue
        fence = FENCE_RE.match(line)
        if fence:
            ch, ln = fence.group(1)[0], len(fence.group(1))
            close = re.compile(r"^ {0,3}%s{%d,}[ \t]*$" % (re.escape(ch), ln))
            buf = [line]
            i += 1
            while i < n:
                buf.append(lines[i])
                if close.match(lines[i]):
                    i += 1
                    break
                i += 1
            blocks.append(("code", "\n".join(buf)))
            continue
        if re.match(r"^ {0,3}\$\$", line):
            buf = [line]
            single = re.match(r"^ {0,3}\$\$[\s\S]+\$\$[ \t]*$", line) and len(line.strip()) > 2
            i += 1
            if not single:
                while i < n:
                    buf.append(lines[i])
                    if re.search(r"\$\$[ \t]*$", lines[i]):
                        i += 1
                        break
                    i += 1
            blocks.append(("math", "\n".join(buf)))
            continue
        if re.match(r"^ {0,3}\\\[\s*$", line):
            buf = [line]
            i += 1
            while i < n:
                buf.append(lines[i])
                if re.search(r"\\\][ \t]*$", lines[i]):
                    i += 1
                    break
                i += 1
            blocks.append(("math", "\n".join(buf)))
            continue
        if re.match(r"^ {0,3}<details\b", line, re.I):
            buf = [line]
            i += 1
            if "</details>" not in line.lower():
                while i < n:
                    buf.append(lines[i])
                    if "</details>" in lines[i].lower():
                        i += 1
                        break
                    i += 1
            blocks.append(("details", "\n".join(buf)))
            continue
        h = HEADING_RE.match(line)
        if h:
            blocks.append(("heading", line))
            i += 1
            continue
        if HR_RE.match(line):
            blocks.append(("hr", line))
            i += 1
            continue
        if re.match(r"^ {0,3}>", line):
            buf = [line]
            i += 1
            while i < n and lines[i].strip() and (re.match(r"^ {0,3}>", lines[i]) or not HEADING_RE.match(lines[i])):
                if not re.match(r"^ {0,3}>", lines[i]) and (FENCE_RE.match(lines[i]) or HR_RE.match(lines[i])):
                    break
                buf.append(lines[i])
                i += 1
            blocks.append(("quote", "\n".join(buf)))
            continue
        if TABLE_RE.match(line) and i + 1 < n and re.match(r"^ {0,3}\|?[\s:-]+\|", lines[i + 1]):
            buf = [line]
            i += 1
            while i < n and lines[i].strip() and "|" in lines[i]:
                buf.append(lines[i])
                i += 1
            blocks.append(("table", "\n".join(buf)))
            continue
        if LIST_RE.match(line):
            buf = [line]
            i += 1
            while i < n:
                cur = lines[i]
                if not cur.strip():
                    if i + 1 < n and (LIST_RE.match(lines[i + 1]) or re.match(r"^ {2,}|\t", lines[i + 1])):
                        buf.append(cur)
                        i += 1
                        continue
                    break
                if FENCE_RE.match(cur) or HEADING_RE.match(cur) or HR_RE.match(cur):
                    break
                buf.append(cur)
                i += 1
            blocks.append(("list", "\n".join(buf)))
            continue
        buf = [line]
        i += 1
        while i < n:
            cur = lines[i]
            if not cur.strip():
                break
            if (
                FENCE_RE.match(cur)
                or HEADING_RE.match(cur)
                or HR_RE.match(cur)
                or re.match(r"^ {0,3}>", cur)
                or re.match(r"^ {0,3}\$\$", cur)
                or re.match(r"^ {0,3}\\\[\s*$", cur)
                or re.match(r"^ {0,3}<details\b", cur, re.I)
                or LIST_RE.match(cur)
                or (TABLE_RE.match(cur) and i + 1 < n and re.match(r"^ {0,3}\|?[\s:-]+\|", lines[i + 1]))
            ):
                break
            buf.append(cur)
            i += 1
        blocks.append(("paragraph", "\n".join(buf)))
    return blocks


def rejoin(blocks):
    return "\n\n".join(b[1] for b in blocks)


# ---------------------------------------------------------------- 占位符保护

CJK_RE = re.compile(r"[\u4e00-\u9fff\u3000-\u303f\uff00-\uffef]")


def cjk_ratio(s):
    cjk = len(CJK_RE.findall(s))
    letters = len(re.findall(r"[A-Za-z]", s))
    return cjk / (cjk + letters) if (cjk + letters) else 0.0


class Prot:
    """把行内代码 / 公式 / 链接目标 / HTML 标签 / 围栏代码换成 ⟦Tn⟧，译文再还原。"""

    PATTERNS = [
        re.compile(r"```[\s\S]*?```", re.M),
        re.compile(r"(?<!`)(`+)(?!`)(?:(?!\1).)+?\1", re.S),
        re.compile(r"\$\$[^$\n]+?\$\$"),
        re.compile(r"(?<![\w$])\$(?!\s)(?!\d)[^$\n]+?\$(?![\w$])"),
        re.compile(r"\\\[[\s\S]*?\\\]"),
        re.compile(r"\\\([\s\S]*?\\\)"),
        re.compile(r"</?[A-Za-z][^>\n]*>"),
        re.compile(r"\((?:https?|/|#)[^)\s]*\)"),
        re.compile(r"<https?://[^>\s]+>"),
    ]

    def __init__(self, text):
        self.slots = []
        swapped = text
        for pat in self.PATTERNS:
            swapped = pat.sub(self._grab, swapped)
        self.masked = swapped

    def _grab(self, m):
        self.slots.append(m.group(0))
        return "⟦T%d⟧" % (len(self.slots) - 1)

    def restore(self, s):
        s = re.sub(r"[［[]\s*T\s*(\d+)\s*[］\]]⟧?", r"⟦T\1⟧", s)
        s = re.sub(r"⟦\s*T\s*(\d+)\s*⟧", r"⟦T\1⟧", s)

        def put(m):
            k = int(m.group(1))
            return self.slots[k] if 0 <= k < len(self.slots) else m.group(0)

        return re.sub(r"⟦T(\d+)⟧", put, s)


# ---------------------------------------------------------------- 调便宜模型

_ZH_SYS = """You are a professional technical translator for the Stanford CS231n (Deep Learning for Computer Vision) course notes, translating English into Simplified Chinese. Rules, in order of priority:

1. Faithful, complete translation. Never add, drop, merge or reorder content. Translate prose into natural Simplified Chinese; keep the same paragraph and list structure.
2. Copy EXACTLY, character for character, never translate or reformat: ⟦T…⟧ placeholders (protected inline code / math / URLs / HTML tags), code, formulas, hexadecimal or numeric literals, image URLs.
3. Preserve all Markdown structure: leading # of headings, list markers (- * 1.), bold/italic **…** *…*, quote marker >, table pipes | with the same number of cells per row, blank lines between items. Keep in-page anchor links like [text](#anchor) with the same anchor id (the visible text may be translated).
4. Keep widely-used English terms in English where that is natural: CS231n, CIFAR-10, ImageNet, SVM, Softmax, SGD, ReLU, CNN, RNN, LSTM, GAN, VAE, Batch Normalization / BatchNorm, dropout, softmax, kNN, PCA, SVM, HOG, SIFT, AlexNet, VGG, GoogLeNet, ResNet, ViT, BERT, GPT, PyTorch, TensorFlow, NumPy, SciPy, matplotlib, Jupyter, Colab, GPU, CPU, JPEG, PNG, RGB, HSV, HoG, SIFT, R-CNN, Fast R-CNN, Faster R-CNN, YOLO, DETR, FCN, U-Net, GAN, PixelRNN, PixelCNN, ELBO, KL divergence (translate as KL 散度), Transformer, attention (translate as 注意力 when it is the mechanism, keep "Attention" in titles like Attention is All You Need).
5. Terminology (be consistent): image classification 图像分类, dataset 数据集, feature 特征, label 标签, pixel 像素, hyperparameter 超参数, training set 训练集, validation set 验证集, test set 测试集, train/validation/test accuracy 训练/验证/测试准确率, overfitting 过拟合, underfitting 欠拟合, regularization 正则化, loss function 损失函数, objective function 目标函数, gradient 梯度, gradient descent 梯度下降, stochastic gradient descent 随机梯度下降, batch 批, mini-batch 小批量, backpropagation 反向传播, forward pass 前向传播, computational graph 计算图, chain rule 链式法则, derivative 导数, partial derivative 偏导数, learning rate 学习率, weight 权重, bias 偏置, parameter 参数, neuron 神经元, activation function 激活函数, hidden layer 隐藏层, fully-connected layer 全连接层, neural network 神经网络, deep learning 深度学习, computer vision 计算机视觉, convolution 卷积, convolutional layer 卷积层, pooling 池化, max pooling 最大池化, padding 填充, stride 步长, receptive field 感受野, feature map 特征图, weight decay 权重衰减, data augmentation 数据增强, fine-tune 微调, transfer learning 迁移学习, pretrained model 预训练模型, embedding 嵌入, encoder 编码器, decoder 解码器, sequence 序列, token 词元, attention 注意力, self-attention 自注意力, multi-head 多头, autoregressive 自回归, generative model 生成模型, sampling 采样, likelihood 似然, prior 先验, posterior 后验, latent variable 隐变量, interpolation 插值, sampling 采样, dimensionality reduction 降维.
6. Chinese sentences use full-width punctuation（，。；：、（）《》）；punctuation inside code, math and placeholders stays half-width.
7. Output ONLY the translated text. No explanations, no surrounding code fences."""

_EN_SYS = """You are a professional technical translator translating Simplified-Chinese course-page notes into professional English for Stanford CS231n course materials. Rules:
1. Faithful, complete translation into natural technical English; never add, drop, merge or reorder content.
2. Copy ⟦T…⟧ placeholders, code, math, URLs and numbers EXACTLY.
3. Preserve all Markdown structure (headings #, lists, quotes >, tables, bold/italic, blank lines).
4. Chinese labels map to English labels: **注：**→**Note:**, **提示：**→**Tip:**, **注意：**→**Warning:**, **重要：**→**Important:**, **另见：**→**See also:**. Other Chinese text translates to English.
5. Use standard deep-learning / computer-vision terminology (convolution, pooling, backpropagation, …).
6. Output ONLY the translated text. No explanations, no code fences around the answer."""


def _api_key():
    envf = os.path.expanduser(".dev.vars")
    for line in open(envf, encoding="utf8"):
        if line.startswith("TRANSLATE_API_KEY="):
            return line.strip().split("=", 1)[1]
    raise SystemExit("找不到 OpenAI-compatible API 的 key")


KEY = _api_key()


def chat(sys_prompt, user, max_tokens, temperature=0.1, tries=5):
    body = json.dumps(
        {"model": MODEL, "messages": [{"role": "system", "content": sys_prompt}, {"role": "user", "content": user}],
         "max_tokens": max_tokens, "temperature": temperature}
    ).encode()
    last = None
    for attempt in range(tries):
        try:
            req = urllib.request.Request(API, data=body, headers={"Content-Type": "application/json", "Authorization": "Bearer " + KEY})
            with urllib.request.urlopen(req, timeout=240) as r:
                data = json.load(r)
            return data["choices"][0]["message"]["content"]
        except Exception as e:  # noqa: BLE001
            last = e
            time.sleep(min(60, 3 * 2 ** attempt))
    raise last if last else RuntimeError("API 调用失败")


def parse_json_blocks(content, n):
    s = content.strip()
    if s.startswith("```"):
        s = re.sub(r"^```[a-zA-Z]*\n", "", s)
        s = re.sub(r"\n```\s*$", "", s)
    try:
        obj = json.loads(s)
    except json.JSONDecodeError:
        a, b = s.find("{"), s.rfind("}")
        if a < 0 or b <= a:
            raise
        obj = json.loads(s[a:b + 1])
    items = obj["blocks"] if isinstance(obj, dict) else obj
    out = {}
    for it in items:
        out[int(it["i"])] = str(it["t"])
    if len(out) < n:
        raise ValueError("缺块：%d/%d" % (len(out), n))
    return out


def translate_masked_batch(masked_texts, direction):
    sys_prompt = _ZH_SYS if direction == "zh" else _EN_SYS
    payload = {"blocks": [{"i": k, "t": t} for k, t in enumerate(masked_texts)]}
    user = json.dumps(payload, ensure_ascii=False)
    chars = sum(len(t) for t in masked_texts)
    max_tokens = min(16000, 2000 + int(chars * 2))
    raw = chat(sys_prompt, "Translate each of the following blocks into " + ("Simplified Chinese" if direction == "zh" else "English")
               + ". Return ONLY JSON of the same shape: " + user, max_tokens)
    return parse_json_blocks(raw, len(masked_texts))


def translate_one(text, direction):
    sys_prompt = _ZH_SYS if direction == "zh" else _EN_SYS
    max_tokens = min(16000, 1500 + int(len(text) * 2))
    raw = chat(sys_prompt, "Translate the following single block into " + ("Simplified Chinese" if direction == "zh" else "English")
              + ". Output ONLY the translation itself.\n\n" + text, max_tokens, tries=3)
    s = raw.strip()
    if s.startswith("```"):
        s = re.sub(r"^```[a-zA-Z]*\n?", "", s)
        s = re.sub(r"\n?```\s*$", "", s)
    return s


# ---------------------------------------------------------------- 单文件流程

def translate_body(body, direction, log):
    """整页正文 → 翻译后的正文（块结构、块顺序保持）。"""
    flat = []  # (kind, text, prot 或 None)
    for kind, text in split_blocks(body):
        prot = None
        if kind in ("code", "math", "hr") or text.lstrip().startswith("<!--"):
            prot = None
        elif direction == "zh":
            if cjk_ratio(text) <= 0.5:
                prot = Prot(text)
        else:
            if cjk_ratio(text) >= 0.05:
                prot = Prot(text)
        flat.append((kind, text, prot))

    got = {}
    batch = []
    est = 0

    def flush():
        nonlocal batch, est
        if not batch:
            return
        todo = [(k, flat[k][2].masked) for k in batch if flat[k][2] is not None]
        res = {}
        if todo:
            try:
                r = translate_masked_batch([m for _, m in todo], direction)
                for pos, (k, _) in enumerate(todo):
                    res[k] = r[pos]
            except Exception as e:  # noqa: BLE001
                log("  批量失败，退到逐块：%s" % e)
                for k, m in todo:
                    for attempt in range(3):
                        try:
                            res[k] = translate_one(m, direction)
                            break
                        except Exception as e2:  # noqa: BLE001
                            if attempt == 2:
                                raise
                            log("  块重试 %d：%s" % (attempt, e2))
        for k in batch:
            kind, text, prot = flat[k]
            if prot is None:
                got[k] = text
            else:
                got[k] = prot.restore(res[k])
        batch = []
        est = 0

    for k, (kind, text, prot) in enumerate(flat):
        batch.append(k)
        if prot is not None:
            est += len(text)
        if est > 4200 or len(batch) >= 8:
            flush()
    flush()
    return rejoin([(flat[k][0], got[k]) for k in range(len(flat))])


def strip_disclaimer(path, needle):
    """去掉页首免责声明块，返回 (正文, 是否剥掉)。"""
    src = open(path, encoding="utf8").read()
    blocks = split_blocks(src)
    if blocks and blocks[0][0] == "quote" and needle in blocks[0][1]:
        return rejoin(blocks[1:]), True
    return src, False


def en2zh(pid, log=print):
    """<id>.en.md（英文原文 + 英文声明）→ <id>.md（中文声明 + 中文正文）。"""
    en_path = os.path.join(OUT, pid + ".en.md")
    body, _ = strip_disclaimer(en_path, "cs231n.github.io")
    log("[%s] 翻译正文 → 中文 …" % pid)
    zh_body = translate_body(body, "zh", log)
    open(os.path.join(OUT, pid + ".md"), "w", encoding="utf8").write(ZH_DISCLAIMER + "\n" + zh_body)
    ok, problems = check_pair(pid)
    log("[%s] 对齐校验：%s %s" % (pid, "通过" if ok else "失败", "" if ok else problems))
    return ok


def zh2en(pid, log=print):
    """<id>.md（自编页，中文为准，含来源声明）→ <id>.en.md（整页英文对照）。"""
    src = open(os.path.join(OUT, pid + ".md"), encoding="utf8").read()
    log("[%s] 中文 → 英文 …" % pid)
    en_body = translate_body(src, "en", log)
    open(os.path.join(OUT, pid + ".en.md"), "w", encoding="utf8").write(en_body)
    ok, problems = check_pair(pid)
    log("[%s] 对齐校验：%s %s" % (pid, "通过" if ok else "失败", "" if ok else problems))
    return ok


def untranslatable(text):
    """纯嵌入（HTML 图/iframe/svg）或纯公式（\\(、$$、\\begin{…}）块：没有可译散文，
    中文侧必须与英文原块逐字一致，不能送翻译。"""
    s = re.sub(r"^(?:\s|>)+", "", text)  # 引用块去掉行首 > 再判断
    if s.startswith(("<div", "<svg", "<iframe", "<img", "<canvas", "<video", "<audio")):
        return True
    if s.startswith(("\\(", "$$", "\\begin")) or "\\begin{" in s[:200]:
        return True
    return False


def fix_missed(pid, log=print):
    """修复「漏译块」：中英两侧锚点/标题/块数都一致、但中文侧仍有整块没翻时，
    对这些块单独重译（逐块、强调翻清 HTML 图注等嵌在标记里的文字）。"""
    zh_path = os.path.join(OUT, pid + ".md")
    en_path = os.path.join(OUT, pid + ".en.md")
    if not os.path.exists(zh_path) or not os.path.exists(en_path):
        return True
    ok, problems = check_pair(pid)
    if ok or any("锚点不一致" in p or "标题序列" in p or "文本块数" in p for p in problems):
        log("[%s] %s" % (pid, "已通过" if ok else "结构不一致，需整篇重译"))
        return ok
    zh_blocks = split_blocks(open(zh_path, encoding="utf8").read())
    en_blocks = split_blocks(open(en_path, encoding="utf8").read())
    if len(zh_blocks) != len(en_blocks):
        log("[%s] 块数不同，跳过" % pid)
        return False
    fixed = 0
    for i, ((zk, zt), (ek, et)) in enumerate(zip(zh_blocks, en_blocks)):
        if zk != "paragraph" or zk != ek:
            continue
        if len(zt) <= 120 or cjk_ratio(zt) >= 0.02:
            continue
        if untranslatable(zt):
            # 纯嵌入/纯公式块：不送翻译，中文侧必须与英文逐字一致，被改了就直接还原
            if zt.strip() != et.strip():
                zh_blocks[i] = (zk, et)
                fixed += 1
                log("  还原被改动的嵌入/公式块 #%d" % i)
            continue
        # 这一块中文侧仍是英文：单独重译英文侧
        prot = Prot(et)
        new = prot.restore(translate_one(prot.masked, "zh"))
        zh_blocks[i] = (zk, new)
        fixed += 1
    if fixed:
        open(zh_path, "w", encoding="utf8").write(rejoin(zh_blocks))
        log("[%s] 重译 %d 个漏译块" % (pid, fixed))
    ok, problems = check_pair(pid)
    log("[%s] 复查：%s %s" % (pid, "通过" if ok else "失败", "" if ok else problems))
    return ok


# ---------------------------------------------------------------- 对齐校验

def check_pair(pid):
    """返回 (ok, 问题列表)。锚点块逐字一致、标题层级一致、每个锚点段文本块数一致。"""
    problems = []
    zh_path = os.path.join(OUT, pid + ".md")
    en_path = os.path.join(OUT, pid + ".en.md")
    if not os.path.exists(zh_path) or not os.path.exists(en_path):
        return False, ["缺 %s 或 %s" % (zh_path, en_path)]
    zh = open(zh_path, encoding="utf8").read()
    en = open(en_path, encoding="utf8").read()
    zb = split_blocks(zh)
    eb = split_blocks(en)
    za = [t for k, t in zb if k in ("code", "math")]
    ea = [t for k, t in eb if k in ("code", "math")]
    if [x.strip() for x in za] != [x.strip() for x in ea]:
        problems.append("代码/公式锚点不一致：%d vs %d" % (len(za), len(ea)))
    zh_h = [len(HEADING_RE.match(t).group(1)) for k, t in zb if k == "heading"]
    en_h = [len(HEADING_RE.match(t).group(1)) for k, t in eb if k == "heading"]
    if zh_h != en_h:
        problems.append("标题序列不一致：%d vs %d" % (len(zh_h), len(en_h)))

    def spans(bl):
        seg, cur = [], []
        for k, t in bl:
            if k in ("code", "math"):
                seg.append(cur)
                cur = []
            else:
                cur.append(k)
        seg.append(cur)
        return seg

    for i, (s1, s2) in enumerate(zip(spans(zb), spans(eb))):
        if len(s1) != len(s2):
            problems.append("第 %d 段文本块数 %d vs %d" % (i, len(s1), len(s2)))
            break
    for name, txt in (("zh", zh), ("en", en)):
        if "⟦T" in txt:
            problems.append(name + " 残留占位符")
        if txt.count("$") % 2:
            problems.append(name + " 行内 $ 配对破坏")
    for k, t in [(k, t) for k, t in split_blocks(re.sub(r"<!--[\s\S]*?-->", "", zh))]:
        if k in ("paragraph", "quote") and not t.lstrip().startswith("<!--") and cjk_ratio(t) < 0.02 and len(t) > 120:
            if untranslatable(t):
                # 纯嵌入/纯公式块：没有可译散文，要求与英文侧逐字一致
                if t.strip() not in en:
                    problems.append("zh 嵌入/公式块被改动：" + t[:60].replace("\n", " "))
                    break
                continue
            problems.append("zh 疑似漏译块：" + t[:60].replace("\n", " "))
            break
    for k, t in [(k, t) for k, t in split_blocks(re.sub(r"<!--[\s\S]*?-->", "", en))]:
        if k in ("paragraph", "quote") and not t.lstrip().startswith("<!--") and cjk_ratio(t) > 0.15 and len(t) > 120:
            problems.append("en 疑似漏译块（残留中文）：" + t[:60].replace("\n", " "))
            break
    return (not problems), problems


# ---------------------------------------------------------------- CLI


def main():
    cmd = sys.argv[1] if len(sys.argv) > 1 else "check"
    if cmd == "en2zh":
        ok = en2zh(sys.argv[2])
        sys.exit(0 if ok else 1)
    elif cmd == "zh2en":
        ok = zh2en(sys.argv[2])
        sys.exit(0 if ok else 1)
    elif cmd == "fix":
        ids = sys.argv[2:] or NOTE_IDS
        bad = []
        for pid in ids:
            try:
                ok = fix_missed(pid, log=lambda m: print(m, flush=True))
            except Exception as e:  # noqa: BLE001
                ok = False
                print("[%s] fix 失败：%s" % (pid, e), flush=True)
            if not ok:
                bad.append(pid)
        print("fix 完成，仍失败：%s" % (bad or "无"))
        sys.exit(1 if bad else 0)
    elif cmd == "all":
        ids = sys.argv[2:] or NOTE_IDS
        results = {}
        lock = threading.Lock()
        idx = iter(range(len(ids)))

        def worker():
            while True:
                try:
                    k = next(idx)
                except StopIteration:
                    return
                pid = ids[k]
                try:
                    ok = en2zh(pid, log=lambda m: print(m, flush=True))
                except Exception as e:  # noqa: BLE001
                    ok = False
                    print("[%s] 失败：%s" % (pid, e), flush=True)
                with lock:
                    results[pid] = ok

        ts = [threading.Thread(target=worker) for _ in range(WORKERS)]
        [t.start() for t in ts]
        [t.join() for t in ts]
        bad = [p for p, v in results.items() if not v]
        print("\n完成 %d/%d，失败：%s" % (len(results) - len(bad), len(results), bad or "无"))
        sys.exit(1 if bad else 0)
    elif cmd == "check":
        import glob
        bad = 0
        pairs = sorted(glob.glob(os.path.join(OUT, "*.en.md")))
        for f in pairs:
            pid = os.path.basename(f)[:-6]
            if pid in ("guide", "detection-segmentation") and not os.path.exists(os.path.join(OUT, pid + ".md")):
                continue
            ok, problems = check_pair(pid)
            if not ok:
                bad += 1
                print("[%s] 问题：%s" % (pid, "; ".join(problems)))
        print("检查 %d 对，问题 %d" % (len(pairs), bad))
        sys.exit(1 if bad else 0)
    else:
        print(__doc__)


if __name__ == "__main__":
    main()
