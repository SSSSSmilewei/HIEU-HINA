"""修英文题面里被误当成公式的正文（2026-12-24）。

atcoder.py 给裸 LaTeX 补 `$` 时把「ball-shaped」「(inclusive)」这类英文也包了进去，页面上变成挤在一起的斜体。
这里只处理有问题的行（公式里夹着英文单词、括号不成对）：去掉这一行的 `$`，再只给真正的式子补上。
代码块、行内代码、图片链接不动；没有问题的行原样保留。可以重复执行。

用法（仓库根目录）：python3 -I scripts/oj/fix_math_wrap.py [--dry]
"""

import glob
import json
import re
import sys

FUNCS = {"min", "max", "gcd", "lcm", "mod", "abs", "sum", "xor", "log", "div", "sin", "cos", "tan", "floor", "ceil", "sqrt", "rm"}
SPAN = re.compile(r"(?<!\\)\$(?=\S)([^$\n]*?\S)\$(?!\d)")
CMD = r"\\(?:[A-Za-z]+|[,;!{}| %])"
SUF = r"(?:[_^](?:\{(?:[^{}]|\{[^{}]*\})*\}|\\[A-Za-z]+|[A-Za-z0-9]))"
TOKEN = re.compile(
    rf"(?P<keep>`[^`]*`|!?\[[^\]]*\]\([^)]*\)|https?://\S+|<[A-Za-z/][^>]*>|\*\*+|~~|<image>)"
    rf"|(?P<func>(?:min|max|gcd|lcm)(?=\s*[({{\\]))"
    rf"|(?P<word>[A-Za-z]{{2,}}(?:['’-][A-Za-z]+)*'?|[A-Za-z]['’][A-Za-z]+|-[A-Za-z]{{2,}}(?:-[A-Za-z]+)*)"
    rf"|(?P<cmd>{CMD}(?:\{{(?:[^{{}}]|\{{[^{{}}]*\}})*\}})*{SUF}*)"
    rf"|(?P<var>[A-Za-z]{SUF}*'*)"
    rf"|(?P<num>\d{{1,3}}(?:,\d{{3}})+|\d+(?:\.\d+)?{SUF}*)"
    rf"|(?P<dots>\.\.\.)"
    rf"|(?P<op>[+*/=<>≤≥≦≧≠×−|-])"
    rf"|(?P<open>[(\[{{])|(?P<close>[)\]}}]{SUF}*)"
    rf"|(?P<comma>,)|(?P<ws>[ \t]+)|(?P<other>.)",
    re.S,
)
MATHY = {"func", "cmd", "var", "num", "dots", "op", "open", "close", "comma"}
OPERAND = {"var", "num", "close", "cmd"}
REL = re.compile(r"^\\(?:leq?|geq?|neq?|lt|gt|eq|times|cdot|div|bmod|pmod|oplus|in|to|equiv)\b")


def words(tex):
    t = re.sub(r"\\(?:text|mathrm|textrm|texttt|textbf|operatorname|mathbf|mathtt|textit|mbox|hbox|rm)\s*\{[^}]*\}", "", tex)
    t = re.sub(r"\\[A-Za-z]+", " ", t)
    return [w for w in re.findall(r"[A-Za-z]{2,}", t) if w not in FUNCS]


def balanced(tex):
    stack = []
    for c in re.sub(r"\\[{}]", "", tex):
        if c in "([{":
            stack.append(c)
        elif c in ")]}" and (not stack or stack.pop() + c not in ("()", "[]", "{}", "[)", "(]")):
            return False
    return not stack


def bad(tex):
    ws = words(tex)
    return any(re.search(r"[a-z]", w) for w in ws) or not balanced(tex)


def wrap(line, singles):
    toks = [(m.lastgroup, m.group(0)) for m in TOKEN.finditer(line)]
    out, i = [], 0
    while i < len(toks):
        if toks[i][0] not in MATHY:
            out.append(toks[i][1])
            i += 1
            continue
        j = i
        while j < len(toks) and (toks[j][0] in MATHY or (toks[j][0] == "ws" and j + 1 < len(toks) and toks[j + 1][0] in MATHY)):
            j += 1
        out.append(emit(toks[i:j], singles))
        i = j
    return "".join(out)


def emit(run, singles):
    """一段连续的数学记号：在不成对的括号和「操作数 空格 操作数」处切开，每一小段再决定包不包。"""
    parts, cur, depth = [], [], []
    match = {}
    for k, (g, _) in enumerate(run):
        if g == "open":
            depth.append(k)
        elif g == "close" and depth:
            o = depth.pop()
            match[o] = k
            match[k] = o
    for k, (g, t) in enumerate(run):
        lone = g in ("open", "close") and k not in match
        prev = next((x for x in reversed(cur) if x[0] != "ws"), None)
        gap = bool(cur) and cur[-1][0] == "ws"
        clash = gap and prev and prev[0] in OPERAND and not REL.match(prev[1]) and g in ("var", "num", "open", "func") 
        if lone or clash:
            parts.append(cur)
            cur = []
            if lone:
                parts.append([(g, t)])
                continue
        cur.append((g, t))
    parts.append(cur)
    return "".join(piece(p, singles) for p in parts)


