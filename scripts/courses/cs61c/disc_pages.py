"""讨论课页面生成器：把官方 fa26 练习册（预习自测 + 答案）转成站内英文页 content/courses/cs61c/discNN.md。

页面结构：英文版权声明 → Precheck（官方原文选录，逐题折叠官方答案）→ 练习册指引（手写的选题要点）。
中文 .md 由 translate.py 生成；完整官方 PDF（练习册、预习自测、参考答案）挂在条目链接里。
disc04 官方没有发布预习自测答案 PDF，它的 precheck 只收录题目、答案由海纳协会核对后写在折叠里（标注）。

用法（在仓库根目录）：python3 scripts/courses/cs61c/disc_pages.py
数据来源（缓存 .staging/course-cache/cs61c/pdfs/，不进仓库）：
- discNN-pre.txt / discNN-pre-sols.txt：pdftotext -layout 的官方预习自测与答案。
"""

import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "../../.."))
PDFS = os.path.join(ROOT, ".staging/course-cache/cs61c/pdfs")
OUT = os.path.join(ROOT, "content/courses/cs61c")

# 条目标题（course.json 里的 discNN 标题）
TITLES = {
    1: ("数的表示", "Number Representation"),
    2: ("C 语言与内存管理", "C & Memory Management"),
    3: ("C 语言、浮点数、IEC 前缀", "C, Floating Point, IEC Prefixes"),
    4: ("RISC-V", "RISC-V"),
    5: ("RISC-V 调用约定", "RISC-V Calling Convention"),
    6: ("指令翻译、CALL", "Instruction Translation, CALL"),
    7: ("布尔代数、同步数字系统、有限状态机", "Boolean Algebra, SDS, FSM"),
    8: ("数据通路", "Datapath"),
    9: ("流水线、冒险", "Pipelining, Hazards"),
    10: ("缓存", "Caches"),
    11: ("并行", "Parallelism"),
    12: ("并行（续）、虚拟内存", "More Parallelism, VM"),
    13: ("虚拟内存", "Virtual Memory"),
}

# 手写的练习册指引（每节 3–5 行，讲官方 worksheet 的主题和值得先做的题）
NOTES_EN = {
    1: "The full worksheet drills radix conversion (binary/hex/decimal), two's complement ranges and overflow, and bias notation. Start with 2.1–2.2 (conversions), then the overflow exercises; the official solutions PDF steps through every answer.",
    2: "The full worksheet covers C pointers and memory diagrams, malloc/free pairing, and stack vs heap. The memory-drawing exercises are the exam blueprint; do them on paper before opening the solutions.",
    3: "The full worksheet adds IEEE 754 encoding (sign/exponent/mantissa, denormals, infinities, NaN) and IEC binary prefixes (KiB vs KB). Encode a few floats by hand, then check against the official solutions.",
    4: "The full worksheet translates C loops and functions to RISC-V and back, then asks you to trace register values. Keep the official Reference Card open; the solutions show idiomatic register usage.",
    5: "The full worksheet walks through prologue/epilogue, caller- vs callee-saved registers, and stack frames with breakpoints; then argument passing with structs and arrays. Trace the register values at each breakpoint before unfolding the official solutions.",
    6: "The full worksheet builds the two-pass assembler by hand: symbol tables, resolving labels, and relocations, plus linker/loader ordering questions.",
    7: "The full worksheet drills boolean algebra simplification (De Morgan's, identities), truth tables to expressions, combinational building blocks, and FSM state transition diagrams.",
    8: "The full worksheet adds R/I/S/B/U/J-type datapath routing questions, control-signal tables, and single-cycle timing.",
    9: "The full worksheet is pipeline diagrams (instructions x cycles), stall/forward detection in instruction sequences, and control-hazard flushing cost.",
    10: "The full worksheet drills address breakdown (tag/index/offset), hit/miss classification, LRU replacement, and write policies; the memory-hierarchy word problems are the exam favorite.",
    11: "The full worksheet covers Amdahl's law, SIMD vectorization opportunities, OpenMP correctness (races, reductions), and cache-coherence basics.",
    12: "The full worksheet mixes more parallelism (locks, atomic operations) with the first virtual-memory questions: page tables and address translation.",
    13: "The full worksheet is page-table walks, TLB hits and misses, multi-level page tables, and the cost model of page faults.",
}

