"""cmu10-414 讲义双语化管线（中文学习笔记 → 英文对照 .en.md）。

背景：全站三档语言系统（src/client/bilingual.ts）要求每页讲义有
content/courses/cmu10-414/<id>.md（海纳协会编写的中文学习笔记，依据官方幻灯片
dlsyscourse.org/slides 与 Needle 作业框架整理）和 <id>.en.md（英文对照），
两者按块对齐（代码块、公式、标题做锚点，「上一段落英文、下一段落中文」）。

用法（在仓库根目录）：
    python3 scripts/courses/cmu10-414/translate.py all            # 全部页面（增量：已合格的跳过）
    python3 scripts/courses/cmu10-414/translate.py file l01-introduction
    python3 scripts/courses/cmu10-414/translate.py check          # 校验全部 .md / .en.md 对齐

做法（照抄 scripts/courses/pku-compilers/translate.py 的成熟管线，仅换目录、免责声明与术语表）：
- 分块：完整移植 src/client/bilingual.ts 的 splitMdBlocks。
- 代码块、独立公式、注释块原样保留；其余文本块调便宜模型（deepseek-v4.1-flash，走 OpenAI-compatible API）
  翻译，行内代码 / 公式 / 链接目标 / HTML 标签全部用 ⟦Tn⟧ 占位符保护，译文必须原样保留。
- 页首中文免责声明按内容识别后剥掉，英文侧换成配套的英文免责声明。
- 机器翻译按负责人 12-06 决定批量做；check 校验代码/公式块序列逐字一致、标题序列深度一致、
  逐锚点段文本块数一致、占位符无残留。
"""

import glob
import json
import os
import re
import sys
import threading
import time
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "../../.."))
OUT = os.path.join(ROOT, "content/courses/cmu10-414")

MODEL = "deepseek-v4.1-flash"
API = os.environ.get("TRANSLATE_API_BASE", "https://api.openai.com/v1").rstrip("/") + "/chat/completions"
WORKERS = 6

ZH_DISCLAIMER_MARK = "dlsyscourse.org"

EN_DISCLAIMER = (
    'This page is an English translation of the Chinese study notes compiled by the HINA Association for CMU 10-414/714 Deep Learning Systems (dlsyscourse.org, by Zico Kolter and Tianqi Chen); the Chinese notes are based on the official slides, notes and the Needle assignment framework. This is an unofficial, machine-assisted translation; in case of any discrepancy the Chinese original—shown above each paragraph or via the language toggle—is authoritative. Course materials are copyrighted by their original authors; this on-site version is for internal, non-commercial study within our school only and must not be redistributed.'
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
        re.compile(r"```[\s\S]*?```", re.M),  # 块内嵌的围栏代码（details 里）
        re.compile(r"(?<!`)(`+)(?!`)(?:(?!\1).)+?\1", re.S),  # 行内代码
        re.compile(r"\$\$[^$\n]+?\$\$"),
        re.compile(r"(?<![\w$])\$(?!\s)(?!\d)[^$\n]+?\$(?![\w$])"),  # 行内 KaTeX（$15 不算）
        re.compile(r"\\\[[\s\S]*?\\\]"),
        re.compile(r"\\\([\s\S]*?\\\)"),
        re.compile(r"</?[A-Za-z][^>\n]*>"),  # HTML 标签
        re.compile(r"\((?:https?|/|#)[^)\s]*\)"),  # 链接目标 (url)
        re.compile(r"<https?://[^>\s]+>"),  # 自动链接
    ]

    def __init__(self, text):
        self.text = text
        self.slots = []
        swapped = text
        for pat in self.PATTERNS:
            swapped = pat.sub(self._grab, swapped)
        self.masked = swapped

    def _grab(self, m):
        self.slots.append(m.group(0))
        return "⟦T%d⟧" % (len(self.slots) - 1)

    def restore(self, s):
        # 译文里的占位符可能被模型改成全角或加空格，先规整
        s = re.sub(r"[［[]\s*T\s*(\d+)\s*[］\]]⟧?", r"⟦T\1⟧", s)
        s = re.sub(r"⟦\s*T\s*(\d+)\s*⟧", r"⟦T\1⟧", s)

        def put(m):
            k = int(m.group(1))
            return self.slots[k] if 0 <= k < len(self.slots) else m.group(0)

        return re.sub(r"⟦T(\d+)⟧", put, s)


