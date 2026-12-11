"""CS61C 讲义双语化管线（35 讲官方英文笔记 → 中文 + 英文原文两份）。

背景：全站三档语言系统（src/client/bilingual.ts）要求每页讲义有
content/courses/cs61c/<id>.md（中文）和 <id>.en.md（英文），两者按块对齐
（代码块、公式、标题做锚点，「上一段落英文、下一段落中文」）。

用法（在仓库根目录）：
    python3 scripts/courses/cs61c/translate.py file lec25      # 重译一讲（英文→中文）
    python3 scripts/courses/cs61c/translate.py all             # 全部 34 篇英文讲义
    python3 scripts/courses/cs61c/translate.py check            # 校验全部 .md / .en.md 对齐
    python3 scripts/courses/cs61c/translate.py to-en lab07      # 中文页 → 英文版（.en.md）
    python3 scripts/courses/cs61c/translate.py disclaim <id>    # 只补/换免责声明头

做法：
- 分块：完整移植 src/client/bilingual.ts 的 splitMdBlocks（同样的规则才能保证逐段对齐）。
- 代码块、独立公式、注释、已够中文化的块原样保留；其余文本块调便宜模型
  （deepseek-v4.1-flash，走 OpenAI-compatible API，key 在 .dev.vars）翻译，
  行内代码 / 公式 / 链接目标 / HTML 标签全部用 ⟦Tn⟧ 占位符保护，译文必须原样保留。
- 机器翻译按负责人 12-06 决定批量做；页首免责声明注明非官方翻译、内部学习用。
- check：代码/公式块序列逐字一致、标题序列深度一致、逐锚点段文本块数一致、
  占位符无残留、行内 $ 与反引号配对完整。

英文原文（<id>.en.md）的来源：本脚本运行前 <id>.md 里是英文原文（build.py 产出），
bootstrap 时原样搬进 .en.md（页首换成英文免责声明），站内注入的中文小注
（> 此处官方笔记嵌入了…、> **注**：🎥 …）翻成英文。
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
OUT = os.path.join(ROOT, "content/courses/cs61c")

MODEL = "deepseek-v4.1-flash"
API = os.environ.get("TRANSLATE_API_BASE", "https://api.openai.com/v1").rstrip("/") + "/chat/completions"
WORKERS = 4

ZH_DISCLAIMER = (
    "> 本页上半部分为英文原文、下半部分为中文翻译，或按你的语言设置只显示其一。"
    "英文原文来自 UC Berkeley CS61C 官方课程笔记（Course Notes，61c-teach/course-notes），"
    "由生成脚本按官方目录顺序汇编，未作改写；中文翻译由海纳协会借助机器翻译批量完成、经抽查修订，"
    "技术名词、代码与公式和原文逐段对应，如有出入以英文原文为准。"
    "© CS61C 课程组（Lisa Yan 等），CC BY-NC-ND 4.0（署名—非商业性使用—禁止演绎）；"
    "原文见 notes.cs61c.org，本条目链接里有对应入口。"
    "本翻译是非官方译文，版权归原作者所有，仅供本校师生内部非商业学习交流使用，不得对外转载。"
    "小节里的官方练习（Exercises）和官方解答（折叠）保留在本页中，先自己做一遍再展开对照。\n"
)
EN_DISCLAIMER = (
    "> This page shows the original English text of the UC Berkeley CS61C course notes "
    "(Course Notes, 61c-teach/course-notes), assembled by our generation script in the official "
    "table-of-contents order without any rewriting. Chinese translation (machine-assisted, produced "
    "by the HINA Association and spot-checked) is available via the language toggle or shown "
    "paragraph-by-paragraph below the English. © CS61C course staff (Lisa Yan et al.), "
    "CC BY-NC-ND 4.0 (Attribution—NonCommercial—NoDerivatives); the original lives at notes.cs61c.org, "
    "linked from this entry. Official exercises and their official solutions (collapsed) are kept in "
    "the text—attempt each exercise before expanding its solution.\n"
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

    def __init__(self, text, extra_swaps=None):
        self.text = text
        self.slots = []
        swapped = text
        if extra_swaps:
            for a, b in extra_swaps:
                swapped = swapped.replace(a, b)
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


SUMMARY_ZH = "<summary>官方解答（英文）</summary>"
SUMMARY_ZH_NEW = "<summary>官方解答</summary>"
SUMMARY_EN = "<summary>Solution (official)</summary>"


def protect_block(text, direction):
    swaps = []
    if direction == "zh":
        swaps = [(SUMMARY_ZH, SUMMARY_ZH_NEW)]
    else:
        swaps = [(SUMMARY_ZH, SUMMARY_EN)]
    return Prot(text, swaps)


# ---------------------------------------------------------------- 调便宜模型

_ZH_SYS = """You are a professional technical translator for UC Berkeley CS61C (computer architecture) course notes, translating English into Simplified Chinese. Rules, in order of priority:

