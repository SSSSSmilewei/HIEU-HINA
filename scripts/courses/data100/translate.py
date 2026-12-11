"""data100 讲义双语化管线（官方英文原文 .en.md → 中文翻译 .md）。

背景：全站三档语言系统（src/client/bilingual.ts）要求每页讲义有
content/courses/data100/<id>.md（中文）和 <id>.en.md（官方英文原文，build.py 从
ds100.org/course-notes 源仓库生成），两者按块对齐（代码块、公式、标题做锚点，
「上一段落英文、下一段落中文」）。

用法（在仓库根目录）：
    python3 scripts/courses/cs161/translate.py all           # 全部页面（增量：已合格的跳过）
    python3 scripts/courses/cs161/translate.py file sec-x86
    python3 scripts/courses/cs161/translate.py check         # 校验全部 .md / .en.md 对齐

做法（照抄 scripts/courses/cs61c/translate.py 的成熟管线，方向为英文→中文）：
- 分块：完整移植 src/client/bilingual.ts 的 splitMdBlocks。
- 代码块、独立公式、注释块、脚标记号原样保留；其余文本块调便宜模型
  （deepseek-v4.1-flash，走 OpenAI-compatible API）翻译，行内代码 / 公式 / 链接目标 /
  HTML 标签 / 脚注引用全部用 ⟦Tn⟧ 占位符保护，译文必须原样保留。
- 页首英文免责声明按内容识别后剥掉，中文侧换成配套的中文免责声明。
- check 校验代码/公式块序列逐字一致、标题序列深度一致、逐锚点段文本块数一致、
  占位符无残留、中文页无整段漏译。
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
OUT = os.path.join(ROOT, "content/courses/data100")

MODEL = "grok-chat-fast"  # 便宜快模型；deepseek-v4.1-flash 通道与 glm-4.7-flash（思考型、max_tokens 不够吐正文）2026-12-11 实测不可用
API = os.environ.get("TRANSLATE_API_BASE", "https://api.openai.com/v1").rstrip("/") + "/chat/completions"
WORKERS = 6

EN_DISCLAIMER_MARK = "ds100.org/course-notes"

ZH_DISCLAIMER = (
    "> 本页上半部分为英文原文、下半部分为中文翻译，或按你的语言设置只显示其一。英文原文来自 "
    "UC Berkeley Data 100 官方课程笔记（ds100.org/course-notes，© UC Berkeley Data 100 课程组，"
    "CC BY-NC-ND 4.0 署名—非商业性使用—禁止演绎），由生成脚本自官方源仓库汇编，未作改写："
    "markdown 单元照抄、代码单元进代码围栏、文本输出附在代码后、纯图片输出未收录；"
    "中文翻译由海纳协会借助机器翻译批量完成、经抽查修订，是非官方译文，如有出入以英文原文为准。"
    "本站内容仅供本校师生内部非商业学习交流使用，不得对外转载。\n"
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


# MyST 转换残留：build.py 从官方 notebook 生成的 admonition 标记行（note/tip/dropdown/image…）。
# 标记行本身没有可译散文；整块是否可译看剥掉标记行、围栏代码、指令行后剩下的散文量。
DIRECTIVE_LINE_RE = re.compile(r"(?i)^\s*(?:`?\s*>?\s*)?(?:\*\*(?:dropdown|image|note|tip|hint|caution|warning|admonition|attention|figure|disclaimer)\b|:[\w-]+:|!\[[^\]]*\]\()")
FENCE_LINE_RE = re.compile(r"^ {0,3}(`{3,}|~{3,})")
# 这些块整块都是代码 / 公式 / 链接元数据：原样保留，不送模型
UNTRANS_HEAD_RE = re.compile(r"^\s*`?\s*>?\s*(?::open:|\\begin\{|`?\s*\[[^\]]*\]:\s*\S)")
CODE_START_RE = re.compile(r"^\s*(?:import\s|from\s|def\s|class\s|with\s|for\s|while\s|return\b|if\b|elif\b|else\b|print\(|[A-Za-z_][\w.]*\s*=?=|@|CASE\b|SELECT\b|FROM\b|WHERE\b|GROUP\b|ORDER\b|WHEN\b|THEN\b|END\b|NULL\b)")
PROSE_RUN_RE = re.compile(r"(?i)(?:[a-z]{2,}[ ]){4}[a-z]{2,}")
CODE_PUNCT = set("=()[]{}:,'\"_.<>|/\\+-*#%@$&^!?~`")


def prose_of(text):
    """块里可译散文：剥掉围栏代码（含 > 前缀的引用内代码）、公式行（$$ / \\begin 开头）、
    指令行 / admonition 标记行后剩下的部分。"""
    out, in_fence, in_math = [], False, False
    for line in text.split("\n"):
        bare = re.sub(r"^>\s?", "", line)
        if in_math:
            if re.search(r"(?:\$\$|\\end\{[a-z*]+\})\s*$", bare):
                in_math = False
            continue
        if FENCE_LINE_RE.match(bare):
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        if re.match(r"^\s*\$\$", bare):
            # 单行 $$…$$ 只跳这一行；跨行公式要等到 $$ 结束行
            if not (re.search(r"\$\$\s*$", bare) and bare.strip() != "$$"):
                in_math = True
            continue
        if re.match(r"^\s*\\begin\{", bare):
            if not re.search(r"\\end\{[a-z*]+\}\s*$", bare):
                in_math = True
            continue
        if DIRECTIVE_LINE_RE.match(line):
            continue
        out.append(line)
    return "\n".join(out)


def python_ish(text):
    """整块能被 Python 编译 → 就是代码。"""
    try:
        compile(text, "<block>", "exec")
        return True
    except (SyntaxError, ValueError):
        return False


def punct_ratio(line):
    s = line.strip()
    letters = sum(ch.isalpha() for ch in s)
    punct = sum(ch in CODE_PUNCT for ch in s)
    return (punct / letters) if letters else (1.0 if punct else 0.0)


def is_untranslatable(text):
    """:open: 代码单元、裸 \begin 公式、链接定义、纯 Python/SQL 代码块：原样保留，不送模型。"""
    if UNTRANS_HEAD_RE.match(text.lstrip().split("\n", 1)[0]):
        return True
    if python_ish(text):
        return True
    if "$" not in text and "\\" not in text and not PROSE_RUN_RE.search(text):
        # 没有公式、没有散文长串：缩进续行或代码起始行占多数即视为代码
        lines = [l for l in text.split("\n") if l.strip()]
        if lines:
            indented = sum(1 for l in lines if re.match(r"^(?: {4,}|\t)", l))
            codey = sum(1 for l in lines if CODE_START_RE.match(l) or re.match(r"^(?: {4,}|\t)", l) or punct_ratio(l) >= 0.4)
            if indented / len(lines) >= 0.6 or codey / len(lines) >= 0.6:
                return True
    return len(re.findall(r"[A-Za-z]", prose_of(text))) < 8


class Prot:
    """把行内代码 / 公式 / 链接目标 / HTML 标签 / 脚注引用换成 ⟦Tn⟧，译文再还原。"""

    PATTERNS = [
        re.compile(r"```[\s\S]*?```", re.M),  # 块内嵌的围栏代码（details 里）
        # 行内代码不再换占位符：反引号可见、译后逐字校验（⟦T⟧ 混在代码旁易诱发模型改写）
        re.compile(r"\[\^\d+\]"),  # 脚注引用（[^1]）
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

_ZH_SYS = """You are a professional technical translator for UC Berkeley Data 100 (data science) course notes, translating English into Simplified Chinese. Rules, in order of priority:

1. Faithful, complete translation. Never add, drop, merge or reorder content. Translate prose into natural Simplified Chinese; keep the same paragraph and list structure.
2. Copy EXACTLY, character for character, never translate or reformat: ⟦T…⟧ placeholders (protected math / URLs / HTML tags / footnote markers), and every backtick-quoted inline-code fragment (e.g. `DataFrame`)—keep the same fragments, same count, same spelling.
3. Preserve all Markdown structure: leading # of headings, list markers (- * 1.), bold/italic **…** *…*, quote marker >, table pipes | with the same number of cells per row, blank lines between items.
4. Keep these in English (do not translate): pandas, DataFrame, Series, loc, iloc, groupby, merge, pivot_table, numpy, matplotlib, seaborn, plotly, sklearn, SQL, SELECT, FROM, WHERE, GROUP BY, HAVING, ORDER BY, LIMIT, JOIN, LEFT JOIN, INNER JOIN, NULL, IS NULL, regex, LOESS, bootstrap, sigmoid, logistic, one-hot, K-means, PCA, SVD, ROC, AUC, TPR, FPR, TP, FP, FN, TN, CSV, JSON, DataFrame 的方法名和列名（如 df.loc, groupby(...).agg(...)）。
5. Terminology (be consistent): data science lifecycle 数据科学生命周期, data cleaning 数据清洗, exploratory data analysis (EDA) 探索性数据分析, data wrangling 数据整理, sampling 抽样, sample 样本, sampling frame 抽样框, bias 偏差, variance 方差, estimator 估计量, random variable 随机变量, distribution 分布, expected value 期望, standard deviation 标准差, normal distribution 正态分布, central limit theorem 中心极限定理, confidence interval 置信区间, hypothesis test 假设检验, feature 特征, feature engineering 特征工程, model 模型, loss function 损失函数, mean squared error (MSE) 均方误差, mean absolute error (MAE) 平均绝对误差, least squares 最小二乘, ordinary least squares (OLS) 普通最小二乘, simple linear regression 简单线性回归, multiple regression 多元回归, design matrix 设计矩阵, intercept 截距, slope 斜率, coefficient 系数, residual 残差, gradient descent 梯度下降, learning rate 学习率, cross-validation 交叉验证, training set 训练集, validation set 验证集, test set 测试集, overfitting 过拟合, underfitting 欠拟合, regularization 正则化, ridge regression 岭回归, Lasso Lasso 回归, hyperparameter 超参数, classification 分类, regression 回归, logistic regression 逻辑回归, decision boundary 决策边界, cross-entropy loss 交叉熵损失, likelihood 似然, precision 查准率, recall 查全率, accuracy 准确率, true positive 真正例, false positive 假正例, true negative 真负例, false negative 假负例, confusion matrix 混淆矩阵, principal component analysis (PCA) 主成分分析, principal component 主成分, eigenvalue 特征值, eigenvector 特征向量, covariance matrix 协方差矩阵, singular value decomposition (SVD) 奇异值分解, clustering 聚类, centroid 质心, variance explained 方差解释量, standardization 标准化, centering 中心化, projection 投影, granularity 粒度, temporality 时间性, faithfulness 保真度, scope 范围, subsetting 子集选取, aggregation 聚合, join 连接, visualization 可视化, encoding 编码, scale 标度, bin 区间/箱, histogram 直方图, kernel density estimate 核密度估计, missing value 缺失值, imputation 插补。
6. Chinese sentences use full-width punctuation（，。；：、（）《》）；punctuation inside code, math and placeholders stays half-width.
7. A few widely-used English terms may stay in English when that is the natural usage, but be consistent within the text.
8. Output ONLY the translated text itself—no preamble, no labels like "翻译：", no explanations, no surrounding code fences. If the input is a JSON payload, return the same JSON shape.
9. Your output must be exactly ONE Markdown block of the same type as the input (heading stays a heading of the same level, list stays a list, table stays a table, paragraph stays a paragraph). Never introduce blank-line-separated sub-blocks, new headings, code fences, or any line starting with $$, #, ```, or > that was not already in the input; never split or merge list items."""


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


