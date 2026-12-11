"""MIT 6.006（6-006）讲义双语化管线：英文原文 .en.md → 中文 .md。

背景：全站三档语言系统（src/client/bilingual.ts）要求每页讲义有
content/courses/6-006/<id>.md（中文）与 <id>.en.md（英文原文），两者按块对齐
（标题按层级配对、代码与公式块逐字相同并只渲染一次、「上一段落英文、下一段落中文」）。

用法（仓库根目录）：
    python3 scripts/courses/6-006/translate.py file lec06      # 翻译一讲（英文→中文）
    python3 scripts/courses/6-006/translate.py all [id ...]   # 全部（或指定若干）缺失中文页的英文讲义
    python3 scripts/courses/6-006/translate.py check          # 校验全部 .md / .en.md 对齐

做法（照 cs61c 管线）：
- 分块：完整移植 src/client/bilingual.ts 的 splitMdBlocks。
- 页首免责声明（quote 块）换成固定的中文版本；一级标题换成 build.py LECTURES 表里的
  官方中文讲名；其余文本块调便宜模型（deepseek-v4.1-flash，OpenAI-compatible API，key 在
  .dev.vars）翻译，行内代码 / 公式 / 链接目标 / HTML 标签全部用 ⟦Tn⟧ 占位符保护。
- 代码块、独立公式块原样保留（双语渲染时只显示一次）。
- check：代码/公式块序列逐字一致、标题深度序列一致、$ 配平、占位符无残留、中文侧无明显漏译。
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
OUT = os.path.join(ROOT, "content/courses/6-006")

MODEL = "deepseek-v4.1-flash"
API = os.environ.get("TRANSLATE_API_BASE", "https://api.openai.com/v1").rstrip("/") + "/chat/completions"
WORKERS = 4

# 官方中文讲名（与 build.py LECTURES 一致；标题用它替换英文 H1）
ZH_TITLES = {
    1: "算法与计算", 2: "数据结构与动态数组", 3: "集合与排序", 4: "哈希",
    5: "线性排序（计数排序、基数排序）", 6: "二叉树（一）", 7: "二叉树（二）：AVL 树",
    8: "二叉堆", 9: "广度优先搜索", 10: "深度优先搜索", 11: "加权最短路",
    12: "Bellman-Ford 算法", 13: "Dijkstra 算法", 14: "全源最短路与 Johnson 算法",
    15: "动态规划（一）：SRTBOT、斐波那契、DAG、保龄球",
    16: "动态规划（二）：LCS、LIS、硬币",
    17: "动态规划（三）：APSP、括号、钢琴",
    18: "动态规划（四）：钢条、子集和、伪多项式",
    19: "计算复杂度", 20: "课程复习", 21: "算法的下一步",
}

ZH_DISCLAIMER = (
    "> 本页是 MIT 6.006 2020 春季官方讲义（MIT OpenCourseWare；© MIT，CC BY-NC-SA 4.0）的英文原文，"
    "由生成管线（pdftotext 加编辑性排版）从官方 PDF 汇编而成，内容未作改写；公式按原始记号以 KaTeX 排版。"
    "随页展示的中文翻译由海纳协会机器辅助完成并经抽查，是非官方译文，如有出入以英文原文为准。"
    "两者仅供本校内部非商业学习使用，不得对外转载。"
)

# ---------------------------------------------------------------- 分块（移植 bilingual.ts）

FENCE_RE = re.compile(r"^ {0,3}(`{3,}|~{3,})")
HEADING_RE = re.compile(r"^ {0,3}(#{1,6})\s+")
HR_RE = re.compile(r"^ {0,3}(?:[-*_]\s*){3,}$")
LIST_RE = re.compile(r"^ {0,3}(?:[-*+]|\d+[.)])\s+")
TABLE_RE = re.compile(r"^ {0,3}\|.*\|")


def split_blocks(md):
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
            if (FENCE_RE.match(cur) or HEADING_RE.match(cur) or HR_RE.match(cur)
                    or re.match(r"^ {0,3}>", cur) or re.match(r"^ {0,3}\$\$", cur)
                    or re.match(r"^ {0,3}\\\[\s*$", cur) or re.match(r"^ {0,3}<details\b", cur, re.I)
                    or LIST_RE.match(cur)
                    or (TABLE_RE.match(cur) and i + 1 < n and re.match(r"^ {0,3}\|?[\s:-]+\|", lines[i + 1]))):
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
        s = re.sub(r"[［[]\s*T\s*(\d+)\s*[］\]]⟧?", r"⟦T\1⟧", s)
        s = re.sub(r"⟦\s*T\s*(\d+)\s*⟧", r"⟦T\1⟧", s)

        def put(m):
            k = int(m.group(1))
            return self.slots[k] if 0 <= k < len(self.slots) else m.group(0)

        return re.sub(r"⟦T(\d+)⟧", put, s)


# ---------------------------------------------------------------- 调便宜模型

_ZH_SYS = """You are a professional technical translator for MIT 6.006 Introduction to Algorithms course notes, translating English into Simplified Chinese. Rules, in order of priority:

1. Faithful, complete translation. Never add, drop, merge or reorder content. Translate prose into natural Simplified Chinese; keep the same paragraph and list structure.
2. Copy EXACTLY, character for character, never translate or reformat: ⟦T…⟧ placeholders (protected inline code / math / URLs / HTML tags), code, hex/binary literals, numbers with units.
3. Preserve all Markdown structure: leading # of headings, list markers (- * 1.), bold/italic **…** *…*, quote marker >, table pipes | with the SAME number of cells per row, blank lines between items.
4. Keep names and acronyms in English: AVL, BST, BFS, DFS, DAG, DP, SRTBOT, Dijkstra, Bellman-Ford, Floyd-Warshall, Johnson, CLRS, Python, Word-RAM, KaTeX.
5. Terminology (be consistent): asymptotic 渐近, amortized 摊还, worst-case 最坏情形, expected 期望, running time 运行时间, recurrence 递推, master theorem 主定理, data structure 数据结构, interface 接口, sequence 序列, set 集合, array 数组, dynamic array 动态数组, linked list 链表, pointer 指针, node 节点, root 根, leaf 叶子, subtree 子树, height 高度, depth 深度, traversal order 遍历序, skew 倾斜, rotation 旋转, heap 堆, priority queue 优先队列, hash table 哈希表, hash function 哈希函数, chaining 链地址法, direct access array 直接访问数组, universal hashing 全域哈希, sorting 排序, merge sort 归并排序, insertion sort 插入排序, selection sort 选择排序, counting sort 计数排序, radix sort 基数排序, decision tree 决策树, lower bound 下界, graph 图, vertex 顶点, edge 边, adjacency list 邻接表, shortest path 最短路, relaxation 松弛, distance 距离, weight 权, negative-weight cycle 负权环, topological order 拓扑序, subproblem 子问题, recurrence 递推式, base case 基例, dynamic programming 动态规划, prefix sum 前缀和, longest common subsequence 最长公共子序列, longest increasing subsequence 最长递增子序列, subset sum 子集和, pseudopolynomial 伪多项式, reduction 归约, polynomial time 多项式时间, verification 验证, augmentation 增广.
6. Chinese sentences use full-width punctuation（，。；：、（）《》）；punctuation inside code, math and placeholders stays half-width.
7. A few widely-used English terms may stay in English when natural (hash, pipeline), but be consistent.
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
        {"model": MODEL, "messages": [{"role": "system", "content": sys_prompt},
                                      {"role": "user", "content": user}],
         "max_tokens": max_tokens, "temperature": temperature}
    ).encode()
    last = None
    for attempt in range(tries):
        try:
            req = urllib.request.Request(API, data=body,
                                         headers={"Content-Type": "application/json",
                                                  "Authorization": "Bearer " + KEY})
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


def translate_masked_batch(masked_texts):
    payload = {"blocks": [{"i": k, "t": t} for k, t in enumerate(masked_texts)]}
    user = json.dumps(payload, ensure_ascii=False)
    chars = sum(len(t) for t in masked_texts)
    max_tokens = min(16000, 2000 + int(chars * 2))
    raw = chat(_ZH_SYS, "Translate each of the following blocks into Simplified Chinese. "
               "Return ONLY JSON of the same shape: " + user, max_tokens)
    return parse_json_blocks(raw, len(masked_texts))


def translate_one(text):
    max_tokens = min(16000, 1500 + int(len(text) * 2))
    raw = chat(_ZH_SYS, "Translate the following single block into Simplified Chinese. "
               "Output ONLY the translation itself.\n\n" + text, max_tokens, tries=3)
    s = raw.strip()
    if s.startswith("```"):
        s = re.sub(r"^```[a-zA-Z]*\n?", "", s)
        s = re.sub(r"\n?```\s*$", "", s)
    return s


# ---------------------------------------------------------------- 单文件流程

H1_RE = re.compile(r"^# Lecture (\d+): (.+)$")


