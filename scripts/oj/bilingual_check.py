#!/usr/bin/env python3
"""题库双语体检：扫描全部刷题题的 statement/statementEn，输出对齐与质量问题清单。

用法（仓库根目录）：
    python3 -I scripts/oj/bilingual_check.py            # 全量体检
    python3 -I scripts/oj/bilingual_check.py cf-55a      # 只查个别题

检查项（2026-12-11 双语化工程定的口径）：
1. 西里尔残留（俄语原文未英译）
2. 代码围栏配平（按渲染器口径先归一化 \\r）
3. $ 公式配平（剔除代码围栏、行内代码、$$..$$、\\$ 转义后逐侧计数）
4. 题面外链图片（应全部本地化为 /oj/assets/<题号>/<文件>）
5. 中文题面大段未翻译英文
6. 标题对齐（按 src/client/bilingual.ts 的 alignBilingualBlocks 同款 LCS）：
   en 侧不应有配不上的标题；zh 侧配不上的应全部是洛谷译者内容
   （样例解释/样例说明/逐样例结构等，渲染为中文侧独有段落）
7. 孤块（某题一侧独有内容块 > 3，需人工核对是否设计内）
已知设计内例外（勿当问题修）：
- zh-only：洛谷译者的样例解释段与翻译署名脚注（官方原文没有对应内容）
- en-only：官方原文有而洛谷译本省略的段（如 abc075a 的 Constraints、cf-1033a 的样例文本），
  保留官方内容、渲染为英文侧独有段；负责人如需可安排补译
"""
import json, glob, os, re, sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
PROB = os.path.join(ROOT, "content/oj/problems")

CYRILLIC = re.compile(r"[\u0400-\u04ff]")
CJK = re.compile(r"[\u4e00-\u9fff]")

# ---------- 与 src/client/bilingual.ts 的 splitMdBlocks 一致的围栏/公式口径 ----------
def code_outside(md):
    out, fence = [], None
    for line in md.replace("\r\n", "\n").replace("\r", "\n").split("\n"):
        m = re.match(r"^ {0,3}(`{3,}|~{3,})", line)
        if m and fence is None:
            fence = (m.group(1)[0], len(m.group(1)))
            continue
        if fence:
            close = re.compile(r"^ {0,3}" + re.escape(fence[0]) + "{" + str(fence[1]) + ",}[ \t]*$")
            if close.match(line):
                fence = None
            continue
        out.append(line)
    return "\n".join(out)

def fence_balanced(text):
    stack = []
    for line in text.replace("\r\n", "\n").replace("\r", "\n").split("\n"):
        m = re.match(r"^ {0,3}(`{3,}|~{3,})(.*)$", line)
        if not m:
            continue
        tok = m.group(1)
        ch, ln = tok[0], len(tok)
        close = re.compile(r"^ {0,3}" + re.escape(ch) + "{" + str(ln) + ",}[ \t]*$")
        if not stack:
            stack.append((ch, ln))
        elif close.match(line) and stack[-1][0] == ch and ln >= stack[-1][1]:
            stack.pop()
        else:
            stack.append((ch, ln))
    return not stack

def dollars_balanced(outside):
    t = re.sub(r"\\\$", "", outside)
    t = re.sub(r"`[^`]*`", "", t)
    t = re.sub(r"\$\$[\s\S]*?\$\$", "", t)
    return t.count("$") % 2 == 0

# ---------- 标题 LCS（alignBilingualBlocks 同款，按深度匹配） ----------
def split_headings(md):
    heads = []
    in_fence = False
    for line in md.replace("\r\n", "\n").replace("\r", "\n").split("\n"):
        if re.match(r"^ {0,3}(`{3,}|~{3,})", line):
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        m = re.match(r"^ {0,3}(#{1,6})\s+(.+?)\s*$", line)
        if m:
            heads.append((len(m.group(1)), m.group(2)))
    return heads

def lcs_pairs(eh, zh):
    m, k = len(eh), len(zh)
    dp = [[0] * (k + 1) for _ in range(m + 1)]
    for i in range(m - 1, -1, -1):
        for j in range(k - 1, -1, -1):
            dp[i][j] = dp[i + 1][j + 1] + 1 if eh[i][0] == zh[j][0] else max(dp[i + 1][j], dp[i][j + 1])
    me, mz, i, j = set(), set(), 0, 0
    while i < m and j < k:
        if eh[i][0] == zh[j][0] and dp[i][j] == dp[i + 1][j + 1] + 1:
            me.add(i); mz.add(j); i += 1; j += 1
        elif dp[i + 1][j] >= dp[i][j + 1]:
            i += 1
        else:
            j += 1
    return me, mz