# disc04 官方没有 pre-sols，答案由协会核对（True/False + 一句依据）
DISC04_ANSWERS = {
    1: ("True", "RISC-V assembly is just text; the assembler translates each instruction into exactly one 32-bit machine instruction."),
    2: ("False", "In a 5-stage pipeline, the second instruction is fetched one cycle after the first: the pipeline overlaps the two instructions in different stages, so the second instruction completes one cycle after the first."),
    3: ("True", "Each instruction is encoded in exactly 32 bits of machine code, regardless of how long its assembly text is."),
}

HEADER_NO_PRE = None  # disc01-03 的预习自测编号从 1.1 起，各文件一致


def read(n, suffix):
    p = os.path.join(PDFS, f"disc{n:02d}{suffix}.txt")
    return open(p, encoding="utf8").read() if os.path.exists(p) else None


def clean_lines(text):
    """去掉页眉页脚和页码，返回行列表。"""
    out = []
    for line in text.split("\n"):
        s = line.rstrip()
        if re.match(r"^\s*CS61C", s) or re.match(r"^\s*Fall 2026", s) or re.match(r"^\s*\d+\s*$", s):
            continue
        if re.match(r"^\s*\x0c", s):
            continue
        out.append(s)
    return out


def parse_items(text):
    """按编号（1.1、1.2……）切条目，返回 [(num, text)]。小节标题（如 "2 Lost in Translation"）作为条目结束标志。"""
    items = []
    cur = None
    for line in clean_lines(text):
        if re.match(r"^\s{0,8}\d+\s{2,}[A-Z]", line):  # 小节标题
            if cur:
                items.append(cur)
            cur = None
            continue
        m = re.match(r"^\s{0,6}(\d+\.\d+)\s+(.*)$", line)
        if m:
            if cur:
                items.append(cur)
            cur = [m.group(1), m.group(2).strip()]
        elif cur is not None:
            t = line.strip()
            if t and not re.match(r"^\s*-\s*$", t):
                cur[1] += " " + t
        # 章节标题等未编号行跳过
    if cur:
        items.append(cur)
    return [(n, re.sub(r"\s+", " ", t).strip()) for n, t in items]


def parse_solutions(text):
    """解析答案 PDF：条目号 → (判断, 解释)。答案以 Answer: True./False. 或叙述开头。

    答案正文在出现下一个小节标题（如 "2 Understanding T/I/O"）或过长时截断：
    这些 PDF 在条目之间夹了大段讲解，选编页里放前 1000 字符即可，完整推理看官方 PDF。
    """
    sols = {}
    cur = None
    buf = []
    for line in clean_lines(text):
        m = re.match(r"^\s{0,6}(\d+\.\d+)\s", line)
        if m:
            if cur:
                sols[cur] = " ".join(buf)
            cur, buf = m.group(1), [line.strip()]
        elif cur is not None:
            buf.append(line.strip())
    if cur:
        sols[cur] = " ".join(buf)
    out = {}
    for num, txt in sols.items():
        t = re.sub(r"\s+", " ", txt).strip()
        verdict = None
        m = re.search(r"Answer:\s*(True|False)\b\.?", t)
        if m:
            verdict = m.group(1)
        else:
            # 有的答案 PDF 先复述题目再给判定：「……direct-mapped cache. True. A direct-mapped……」
            m = re.search(r"(?:^|[\.\?\)]\s)(True|False)\.\s", t)
            if m:
                verdict = m.group(1)
        body = t
        m2 = re.search(r"Answer:\s*(?:True|False)\.?\s*(.*)$", t)
        if m2:
            body = m2.group(1)
        elif verdict:
            m3 = re.search(r"(?:^|[\.\?\)]\s)" + verdict + r"\.\s(.*)$", t)
            body = m3.group(1) if m3 else ""
        # 截断：下一个小节标题（"2 Understanding T/I/O"）开始就是讲解材料，不属于本题答案
        m3 = re.search(r"\s\d+\s+(?:[A-Z][a-z]+ ){0,3}[A-Z][a-z]", body)
        if m3 and m3.start() > 200:
            body = body[:m3.start()]
        if len(body) > 1000:
            body = body[:1000].rsplit(" ", 1)[0] + " … (full reasoning in the official solutions PDF)"
        out[num] = (verdict, body)
    return out