def verify_block(kind, source, translated, prot):
    """单块译文质检（在还原之后做）：结构仍是单块同型、占位符全部消耗、反引号片段逐字保留、译文真的翻了。

    先在带占位符的译文上数占位符，再还原（prot.restore）后做结构与文字检查——
    模型把占位符挪到行首、还原后会拼出行首 $$（伪公式锚），只有还原后才能查出来。
    """
    import collections
    want = collections.Counter(re.findall(r"⟦T(\d+)⟧", prot.masked))
    got = collections.Counter(re.findall(r"⟦T(\d+)⟧", translated))
    if want != got:
        return "占位符不一致"
    restored = prot.restore(translated)
    if "⟦T" in restored:
        return "还原后有占位符残留"
    bs = split_blocks(restored)
    if len(bs) != 1 or bs[0][0] != kind:
        return "译文块结构变了（%d 块/%s）" % (len(bs), bs[0][0] if bs else "空")
    if kind != "heading":  # 标题常是纯术语（### `DataFrame`），允许不加反引号直译/保留原文
        # build.py 的源文本里有 \" 与 \\ 转义伪影（原 notebook 的字符串字面量），
        # 模型输出成 " / \ 是等价且更干净的渲染——比对前先归一化，别拿伪影卡死译员。
        norm = lambda c: [k.strip().replace('\\\\', '\\').replace('\\"', '"') for k in c]  # noqa: E731
        same_multiset = lambda a, b: sorted(norm(a)) == sorted(norm(b))  # noqa: E731
        src_code = re.findall(r"(?<!`)`([^`\n]+)`(?!`)", source)
        dst_code = re.findall(r"(?<!`)`([^`\n]+)`(?!`)", restored)
        if not same_multiset(src_code, dst_code):
            return "行内代码被改动"
        letters = len(re.findall(r"[A-Za-z]", source))
        if letters >= 8 and not is_untranslatable(source) and cjk_ratio(restored) < 0.05:
            return "疑似未翻译"
    return None