def piece(p, singles):
    raw = "".join(t for _, t in p)
    a, b = 0, len(p)
    while a < b and (p[a][0] in ("ws", "comma", "dots") or (p[a][0] == "op" and p[a][1] not in "-−|") or (p[a][0] == "op" and a + 1 < b and p[a + 1][0] == "ws")):
        a += 1
    while b > a and (p[b - 1][0] in ("ws", "comma", "dots") or (p[b - 1][0] == "op" and p[b - 1][1] != "|")):
        b -= 1
    core = p[a:b]
    if not core:
        return raw
    # 正文里的花括号是集合，不是 LaTeX 的分组
    text = "".join("\\{" if (g, t) == ("open", "{") else "\\" + t if g == "close" and t[0] == "}" else t for g, t in core)
    kinds = [g for g, _ in core if g != "ws"]
    outer = core[0][0] == "open" and core[-1][0] == "close"
    strong = any(g in ("cmd", "func") or (g in ("var", "num", "close") and re.search(r"[_^]", t)) for g, t in core)
    solid = [x for x in core if x[0] != "ws"]
    linked = any(
        solid[k][0] == "op" and solid[k][1] != "|" and 0 < k < len(solid) - 1 and solid[k - 1][0] in OPERAND and solid[k + 1][0] in OPERAND | {"open", "func", "dots"} | ({"op"} if solid[k][1] in "=<>" else set())
        for k in range(len(solid))
    )
    pair = outer and "comma" in kinds and any(g == "var" for g in kinds)  # 坐标 (x, y)
    single = len(core) == 1 and core[0][0] == "var" and text in singles
    if not (strong or linked or pair or single) or not balanced(text) or (kinds.count("op") and text.count("|") % 2):
        return raw
    # 「(…)」整个包在括号里而里面是说明文字的，已经被单词切开；这里剩下的都是式子
    head = "".join(t for _, t in p[:a])
    tail = "".join(t for _, t in p[b:])
    text = re.sub(r"(?<![\\A-Za-z])(min|max|gcd)(?=\s*[({\\])", r"\\\1", text)
    text = re.sub(r"\s*\*\s*", r" \\times ", text) if "*" in text else text
    return f"{head}${text}${tail}"


FIGURE = "*(Figure: see the original problem.)*"


def trim(line):
    """洛谷的写法「$ x $」：公式两边带空格，页面不认；去掉空格。只处理 `$` 成对、里面没有中文的。"""
    parts = re.split(r"(`[^`]*`)", line)
    if "".join(p for p in parts if not p.startswith("`")).count("$") % 2 or "$$" in line:
        return line
    out, inside = [], False
    for p in parts:
        if p.startswith("`"):
            if inside:
                return line
            out.append(p)
            continue
        bits = p.split("$")
        for k, b in enumerate(bits):
            if k:
                inside = not inside
                out.append("$")
            if inside:
                if re.search(r"[\u4e00-\u9fff]", re.sub(r"\\(?:text|mbox)\{[^}]*\}", "", b)) or not b.strip():
                    return line
                b = re.sub(r"\\$", r"\\ ", b.strip())
            out.append(b)
    return "".join(out)


def trim_all(md):
    out, fence, n = [], False, 0
    for line in md.split("\n"):
        if line.lstrip().startswith("```"):
            fence = not fence
        new = trim(line) if not fence and re.search(r"\$ | \$", line) else line
        n += new != line
        out.append(new)
    return "\n".join(out), n


def fix(md):
    out, fence, n = [], False, 0
    for line in md.split("\n"):
        if line.lstrip().startswith("```"):
            fence = not fence
        if not fence and re.search(r"<\$?image>\$?", line):  # 数据集丢了图，只留下占位符
            line = re.sub(r"<\$?image>\$?", FIGURE, line)
            n += 1
        if fence or "$" not in line or "$$" in line:
            out.append(line)
            continue
        code = re.sub(r"`[^`]*`", "", line)
        spans = SPAN.findall(code)
        if not any(bad(s) for s in spans):
            out.append(line)
            continue
        singles = {s for s in spans if re.fullmatch(r"[A-Za-z]", s)}
        bare = "".join(p if p.startswith("`") else p.replace("$", "") for p in re.split(r"(`[^`]*`)", line))
        lead = re.match(r"^\s*(?:[-*] |>\s*)?", bare).group(0)
        new = lead + wrap(bare[len(lead) :], singles)
        n += new != line
        out.append(new)
    return "\n".join(out), n


if __name__ == "__main__":
    dry = "--dry" in sys.argv
    files = lines = 0
    for f in sorted(glob.glob("content/oj/problems/*/problem.json")):
        d = json.load(open(f, encoding="utf-8"))
        n = 0
        for key, steps in (("statement", (trim_all,)), ("statementEn", (trim_all, fix))):
            old = md = d.get(key) or ""
            for step in steps:
                md, k = step(md)
                n += k
            if dry and md != old:
                for a, b in zip(old.split("\n"), md.split("\n")):
                    if a != b:
                        print(f"{d['id']} {key}\n  - {a}\n  + {b}")
            if md != old:
                d[key] = md
        if n:
            files += 1
            lines += n
            if not dry:
                open(f, "w", encoding="utf-8").write(json.dumps(d, ensure_ascii=False, indent=2) + "\n")
    print(f"{files} 题、{lines} 行")