def build_page(n):
    zh_title, en_title = TITLES[n]
    # disc04 官方「预习自测」PDF 是纯阅读材料（没有题目），选编改用它的练习册 + 官方解答
    if n == 4:
        pre = read(n, "")
        sols = read(n, "-sols")
        section_label = "Worksheet"
        intro_line = (
            "The official precheck PDF for this discussion is reading material only (RISC-V instruction "
            "tables, no questions), so this page selects problems from the official worksheet instead, with "
            "the official solutions folded in."
        )
    else:
        pre = read(n, "-pre")
        sols = read(n, "-pre-sols")
        section_label = "Precheck"
        intro_line = None
    items = parse_items(pre) if pre else []
    solmap = parse_solutions(sols) if sols else {}

    lines = [
        f"# Discussion {n}: {en_title} — Worksheet (selected)",
        "",
        "> This page is a selection from the official UC Berkeley CS61C (Fall 2026) Discussion "
        f"{n} materials, transcribed by the HINA Association for in-site study: the precheck with the "
        "official answers, plus a guide to the official worksheet. The complete official PDFs "
        "(worksheet, precheck, and solutions) are linked from this entry. © UC Berkeley CS61C course "
        "staff; for internal, non-commercial study use within our school only. The Chinese translation "
        "of this page is machine-assisted; in case of any discrepancy the English original prevails. "
        "Formatting of code snippets, tables and memory diagrams is simplified here—work from the "
        "official PDFs linked from this entry.",
        "",
        f"## {section_label} — {en_title} (official)",
        "",
    ]
    if intro_line:
        lines.append(intro_line)
        lines.append("")
    if not items:
        lines.append("*No numbered items were found in the official PDFs for this discussion.*")
    for num, text in items:
        lines.append(f"**{num}** {text}")
        lines.append("")
        if num in solmap and solmap[num][1]:
            verdict, body = solmap[num]
            verdict_str = f"**{verdict}.** " if verdict else ""
            lines.append("<details><summary>Official answer</summary>")
            lines.append("")
            lines.append(f"{verdict_str}{body}")
            lines.append("")
            lines.append("</details>")
        elif num in solmap:
            lines.append(f"<details><summary>Official answer</summary>\n\n{solmap[num][1] or '(see the official solutions PDF linked below)'}\n\n</details>")
        else:
            lines.append(f"<details><summary>Answer</summary>\n\nSee the official solutions PDF linked from this entry.\n\n</details>")
        lines.append("")
    lines.append("## The full worksheet")
    lines.append("")
    lines.append(NOTES_EN[n])
    lines.append("")
    lines.append("Do the precheck first without unfolding the answers, then work through the worksheet "
                 "from the official PDFs (worksheet + solutions) linked from this entry. The in-site "
                 "practice questions on this entry re-test the same points interactively.")
    return "\n".join(lines) + "\n"


def main():
    for n in range(1, 14):
        page = build_page(n)
        path = os.path.join(OUT, f"disc{n:02d}.md")
        open(path, "w", encoding="utf8").write(page)
        print(f"disc{n:02d}.md: {len(page)} bytes")


if __name__ == "__main__":
    main()