def translate_masked_batch(masked_texts):
    payload = {"blocks": [{"i": k, "t": t} for k, t in enumerate(masked_texts)]}
    user = json.dumps(payload, ensure_ascii=False)
    chars = sum(len(t) for t in masked_texts)
    max_tokens = min(16000, 2000 + int(chars * 2))
    raw = chat(_ZH_SYS, "Translate each of the following blocks into Simplified Chinese. Return ONLY JSON of the same shape: " + user, max_tokens)
    return parse_json_blocks(raw, len(masked_texts))


def translate_one(text, temperature=0.1):
    max_tokens = min(16000, 1500 + int(len(text) * 2))
    raw = chat(_ZH_SYS, "Translate the following single block into Simplified Chinese. Output ONLY the translation itself.\n\n" + text, max_tokens, temperature=temperature, tries=3)
    s = raw.strip()
    if s.startswith("```"):
        s = re.sub(r"^```[a-zA-Z]*\n?", "", s)
        s = re.sub(r"\n?```\s*$", "", s)
    return s


FALLBACKS = []  # 回退原文的块清单（页内索引、类型、原文），跑完后人工补译


def translate_body(body, log):
    """整页英文正文 → 中文正文（块结构、块顺序保持）。

    直接按 split_blocks 的视角分块翻译，不做注释预摘出：build.py 的产物里有
    「注释内嵌围栏」（``` -->）与 4 反引号大围栏内嵌注释的伪影，摘出注释再拼回
    会让译文的重切视角与原文对不上（伪锚吞掉后续散文）。按渲染器同款切分翻译，
    译文块序列与原文天然同构；HTML 注释块照旧原样保留。
    """
    out_full = []
    blocks = split_blocks(body)
    if not blocks:
        return body
    out_full.append((True, blocks))
    flat = []  # (seg_idx, kind, text, prot)
    for si, (is_text, blocks) in enumerate(out_full):
        if not is_text:
            continue
        for kind, text in blocks:
            prot = None
            if kind in ("code", "math", "hr") or text.lstrip().startswith("<!--"):
                prot = None  # 代码、公式、分割线、注释块：原样保留
            elif is_untranslatable(text):
                prot = None  # dropdown / image / :open: 指令残留与纯代码块：原样保留
            elif cjk_ratio(text) <= 0.5:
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
                r = [None] * len(todo)
                log("  批量失败，退到逐块：%s" % e)
            # 逐块质检，不合格的单块重翻（最多 4 次，温度递增）
            for pos, (k, m) in enumerate(todo):
                _, kind, text, prot = flat[k]
                t = res.get(k)
                bad = verify_block(kind, text, t, prot) if t is not None else "批量缺块"
                if not bad:
                    continue
                for attempt in range(4):
                    try:
                        t2 = translate_one(m, temperature=0.15 + 0.25 * attempt)  # 同温重试只会得到同样的坏结果
                        bad = verify_block(kind, text, t2, prot)
                        if not bad:
                            res[k] = t2
                            break
                        t = t2
                    except Exception as e2:  # noqa: BLE001
                        bad = str(e2)
                if bad:
                    # 4 次都不过：整块回退原文（结构保证对齐），页面继续；回退清单打印出来供人工补译
                    log("  ⚠ 块 %d 回退原文（%s）：%s" % (k, bad, text[:60].replace("\n", " ")))
                    res[k] = m
                    FALLBACKS.append((k, kind, text))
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