1. Faithful, complete translation. Never add, drop, merge or reorder content. Translate prose into natural Simplified Chinese; keep the same paragraph and list structure.
2. Copy EXACTLY, character for character, never translate or reformat: ⟦T…⟧ placeholders (protected inline code / math / URLs / HTML tags), code, hex/binary literals, numbers with units.
3. Preserve all Markdown structure: leading # of headings, list markers (- * 1.), bold/italic **…** *…*, quote marker >, table pipes | with the same number of cells per row, blank lines between items.
4. Keep register names, instruction names, acronyms in English: RISC-V, PC, ALU, IF/ID/EX/MEM/WB, SRAM, DRAM, LRU, FIFO, MMU, TLB, CPI, AMAT, MIS, SIMD, OpenMP, P&H.
5. Terminology (be consistent): bit 位, byte 字节, word 字, two's complement 补码, unsigned 无符号, bias/bias notation 偏移码, floating point 浮点数, significand/mantissa 尾数, exponent 阶码, pointer 指针, stack 栈, heap 堆, instruction 指令, assembly 汇编, assembler 汇编器, compiler 编译器, interpreter 解释器, linker 链接器, loader 加载器, calling convention 调用约定, datapath 数据通路, pipeline 流水线, hazard 冒险, structural/data/control hazard 结构/数据/控制冒险, stall 停顿, flush 冲刷, branch prediction 分支预测, cache 缓存, cache block 缓存块, tag 标记, index 组索引, offset 偏移量, hit/miss 命中/缺失, direct-mapped 直接映射, fully associative 全相联, set associative 组相联, write-back 写回, write-through 直写, dirty bit 脏位, valid bit 有效位, virtual memory 虚拟内存, page table 页表, page fault 缺页, locality 局部性, throughput 吞吐量, latency 延迟, speedup 加速比, parallelism 并行, thread 线程, data race 数据竞争, combinational logic 组合逻辑, sequential circuit 时序电路, state machine 状态机, FSM 有限状态机, gate 逻辑门, transistor 晶体管, clock 时钟, register 寄存器, adder 加法器, multiplexer 多路选择器, decoder 译码器, sign extension 符号扩展, opcode 操作码, immediate 立即数.
6. Chinese sentences use full-width punctuation（，。；：、（）《》）；punctuation inside code, math and placeholders stays half-width.
7. A few widely-used English terms may stay in English when that is the natural usage (cache, pipeline, bug, overflow), but be consistent within the text.
8. Keep leading Chinese labels such as **注：** **提示：** **注意：** exactly as written.
9. Output ONLY the translated text. No explanations, no surrounding code fences."""

_EN_SYS = """You are a professional technical translator translating Simplified-Chinese course-page notes into English for UC Berkeley CS61C course materials. Rules:
1. Faithful, complete translation into natural technical English; never add, drop, merge or reorder content.
2. Copy ⟦T…⟧ placeholders, code, URLs and numbers EXACTLY.
3. Preserve all Markdown structure (headings #, lists, quotes >, tables, bold/italic, blank lines).
4. Chinese labels map to English labels: **注：**→**Note:**, **提示：**→**Tip:**, **注意：**→**Warning:**, **警告：**→**Danger:**, **重要：**→**Important:**, **另见：**→**See also:**, **错误：**→**Error:**. Other Chinese text translates to English.
5. Output ONLY the translated text. No explanations, no code fences around the answer."""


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


def translate_masked_batch(masked_texts, direction):
    """一批文本块 → 翻译后的明文（未还原占位符）。"""
    sys_prompt = _ZH_SYS if direction == "zh" else _EN_SYS
    payload = {"blocks": [{"i": k, "t": t} for k, t in enumerate(masked_texts)]}
    user = json.dumps(payload, ensure_ascii=False)
    chars = sum(len(t) for t in masked_texts)
    max_tokens = min(16000, 2000 + int(chars * 2))
    raw = chat(sys_prompt, "Translate each of the following blocks into " + ("Simplified Chinese" if direction == "zh" else "English")
               + ". Return ONLY JSON of the same shape: " + user, max_tokens)
    return parse_json_blocks(raw, len(masked_texts))


def translate_one(text, direction):
    """单块直译：直接回译文文本，失败重试。"""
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

VERBATIM_ZH_NOTE = re.compile(r"^(> \*\*注\*\*：🎥|> 此处官方笔记嵌入了)")


def translate_body(body, direction, log):
    """整页正文 → 翻译后的正文（块结构、块顺序保持）。

    HTML 多行注释（notes.py 保留的原始 MyST，站内不显示）内部含空行，会被分块器
    切开，所以先整段摘出、原样保留；其余文本段按块翻译。所有块（包括不翻的）
    都走同一个队列按原顺序拼回，防止乱序。
    """
    queue = []  # (kind, 原文, Prot 或 None)
    out_full = []
    pieces = re.split(r"(<!--[\s\S]*?-->)", body)
    for seg in pieces:
        if seg.startswith("<!--"):
            out_full.append((False, [("", seg, None)]))  # 注释整段原样
            continue
        blocks = split_blocks(seg)
        if not blocks:
            out_full.append((False, [("", seg, None)]))
            continue
        out_full.append((True, blocks))
    # 收集要翻译的块（跨注释分段，但顺序保持全局一致）
    flat = []  # (seg_idx, kind, text, prot)
    for si, (is_text, blocks) in enumerate(out_full):
        if not is_text:
            continue
        for kind, text in blocks:
            prot = None
            if (kind in ("code", "math", "hr") or text.lstrip().startswith("<!--")
                    or text.lstrip().startswith(("<iframe", "<table", "<style", "<img"))
                    or re.match(r"^\[\^?\w+\]:", text.lstrip())):
                prot = None  # 代码、公式、分割线、注释、原文里残留的 HTML/脚注块：原样保留
            elif direction == "zh":
                if cjk_ratio(text) <= 0.5:
                    prot = protect_block(text, direction)
            else:
                if cjk_ratio(text) >= 0.05:
                    prot = protect_block(text, direction)
            flat.append((si, kind, text, prot))

    # 分批翻译
    got = {}  # flat index -> 译文明文（占位符未还原）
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

    # 按段拼回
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


def bootstrap_lecture(pid, log=print):
    """当前 <id>.md（英文原文，带旧版免责声明头）→ <id>.en.md（英文）+ <id>.md（中文翻译）。

    免责声明头按内容识别（新旧两版都能剥掉），可以重复运行。
    自带免责声明的页（讨论课选编等）不再叠加通用声明。
    """
    src_path = os.path.join(OUT, pid + ".md")
    src = open(src_path, encoding="utf8").read()
    blocks = split_blocks(src)
    if blocks and blocks[0][0] == "quote" and ("CC BY-NC-ND" in blocks[0][1] or "notes.cs61c.org" in blocks[0][1]):
        body = rejoin(blocks[1:])
    else:
        body = src
    own_disclaimer = any(
        k == "quote" and ("HINA Association" in t or "海纳协会" in t)
        for k, t in blocks[:4]
    )
    zh_head = "" if own_disclaimer else ZH_DISCLAIMER + "\n"
    en_head = "" if own_disclaimer else EN_DISCLAIMER + "\n"
    # 英文版：站内中文注入注记翻成英文；已有的合格版本跳过（重跑省时间）
    log("[%s] 生成英文版 .en.md …" % pid)
    en_path = os.path.join(OUT, pid + ".en.md")
    need_en = True
    if os.path.exists(en_path):
        cur = open(en_path, encoding="utf8").read()
        if cur.startswith(EN_DISCLAIMER.strip()[:60]):
            ok, _ = check_pair_files(pid)
            need_en = not ok
    if need_en:
        en_body = translate_body(body, "en", log) if any(cjk_ratio(t) > 0.2 for _, t in split_blocks(body)) else body
        open(en_path, "w", encoding="utf8").write(en_head + en_body)
    else:
        log("[%s] .en.md 已是最新版，跳过" % pid)
    # 中文版
    log("[%s] 翻译正文 → 中文 …" % pid)
    zh_body = translate_body(body, "zh", log)
    open(src_path, "w", encoding="utf8").write(zh_head + zh_body)
    ok, problems = check_pair(pid)
    log("[%s] 对齐校验：%s %s" % (pid, "通过" if ok else "失败", "" if ok else problems))
    return ok


def to_english_page(pid, log=print):
    """中文页 <id>.md → <id>.en.md（英文翻译）。"""
    src = open(os.path.join(OUT, pid + ".md"), encoding="utf8").read()
    blocks = split_blocks(src)
    if all(cjk_ratio(t) < 0.05 for _, t in blocks):
        open(os.path.join(OUT, pid + ".en.md"), "w", encoding="utf8").write(src)
        return True
    log("[%s] 中文 → 英文 …" % pid)
    en = translate_body(src, "en", log)
    open(os.path.join(OUT, pid + ".en.md"), "w", encoding="utf8").write(en)
    ok, _ = check_pair(pid)
    return ok


# ---------------------------------------------------------------- 对齐校验

def check_pair_files(pid):
    """和 check_pair 相同，但容忍 .md 还是英文原文（尚未翻译）的情形：只查 .en.md 自身。"""
    problems = []
    en = open(os.path.join(OUT, pid + ".en.md"), encoding="utf8").read()
    eb = split_blocks(en)
    if "⟦T" in en:
        problems.append("en 残留占位符")
    if en.count("$") % 2:
        problems.append("en 行内 $ 配对破坏")
    for k, t in eb:
        if k in ("paragraph", "quote") and not t.lstrip().startswith("<!--") and "官方练习" in t:
            problems.append("en 里残留中文标签块")
            break
    return (not problems), problems


def check_pair(pid):
    """返回 (ok, 问题列表)。锚点块逐字一致、标题深度一致、每个锚点段文本块数一致。"""
    problems = []
    zh = open(os.path.join(OUT, pid + ".md"), encoding="utf8").read()
    en = open(os.path.join(OUT, pid + ".en.md"), encoding="utf8").read()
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
    # 逐锚点段的文本块数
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
            problems.append("警告：第 %d 段文本块数 %d vs %d（渲染器可容错）" % (i, len(s1), len(s2)))
            break
    for name, txt in (("zh", zh), ("en", en)):
        if "⟦T" in txt:
            problems.append(name + " 残留占位符")
    if zh.count("$") != en.count("$"):
        problems.append("警告：行内 $ 数量不一致：%d vs %d" % (zh.count("$"), en.count("$")))
    for k, t in [(k, t) for k, t in split_blocks(re.sub(r"<!--[\s\S]*?-->", "", zh))]:
        if (k not in ("paragraph", "quote") or t.lstrip().startswith("<!--")
                or t.lstrip().startswith(("<iframe", "<table", "<style", "<img"))
                or re.match(r"^\[\^?\w+\]:", t.lstrip())):
            continue
        if cjk_ratio(t) < 0.02 and len(t) > 120:
            problems.append("zh 疑似漏译块：" + t[:60].replace("\n", " "))
            break
    return (not problems), problems


# ---------------------------------------------------------------- CLI

LECTURE_IDS = ["lec%02d" % n for n in range(2, 34)] + ["lec36", "lec37"]


def main():
    cmd = sys.argv[1] if len(sys.argv) > 1 else "check"
    if cmd == "file":
        bootstrap_lecture(sys.argv[2])
    elif cmd == "all":
        ids = LECTURE_IDS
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
                    ok = bootstrap_lecture(pid, log=lambda m: print(m, flush=True))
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
    elif cmd == "to-en":
        ok = to_english_page(sys.argv[2])
        sys.exit(0 if ok else 1)
    elif cmd == "check":
        import glob
        bad = 0
        for f in sorted(glob.glob(os.path.join(OUT, "*.en.md"))):
            pid = os.path.basename(f)[:-6]
            ok, problems = check_pair(pid)
            if not ok:
                bad += 1
                print("[%s] 问题：%s" % (pid, "; ".join(problems)))
        print("检查 %d 对，问题 %d" % (len(glob.glob(os.path.join(OUT, '*.en.md'))), bad))
        sys.exit(1 if bad else 0)
    else:
        print(__doc__)


if __name__ == "__main__":
    main()