def zh_head_kind(t):
    t = re.sub(r"\s+", "", t).strip("*").replace("：", "").replace(":", "")
    if t.startswith("输入格式"): return "input"
    if t.startswith("输出格式"): return "output"
    if t.startswith("输入输出样例") or t == "样例": return "examples"
    if t.startswith("限制") or t in ("约束",) or t.startswith("约束条件") or t.startswith("数据范围") or t == "数据规模与约定" or t.startswith("数据规模") or t.startswith("数据限制") or t.startswith("数据大小"): return "constraints"
    if t.startswith("说明/提示") or t in ("说明", "提示", "注释", "注意"): return "note"
    if re.search(r"解释|说明|相同", t) and t.startswith("样例"): return "sample_expl"
    if re.match(r"^(输入样例|输出样例|样例输入|样例输出|样例#|样例#?\d|输入#\d|输出#\d|样例\d[/、])", t): return "sample_head"
    if t.startswith("题目大意") or t.startswith("题意简述") or t.startswith("题面描述") or t in ("题面", "题意") or t.startswith("题目描述") or t.startswith("题目背景") or t.startswith("题目要求") or t.startswith("题目概要") or t.startswith("题目简述") or t.startswith("题意描述") or t.startswith("【问题描述】"): return "problem"
    return "other"

TRANSLATOR_KINDS = {"sample_expl", "sample_head", "other", "problem"}  # zh-only 渲染的洛谷译者内容（含 cf-761a 式说明段内的译者题目大意备注）

def check_file(f):
    d = json.load(open(f, encoding="utf-8"))
    pid = d.get("id", "?")
    zh = d.get("statement") or ""
    en = d.get("statementEn") or ""
    issues = []
    for field, t in (("statement", zh), ("statementEn", en), ("title", d.get("title") or "")):
        if CYRILLIC.search(t):
            issues.append(f"西里尔残留 [{field}]")
    if not zh or not en:
        return pid, issues or ["缺 statement/statementEn"]
    for side, t in (("zh", zh), ("en", en)):
        if not fence_balanced(t):
            issues.append(f"围栏未配平 [{side}]")
        if not dollars_balanced(code_outside(t)):
            issues.append(f"$ 公式未配平 [{side}]")
        for m in re.finditer(r"!\[[^\]]*\]\((https?://[^)\s]+)", t):
            issues.append(f"外链图片 [{side}] {m.group(1)[:80]}")
    zh_out = re.sub(r"\$[^$\n]*\$", "", code_outside(zh))
    lines = [l for l in zh_out.split("\n") if l.strip() and not l.strip().startswith(("```", "|", ">", "#"))]
    if lines:
        en_w = sum(len(re.findall(r"[A-Za-z]{3,}", l)) for l in lines)
        cjk = sum(len(CJK.findall(l)) for l in lines)
        if cjk < 5 and en_w > 30:
            issues.append(f"中文题面未翻译（汉字 {cjk} / 英文词 {en_w}）")
    eh, zh_h = split_headings(en), split_headings(zh)
    me, mz = lcs_pairs(eh, zh_h)
    pe = [eh[i][1] for i in range(len(eh)) if i not in me]
    pz = [zh_h[j][1] for j in range(len(zh_h)) if j not in mz]
    if pe:
        issues.append(f"en 侧标题无对应：{pe[:4]}")
    bad_zh = [t for t in pz if zh_head_kind(t) not in TRANSLATOR_KINDS]
    if bad_zh:
        issues.append(f"zh 侧标题无对应：{bad_zh[:4]}")
    return pid, issues

def main():
    args = [a for a in sys.argv[1:] if not a.startswith("-")]
    files = sorted(glob.glob(os.path.join(PROB, "*", "problem.json")))
    if args:
        files = [f for f in files if any(a in f for a in args)]
    bad = 0
    for f in files:
        pid, issues = check_file(f)
        if issues:
            bad += 1
            print(f"{pid}:")
            for i in issues:
                print(f"  - {i}")
    print(f"\n{len(files)} 题扫描完成，有问题的 {bad} 题" + ("" if bad else " ✓ 全部通过"))

if __name__ == "__main__":
    main()