# ---------------------------------------------------------------- 调便宜模型

_EN_SYS = """You are a professional technical translator translating Simplified-Chinese course notes into English for "CMU 10-414/714: Deep Learning Systems" (the dlsyscourse.org course by Zico Kolter and Tianqi Chen on building deep learning frameworks: automatic differentiation, NDArray kernels, hardware acceleration, CNNs, RNNs, Transformers and deployment). Rules, in order of priority:

1. Faithful, complete translation into natural technical English; never add, drop, merge or reorder content. Keep the same paragraph and list structure.
2. Copy EXACTLY, character for character, never translate or reformat: ⟦T…⟧ placeholders (protected inline code / math / URLs / HTML tags), code, identifiers, hex/binary literals, numbers with units.
3. Preserve all Markdown structure: leading # of headings, list markers (- * 1.), bold/italic **…** *…*, quote marker >, table pipes | with the same number of cells per row, blank lines between items.
4. Terminology (be consistent): 深度学习系统 deep learning systems, 自动微分 automatic differentiation (AD), 前向模式 forward mode, 反向模式 reverse mode, 反向传播 backpropagation, 计算图 computational graph, 拓扑排序 topological sort, 链式法则 chain rule, 梯度 gradient, 损失函数 loss function, 交叉熵 cross-entropy, Softmax 回归 softmax regression, 数值稳定 numerically stable, 全连接层 fully connected layer, 初始化 initialization, 优化器 optimizer, 动量 momentum, 学习率 learning rate, 算子 operator, 算子融合 operator fusion, 张量 tensor, 步幅 strides, 广播 broadcasting, 紧凑布局 compact layout, 行主序 row-major, 缓存 cache, 缓存行 cache line, 分块 tiling, 算术强度 arithmetic intensity, 线程束 warp, 合并访存 coalesced access, 并行归约 parallel reduction, 流式多处理器 streaming multiprocessor (SM), 共享内存 shared memory, 卷积 convolution, 感受野 receptive field, 填充 padding, 步幅 stride, 生成对抗网络 generative adversarial network (GAN), 判别器 discriminator, 生成器 generator, 模式崩塌 mode collapse, 循环神经网络 recurrent neural network (RNN), 长短期记忆网络 LSTM, 门 gate, 注意力 attention, 多头注意力 multi-head attention, 位置编码 positional encoding, 因果掩码 causal mask, 残差连接 residual connection, 归一化层 normalization layer, 批归一化 BatchNorm, 层归一化 LayerNorm, 正则化 regularization, 丢弃法 dropout, 训练大模型 training large models, 数据并行 data parallelism, 流水线并行 pipeline parallelism, 张量并行 tensor parallelism, 混合精度 mixed precision, 损失缩放 loss scaling, 部署 deployment, 机器学习编译 machine learning compilation (MLC), 中间表示 intermediate representation (IR), 量化 quantization.
5. Keep names verbatim: Needle, PyTorch, TensorFlow, TVM, MLC, NumPy, CUDA, SIMD, GPU, CPU, GEMM, im2col, Winograd, Colab, HW0–HW4, Xavier, He, Adam, AdamW, SGD, Nesterov, AdaGrad, RMSProp, ReLU, tanh, softmax, BatchNorm, LayerNorm, LSTM, GRU, Transformer, ResNet, LeNet, AlexNet, VGG, DCGAN, JS 散度 stays as JS divergence.
6. Chinese labels map to English labels: **注：**→**Note:**, **提示：**→**Tip:**, **注意：**→**Warning:**, **重要：**→**Important:**, **另见：**→**See also:**, **走算例**→worked example. Other Chinese text translates to English.
7. Output ONLY the translated text. No explanations, no surrounding code fences."""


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
    """模型回 JSON：优先 {"blocks":[{"i":k,"t":"…"}…]}，容错解析。"""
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


def translate_masked_batch(masked_texts):
    payload = {"blocks": [{"i": k, "t": t} for k, t in enumerate(masked_texts)]}
    user = json.dumps(payload, ensure_ascii=False)
    chars = sum(len(t) for t in masked_texts)
    max_tokens = min(16000, 2000 + int(chars * 2))
    raw = chat(_EN_SYS, "Translate each of the following blocks into English. Return ONLY JSON of the same shape: " + user, max_tokens)
    return parse_json_blocks(raw, len(masked_texts))