def translate_page(pid, log=print):
    en_path = os.path.join(OUT, pid + ".en.md")
    zh_path = os.path.join(OUT, pid + ".md")
    en = open(en_path, encoding="utf8").read()
    blocks = split_blocks(en)
    if not blocks:
        raise SystemExit(pid + "：空文件")
    out = []
    # 页首免责声明（quote）→ 固定中文版；H1 → 官方中文讲名
    k0, t0 = blocks[0]
    idx = 0
    if k0 == "quote":
        out.append(ZH_DISCLAIMER)
        idx = 1
    if idx < len(blocks) and blocks[idx][0] == "heading" and blocks[idx][1].startswith("# "):
        m = H1_RE.match(blocks[idx][1])
        if m and int(m.group(1)) in ZH_TITLES:
            out.append("# 第 %d 讲：%s" % (int(m.group(1)), ZH_TITLES[int(m.group(1))]))
        else:
            raise SystemExit(pid + "：H1 不是 Lecture N: … 形式")
        idx += 1
    rest = blocks[idx:]

    flat = []
    for kind, text in rest:
        prot = None
        if kind not in ("code", "math", "hr"):
            if cjk_ratio(text) <= 0.5:
                prot = Prot(text)
        flat.append((kind, text, prot))

    got = {}
    batch, est = [], 0

    def flush():
        nonlocal batch, est
        if not batch:
            return
        todo = [(k, flat[k][2].masked) for k in batch if flat[k][2] is not None]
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
            kind, text, prot = flat[k]
            if prot is None:
                got[k] = text
            else:
                got[k] = prot.restore(res[k])
        batch, est = [], 0

    for k, (kind, text, prot) in enumerate(flat):
        batch.append(k)
        if prot is not None:
            est += len(text)
        if est > 4200 or len(batch) >= 8:
            flush()
    flush()

    out.extend(got[k] for k in range(len(flat)))
    zh = "\n\n".join(out) + "\n"
    open(zh_path, "w", encoding="utf8").write(zh)
    ok, problems = check_pair(pid)
    log("[%s] 中文页 %d 字节；对齐校验：%s %s" % (pid, len(zh), "通过" if ok else "失败", "" if ok else problems))
    return ok


# ---------------------------------------------------------------- 对齐校验

def check_pair(pid):
    problems = []
    zh = open(os.path.join(OUT, pid + ".md"), encoding="utf8").read()
    en = open(os.path.join(OUT, pid + ".en.md"), encoding="utf8").read()
    zb = split_blocks(zh)
    eb = split_blocks(en)
    if [k for k, _ in zb] != [k for k, _ in eb]:
        problems.append("块类型序列不一致：%s vs %s" % ([k for k, _ in zb][:20], [k for k, _ in eb][:20]))
    za = [t.strip() for k, t in zb if k in ("code", "math")]
    ea = [t.strip() for k, t in eb if k in ("code", "math")]
    if za != ea:
        problems.append("代码/公式锚点不一致：%d vs %d" % (len(za), len(ea)))
    zh_h = [len(HEADING_RE.match(t).group(1)) for k, t in zb if k == "heading"]
    en_h = [len(HEADING_RE.match(t).group(1)) for k, t in eb if k == "heading"]
    if zh_h != en_h:
        problems.append("标题深度序列不一致：%d vs %d" % (len(zh_h), len(en_h)))
    for name, txt in (("zh", zh), ("en", en)):
        if "⟦T" in txt:
            problems.append(name + " 残留占位符")
        if txt.count("$") % 2:
            problems.append(name + " 行内 $ 配对破坏")
    for k, t in zb:
        if k in ("paragraph", "quote") and len(t) > 120 and cjk_ratio(t) < 0.02:
            problems.append("zh 疑似漏译块：" + t[:60].replace("\n", " "))
            break
    return (not problems), problems


# ---------------------------------------------------------------- CLI

LECTURE_IDS = ["lec%02d" % n for n in range(1, 21)]


def main():
    cmd = sys.argv[1] if len(sys.argv) > 1 else "check"
    if cmd == "file":
        ok = translate_page(sys.argv[2])
        sys.exit(0 if ok else 1)
    elif cmd == "all":
        ids = sys.argv[2:] or [i for i in LECTURE_IDS
                               if os.path.exists(os.path.join(OUT, i + ".en.md"))
                               and not os.path.exists(os.path.join(OUT, i + ".md"))]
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
                    ok = translate_page(pid, log=lambda m: print(m, flush=True))
                except Exception as e:  # noqa: BLE001
                    ok = False
                    print("[%s] 失败：%s" % (pid, e), flush=True)
                with lock:
                    results[pid] = ok

        ts = [threading.Thread(target=worker) for _ in range(WORKERS)]
        [t.start() for t in ts]
        [t.join() for t in ts]
        bad = [p for p, v in results.items() if not v]
        print("\n完成 %d/%d，失败：%s" % (len(results) - len(bad), len(ids), bad or "无"))
        sys.exit(1 if bad else 0)
    elif cmd == "check":
        import glob
        bad = 0
        n = 0
        for f in sorted(glob.glob(os.path.join(OUT, "*.en.md"))):
            pid = os.path.basename(f)[:-6]
            if not os.path.exists(os.path.join(OUT, pid + ".md")):
                print("[%s] 缺中文页" % pid)
                bad += 1
                continue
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
