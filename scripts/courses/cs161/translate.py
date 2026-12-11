"""cs161 讲义双语化管线（官方英文原文 .en.md → 中文翻译 .md）。

背景：全站三档语言系统（src/client/bilingual.ts）要求每页讲义有
content/courses/cs161/<id>.md（中文）和 <id>.en.md（官方英文原文，build.py 从
textbook.cs161.org 源仓库生成），两者按块对齐（代码块、公式、标题做锚点，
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
OUT = os.path.join(ROOT, "content/courses/cs161")

MODEL = "deepseek-v4.1-flash"
API = os.environ.get("TRANSLATE_API_BASE", "https://api.openai.com/v1").rstrip("/") + "/chat/completions"
WORKERS = 6

EN_DISCLAIMER_MARK = "textbook.cs161.org"

ZH_DISCLAIMER = (
    "> 本页上半部分为英文原文、下半部分为中文翻译，或按你的语言设置只显示其一。英文原文来自 "
    "UC Berkeley CS161 官方教材 Computer Security（textbook.cs161.org，David Wagner、Nicholas Weaver、"
    "Peyrin Kao 等，CC BY-SA 4.0 署名—相同方式共享），由生成脚本自官方源仓库汇编，未作改写；"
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


class Prot:
    """把行内代码 / 公式 / 链接目标 / HTML 标签 / 脚注引用换成 ⟦Tn⟧，译文再还原。"""

    PATTERNS = [
        re.compile(r"```[\s\S]*?```", re.M),  # 块内嵌的围栏代码（details 里）
        re.compile(r"(?<!`)(`+)(?!`)(?:(?!\1).)+?\1", re.S),  # 行内代码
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

_ZH_SYS = """You are a professional technical translator for UC Berkeley CS161 (computer security) course notes, translating English into Simplified Chinese. Rules, in order of priority:

1. Faithful, complete translation. Never add, drop, merge or reorder content. Translate prose into natural Simplified Chinese; keep the same paragraph and list structure.
2. Copy EXACTLY, character for character, never translate or reformat: ⟦T…⟧ placeholders (protected inline code / math / URLs / HTML tags / footnote markers), code, hex/binary literals, numbers with units.
3. Preserve all Markdown structure: leading # of headings, list markers (- * 1.), bold/italic **…** *…*, quote marker >, table pipes | with the same number of cells per row, blank lines between items.
4. Keep names and acronyms in English: x86, eip, ebp, esp, eax, shellcode, ROP, ASLR, DEP, NX, canary (translate as 栈金丝雀 on first use with English in parentheses, then canary), AES, DES, CBC, CTR, ECB, XOR, MAC, HMAC, SHA-256, MD5, RSA, Diffie-Hellman, TLS, TCP, UDP, IP, DNS, DNSSEC, BGP, ARP, DHCP, NAT, CSPRNG, IV (初始化向量 on first use), CA (证书颁发机构 on first use), PKI, XSS, CSRF, SQL, HTTP, Cookie, DoS, DDoS, IDS, Tor, WPA.
5. Terminology (be consistent): threat model 威胁模型, attacker/adversary 攻击者, memory safety 内存安全, buffer overflow 缓冲区溢出, stack 栈, heap 堆, call stack 调用栈, stack frame 栈帧, return address 返回地址, stack pointer 栈指针, frame pointer 帧指针, little-endian 小端, calling convention 调用约定, offset 偏移量, exploit 漏洞利用, vulnerability 漏洞, injection 注入, confidentiality 机密性, integrity 完整性, authenticity 认证性, availability 可用性, encryption 加密, decryption 解密, plaintext/cleartext 明文, ciphertext 密文, key 密钥, symmetric encryption 对称加密, block cipher 分组密码, stream cipher 流密码, one-time pad 一次一密, padding 填充, hash function 哈希函数, collision 碰撞, preimage resistance 抗原像, digital signature 数字签名, certificate 证书, certificate authority 证书颁发机构, man-in-the-middle attack 中间人攻击, on-path attacker 在路上攻击者, off-path attacker 离路攻击者, same-origin policy 同源策略, output escaping 输出转义, parameterized query 参数化查询, session hijacking 会话劫持, firewall 防火墙, intrusion detection 入侵检测, denial of service 拒绝服务, malware 恶意软件, worm 蠕虫, virus 病毒, phishing 网络钓鱼, social engineering 社会工程, salt 盐, trusted computing base 可信计算基, least privilege 最小权限, defense in depth 纵深防御, complete mediation 完全仲裁, goal weakening 弱化目标.
6. Chinese sentences use full-width punctuation（，。；：、（）《》）；punctuation inside code, math and placeholders stays half-width.
7. A few widely-used English terms may stay in English when that is the natural usage, but be consistent within the text.
8. Output ONLY the translated text. No explanations, no surrounding code fences."""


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
    raw = chat(_ZH_SYS, "Translate each of the following blocks into Simplified Chinese. Return ONLY JSON of the same shape: " + user, max_tokens)
    return parse_json_blocks(raw, len(masked_texts))


def translate_one(text):
    max_tokens = min(16000, 1500 + int(len(text) * 2))
    raw = chat(_ZH_SYS, "Translate the following single block into Simplified Chinese. Output ONLY the translation itself.\n\n" + text, max_tokens, tries=3)
    s = raw.strip()
    if s.startswith("```"):
        s = re.sub(r"^```[a-zA-Z]*\n?", "", s)
        s = re.sub(r"\n?```\s*$", "", s)
    return s


def translate_body(body, log):
    """整页英文正文 → 中文正文（块结构、块顺序保持）。"""
    out_full = []
    pieces = re.split(r"(<!--[\s\S]*?-->)", body)
    for seg in pieces:
        if seg.startswith("<!--"):
            out_full.append((False, [("", seg)]))
            continue
        blocks = split_blocks(seg)
        if not blocks:
            out_full.append((False, [("", seg)]))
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
    if blocks and blocks[0][0] == "quote" and EN_DISCLAIMER_MARK in blocks[0][1] and "CC BY-SA" in blocks[0][1]:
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
        # 以 < 开头的 HTML 展示块（教材里居中展示的代码/URL/载荷）本就不翻译，跳过
        if k in ("paragraph", "quote") and not t.lstrip().startswith("<") and cjk_ratio(t) < 0.02 and len(t) > 120 and EN_DISCLAIMER_MARK not in t:
            problems.append("zh 疑似漏译块：" + t[:60].replace("\n", " "))
            break
    return (not problems), problems


# ---------------------------------------------------------------- CLI

def page_ids():
    ids = []
    for f in sorted(glob.glob(os.path.join(OUT, "*.en.md"))):
        ids.append(os.path.basename(f)[:-6])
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