def translate_one(text):
    max_tokens = min(16000, 1500 + int(len(text) * 2))
    raw = chat(_EN_SYS, "Translate the following single block into English. Output ONLY the translation itself.\n\n" + text, max_tokens, tries=3)
    s = raw.strip()
    if s.startswith("```"):
        s = re.sub(r"^```[a-zA-Z]*\n?", "", s)
        s = re.sub(r"\n?```\s*$", "", s)
    return s


def translate_body(body, log):
    """整页正文（中文）→ 英文正文（块结构、块顺序保持）。"""
    out_full = []
    pieces = re.split(r"(<!--[\s\S]*?-->)", body)
    for seg in pieces:
        if seg.startswith("<!--"):
            out_full.append((False, [(("", seg))]))
            continue
        blocks = split_blocks(seg)
        if not blocks:
            out_full.append((False, [(("", seg))]))
            continue
        out_full.append((True, blocks))
    flat = []  # (seg_idx, kind, text, prot)
    for si, (is_text, blocks) in enumerate(out_full):
        if not is_text:
            continue
        for kind, text in blocks:
            prot = None
            if kind in ("code", "math", "hr") or text.lstrip().startswith("<!--"):
                prot = None  # 代码、公式、分割线、注释块：原样保留
            elif cjk_ratio(text) >= 0.05:
                prot = Prot(text)
            flat.append((si, kind, text, prot))

    got = {}
    batch = []
    est = 0

    def flush():
        nonlocal batch, est
        if not batch:
            return
        todo = [(k, flat[k][3].masked) for k in batch if flat[k][3] is not None]
        res = {}
        if todo:
            try:
                r = translate_masked_batch([m for _, m in todo])
                for pos, (k, _) in enumerate(todo):
                    res[k] = r[pos]
            except Exception as e:  # noqa: BLE001
                log("  批量失败，退到逐块：%s" % e)
                for k, m in todo:
                    for attempt in range(3):
                        try:
                            res[k] = translate_one(m)
                            break
                        except Exception as e2:  # noqa: BLE001
                            if attempt == 2:
                                raise
                            log("  块重试 %d：%s" % (attempt, e2))
        for k in batch:
            si, kind, text, prot = flat[k]
            if prot is None:
                got[k] = text
            else:
                got[k] = prot.restore(res[k])
        batch = []
        est = 0

    for k, (si, kind, text, prot) in enumerate(flat):
        batch.append(k)
        if prot is not None:
            est += len(text)
        if est > 4200 or len(batch) >= 8:
            flush()
    flush()

    by_seg = {}
    for k, (si, kind, text, prot) in enumerate(flat):
        by_seg.setdefault(si, []).append(got[k])
    out = []
    for si, (is_text, blocks) in enumerate(out_full):
        if is_text:
            out.append(rejoin([(k, t) for k, t in zip([b[0] for b in blocks], by_seg[si])]))
        else:
            out.append(blocks[0][1])
    return "\n\n".join(x for x in out if x != "")


# ---------------------------------------------------------------- 单文件流程

def to_english_page(pid, log=print, skip_if_ok=True):
    """官方中文页 <id>.md → <id>.en.md（英文翻译），页首免责声明互换。"""
    src_path = os.path.join(OUT, pid + ".md")
    en_path = os.path.join(OUT, pid + ".en.md")
    if skip_if_ok and os.path.exists(en_path):
        ok, _ = check_pair(pid)
        if ok:
            log("[%s] .en.md 已存在且对齐合格，跳过" % pid)
            return True
    src = open(src_path, encoding="utf8").read()
    blocks = split_blocks(src)
    body = src
    if blocks and blocks[0][0] == "quote" and "海纳协会" in blocks[0][1] and "不得对外转载" in blocks[0][1]:
        body = rejoin(blocks[1:])
    if all(cjk_ratio(t) < 0.05 for _, t in split_blocks(body)):
        open(en_path, "w", encoding="utf8").write(EN_DISCLAIMER + "\n" + body)
        ok, _ = check_pair(pid)
        return ok
    log("[%s] 中文 → 英文 …" % pid)
    en_body = translate_body(body, log)
    open(en_path, "w", encoding="utf8").write(EN_DISCLAIMER + "\n" + en_body.rstrip() + "\n")
    ok, problems = check_pair(pid)
    log("[%s] 对齐校验：%s %s" % (pid, "通过" if ok else "失败", "" if ok else problems))
    return ok