def to_chinese_page(pid, log=print, skip_if_ok=True):
    """英文原文页 <id>.en.md → <id>.md（中文翻译），页首免责声明互换。"""
    en_path = os.path.join(OUT, pid + ".en.md")
    zh_path = os.path.join(OUT, pid + ".md")
    if skip_if_ok and os.path.exists(zh_path):
        ok, _ = check_pair(pid)
        if ok:
            log("[%s] .md 已存在且对齐合格，跳过" % pid)
            return True
    src = open(en_path, encoding="utf8").read()
    blocks = split_blocks(src)
    body = src
    if blocks and blocks[0][0] == "quote" and EN_DISCLAIMER_MARK in blocks[0][1] and "CC BY-" in blocks[0][1]:
        body = rejoin(blocks[1:])
    log("[%s] 英文 → 中文 …" % pid)
    zh_body = translate_body(body, log)
    open(zh_path, "w", encoding="utf8").write(ZH_DISCLAIMER + "\n" + zh_body.rstrip() + "\n")
    ok, problems = check_pair(pid)
    log("[%s] 对齐校验：%s %s" % (pid, "通过" if ok else "失败", "" if ok else problems))
    return ok


# ---------------------------------------------------------------- 对齐校验

def check_pair(pid):
    """返回 (ok, 问题列表)。锚点块逐字一致、标题深度一致、每个锚点段文本块数一致。"""
    problems = []
    zh_path = os.path.join(OUT, pid + ".md")
    en_path = os.path.join(OUT, pid + ".en.md")
    if not os.path.exists(zh_path):
        return False, ["缺 .md（中文版）"]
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

    zs, es = spans(zb), spans(eb)
    if len(zs) != len(es):
        problems.append("锚点段数不一致：%d vs %d" % (len(zs), len(es)))
    else:
        for i, (s1, s2) in enumerate(zip(zs, es)):
            if len(s1) != len(s2):
                problems.append("第 %d 段文本块数 %d vs %d" % (i, len(s1), len(s2)))
                break
    def bare_dollars(md):
        # 与站内渲染规则一致的 $ 计数：code/math 块不算（逐字共享），
        # 反引号行内代码、转义 \$、金额 $100 都剥掉；返回散文里剩下的 $ 数。
        # 教材原文本身 $$数学$$ 与 $金额 大量混排，单侧奇偶无意义；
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
        # 教材原文 $金额 与 $$数学$$ 大量混排，精确计数需要完整复刻 KaTeX 分词；
        # 只作告警不拦截（硬契约：锚点块逐字一致、标题/段块数一致、占位符无残留、无整段漏译）。
        print("    告警：%s 行内 $ 计数 %d(zh) vs %d(en)（金额/数学混排，渲染层有 $数字 规则兜底）" % (pid, zh_d, en_d))
    for name, txt in (("zh", zh), ("en", en)):
        if "⟦T" in txt:
            problems.append(name + " 残留占位符")
    for k, t in [(k, t) for k, t in split_blocks(re.sub(r"<!--[\s\S]*?-->", "", zh))]:
        # 以 < 开头的 HTML 展示块与 MyST 指令残留块本就不翻译，跳过
        if k in ("paragraph", "quote") and not t.lstrip().startswith("<") and not is_untranslatable(t) and cjk_ratio(t) < 0.02 and len(t) > 120 and EN_DISCLAIMER_MARK not in t:
            problems.append("zh 疑似漏译块：" + t[:60].replace("\n", " "))
            break
    return (not problems), problems


# ---------------------------------------------------------------- CLI

# 手写双语页（build.py 从 scripts/courses/data100/ 复制）：已有中文版，不进机器翻译
HANDWRITTEN = {"guide", "exam-final", "lec27", "hw01", "hw02", "hw03", "hw04", "hw05"}


def page_ids():
    ids = []
    for f in sorted(glob.glob(os.path.join(OUT, "*.en.md"))):
        pid = os.path.basename(f)[:-6]
        if pid not in HANDWRITTEN:
            ids.append(pid)
    return ids


def main():
    cmd = sys.argv[1] if len(sys.argv) > 1 else "check"
    if cmd == "file":
        ok = to_chinese_page(sys.argv[2])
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
                    ok = to_chinese_page(pid, log=lambda m: print(m, flush=True))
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