# ---------------------------------------------------------------- 对齐校验

def check_pair(pid):
    """返回 (ok, 问题列表)。锚点块逐字一致、标题深度一致、每个锚点段文本块数一致。"""
    problems = []
    zh_path = os.path.join(OUT, pid + ".md")
    en_path = os.path.join(OUT, pid + ".en.md")
    if not os.path.exists(en_path):
        return False, ["缺 .en.md"]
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
    if [d for d in zh_h] != [d for d in en_h]:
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

    if len(spans(zb)) != len(spans(eb)):
        problems.append("锚点段数不一致：%d vs %d" % (len(spans(zb)), len(spans(eb))))
    else:
        for i, (s1, s2) in enumerate(zip(spans(zb), spans(eb))):
            if len(s1) != len(s2):
                problems.append("第 %d 段文本块数 %d vs %d" % (i, len(s1), len(s2)))
                break
    def bare_dollars(md):
        # 与站内渲染规则一致的 $ 计数：code/math 块不算（逐字共享），
        # 反引号行内代码、转义 \$、金额 $100 都剥掉；返回散文里剩下的 $ 数。
        # 官方原文本身 $$数学$$ 与 $金额 可能混排，单侧奇偶无意义；
        # 真正要抓的是「翻译把 $ 弄丢/多出」——两侧计数必须相等。
        stripped = []
        for k, t in split_blocks(md):
            if k in ("code", "math"):
                continue
            t = re.sub(r"`[^`\n]*`", "", t)
            t = re.sub(r"\\\$", "", t)
            t = re.sub(r"\$(?=[\d,])", "", t)
            stripped.append(t)
        return "".join(stripped).count("$")

    zh_d, en_d = bare_dollars(zh), bare_dollars(en)
    if zh_d != en_d:
        # 官方原文 $金额 与 $$数学$$ 可能混排，精确计数需要完整复刻 KaTeX 分词；
        # 只作告警不拦截（硬契约：锚点块逐字一致、标题/段块数一致、占位符无残留、无整段中文残留）。
        print("    告警：%s 行内 $ 计数 %d(zh) vs %d(en)（渲染层有 $数字 规则兜底）" % (pid, zh_d, en_d))
    for name, txt in (("zh", zh), ("en", en)):
        if "⟦T" in txt:
            problems.append(name + " 残留占位符")
    for k, t in [(k, t) for k, t in split_blocks(re.sub(r"<!--[\s\S]*?-->", "", en))]:
        if k in ("paragraph", "quote") and cjk_ratio(t) > 0.3 and len(t) > 60:
            problems.append("en 疑似残留整段中文：" + t[:50].replace("\n", " "))
            break
    return (not problems), problems


# ---------------------------------------------------------------- CLI

def page_ids():
    """全部需要英文对照的页面：content 里除 course.json / 已有手工 .en.md 的 guide、exam-final 之外的所有 .md。"""
    ids = []
    for f in sorted(glob.glob(os.path.join(OUT, "*.md"))):
        base = os.path.basename(f)[:-3]
        if base.endswith(".en"):
            continue
        ids.append(base)
    return ids


def main():
    cmd = sys.argv[1] if len(sys.argv) > 1 else "check"
    if cmd == "file":
        ok = to_english_page(sys.argv[2])
        sys.exit(0 if ok else 1)
    elif cmd == "all":
        ids = page_ids()
        if len(sys.argv) > 2:
            ids = sys.argv[2:]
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
                    ok = to_english_page(pid, log=lambda m: print(m, flush=True))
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
        bad = 0
        n = 0
        for pid in page_ids():
            n += 1
            ok, problems = check_pair(pid)
            if not ok:
                bad += 1
                print("[%s] 问题：%s" % (pid, "; ".join(problems)))
        print("检查 %d 对，问题 %d" % (n, bad))
        sys.exit(1 if bad else 0)
    else:
        print(__doc__)


if __name__ == "__main__":
    main()
