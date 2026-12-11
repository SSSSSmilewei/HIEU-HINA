#!/usr/bin/env python3
"""生成 CSAPP Data Lab 作业包（content/oj/assignments/csapp/datalab/assignment.json）。

12 道官方原题（bitXor、tmin、isTmax、allOddBits、negate、isAsciiDigit、conditional、
isLessOrEqual、logicalNeg、howManyBits、floatScale2、floatFloat2Int），判题方式 ctest：
学员改 bits.c，与只读判题驱动 btest_hiana.c 一起编译运行。
期望输出（cases[].output）先留空，由 verify_assignments.ts 用参考解
（.staging/csapp-refs/datalab/bits.c，不进仓库）实跑回填；参考解不写入本仓库。

运行：python3 scripts/courses/csapp/gen_datalab.py
"""
import json
import os

ROOT = os.path.join(os.path.dirname(__file__), "../../../content/oj/assignments/csapp/datalab")

# (id, 中文名, 中文名 zh 描述里的函数签名, en 标题, 知识点链接的讲次, hints)
PUZZLES = [
    ("bitXor", "bitXor：只用 ~ 和 & 实现异或", "x ^ y", "bitXor: x^y using only ~ and &", ("lec02", "lec03"), [
        "用德摩根律把「或」化成「与非」：x | y = ~(~x & ~y)。",
        "异或的定义式：x ^ y = (x | y) & ~(x & y)，两个「与非」就能拼出 x | y。",
        "答案形如 A & B：A 用 ~x 和 ~y 表示「至少一位是 1」，B 表示「不同时是 1」。",
    ]),
    ("tmin", "tmin：返回最小补码整数", "最小补码整数", "tmin: return the minimum two's complement integer", ("lec02",), [
        "32 位补码里，最小值的位模式只有一个位是 1。",
        "这个 1 在最高位（第 31 位）。",
        "把 1 左移 31 位即可，四个操作符绰绰有余。",
    ]),
    ("isTmax", "isTmax：识别补码最大值", "x 是 0x7FFFFFFF 时返回 1，否则 0", "isTmax: 1 if x is the two's-complement maximum", ("lec02", "lec03"), [
        "Tmax 的关键性质：~x == x + 1（Tmin 与 Tmax 互为取反）。",
        "x = -1 也满足这条等式（~(-1) = 0 = -1 + 1），需要用 x+1 是否为 0 排除。",
        "令 xp = x + 1；结果 = !(~x ^ xp) & !!xp。",
    ]),
    ("allOddBits", "allOddBits：所有奇数位是否全为 1", "所有奇数位全为 1 返回 1", "allOddBits: 1 if all odd-numbered bits are set", ("lec02", "lec03"), [
        "先构造掩码 0xAAAAAAAA；它就是「全部奇数位为 1」。",
        "常量只能用 0–255：用 0xAA 和移位、按位或把掩码拼出来。",
        "x 的奇数位全为 1 ⇔ (x & mask) == mask ⇔ !((x & mask) ^ mask)。",
    ]),
    ("negate", "negate：补码取负", "返回 -x", "negate: return -x", ("lec02", "lec03"), [
        "由补码定义：-x = ~x + 1。",
        "加一用 + 就行，五个操作符的限制很宽松。",
        "return ~x + 1; 就是全部。",
    ]),
    ("isAsciiDigit", "isAsciiDigit：判断 ASCII 数字", "0x30 <= x <= 0x39 时返回 1", "isAsciiDigit: 1 for ASCII codes of digits '0'..'9'", ("lec03",), [
        "把条件拆成两半：高 28 位必须是 0x3（即 x >> 4 == 3），低 4 位必须不超过 9。",
        "前半用 !((x >> 4) ^ 0x3)；后半对 t = x & 0xF 判断 t - 10 < 0（负数符号位为 1）。",
        "t - 10 可以写成 t + ~9；右移 31 位取符号位再 & 1。",
    ]),
    ("conditional", "conditional：三目运算符", "等价于 x ? y : z", "conditional: same as x ? y : z", ("lec03",), [
        "不能用 ?: 与比较，先把 x 归一成「全 1」或「全 0」的掩码 m。",
        "m = ~!!x + 1（x 非零时 m 全 1，x 为 0 时 m 为 0）。",
        "结果 = (m & y) | (~m & z)。",
    ]),
    ("isLessOrEqual", "isLessOrEqual：小于等于比较", "x <= y 时返回 1", "isLessOrEqual: 1 if x <= y", ("lec03",), [
        "直接算 y - x 会在异号时溢出，必须分情况。",
        "先看两个符号位 sx、sy：符号不同（sx ^ sy）时 x <= y 就等价于 x 是负数；符号相同时 y - x 不会溢出。",
        "同号时看 (y + ~x + 1) 的符号位：非负即 x <= y。两支结果按 sx ^ sy 选择。",
    ]),
    ("logicalNeg", "logicalNeg：不用 ! 实现逻辑非", "x 为 0 返回 1，否则 0（不许用 !）", "logicalNeg: implement ! without using !", ("lec03",), [
        "0 的特殊性：x 和 -x 的符号位都还是 0；任何非零值至少有一个符号位是 1。",
        "-x = ~x + 1；把 x | (~x + 1) 右移 31 位得到「x 非零」的标记。",
        "最后把标记取反（^ 1 或 & 1 后翻转）就是逻辑非。",
    ]),
    ("howManyBits", "howManyBits：补码最少需要几位", "用补码表示 x 至少需要的位数", "howManyBits: minimum bits to represent x in two's complement", ("lec02", "lec03"), [
        "负数先翻成 ~x：问题统一为「y 的最高位 1 在第几位」，再加 1 位符号位（0 和 -1 单独是 1 位）。",
        "二分查找最高位：先看高 16 位有没有 1，再看 8、4、2、1，把每段的结果（0 或 1）左移回正确的权重累加。",
        "b16 = (!!(y >> 16)) << 4 之后 y >>= b16，对 8、4、2、1 重复；最后 b16+b8+b4+b2+b1+b0+1。",
    ]),
    ("floatScale2", "floatScale2：浮点乘二", "返回 2*f 的位级表示", "floatScale2: bit-level equivalent of 2*f", ("lec04",), [
        "按 exp 分三类：exp == 0xFF（NaN/Inf，原样返回）、exp == 0（非规格化，frac 左移一位）、规格化（exp + 1）。",
        "非规格化左移可能把 1 挤进 exp 位，正好变成最小的规格化数，这是 IEEE 的刻意设计，不用特判。",
        "规格化 exp + 1 后若到 0xFF，返回带原符号的无穷大。",
    ]),
    ("floatFloat2Int", "floatFloat2Int：浮点转整数", "返回 (int)f 的位级表示（向零取整）", "floatFloat2Int: bit-level equivalent of (int)f", ("lec04",), [
        "NaN、无穷以及超出 int 范围的统一返回 0x80000000u；|f| < 1（含全部非规格化）返回 0。",
        "把尾数还原成整数：mant = (uf & 0x7FFFFF) | 0x800000（隐含的 1 放到第 23 位），再按 e = exp - 127 对齐。",
        "e <= 23 右移 23 - e，e > 23 左移 e - 23（e 最大 30，不会丢位）；最后按符号位取负。",
    ]),
]


def main():
    problems = []
    for pid, zh_title, sig, en_title, lecs, hints in PUZZLES:
        zh_lecs = "、".join(f"第 {l.replace('lec', '')} 讲" for l in lecs)
        en_desc = en_title.split(": ", 1)[1]
        statement = (
            f"官方 Data Lab 原题。实现函数 `{pid}`（{sig}），只允许修改 `bits.c` 中对应函数的函数体。\n\n"
            f"约束、允许的运算符与操作数上限都写在 `bits.c` 里该函数的注释中（与官方 handout 一致）："
            f"整数题禁用一切控制结构与 `!` `&&` `||` 比较等未列出的运算符、常量只许 0–255；"
            f"浮点题允许 `if`/`while` 与全部整数运算，但仍禁止浮点类型与函数调用。\n\n"
            f"判题（`btest_hiana.c`，只读）：先扫描该题函数体做合法性检查（禁用运算符 / 控制结构 / 大常量 / 超出操作数上限都会判 **ILLEGAL**），"
            f"再以固定边界值与确定性随机值调用你的函数，与标准行为逐行比对。公开用例可见，「提交」时另跑一批隐藏的扩展随机用例。"
        )
        statement_en = (
            f"Original Data Lab puzzle. Implement `{pid}` ({en_desc}) by editing the matching function in `bits.c`.\n\n"
            f"The constraints, legal operators and max-op counts are in the comment above the function in `bits.c` (same as the official handout): "
            f"integer puzzles ban all control constructs, non-listed operators and constants above 255; "
            f"the two float puzzles may use if/while and all integer operations but no floating types or calls.\n\n"
            f"Judging (`btest_hiana.c`, read-only): the driver first scans the function body for legality (banned operators / control constructs / "
            f"large constants / exceeding the op budget → **ILLEGAL**), then runs a fixed battery of edge and deterministic random inputs and "
            f"compares line by line. Submitting additionally runs a hidden extended battery."
        )
        problems.append({
            "id": pid.lower(),  # schema 要求小写；驱动参数仍用官方 camelCase 名
            "title": zh_title,
            "titleEn": en_title,
            "kind": "function",
            "languages": ["c"],
            "difficulty": "easy" if pid in ("bitXor", "tmin", "negate", "allOddBits") else ("medium" if pid in ("isTmax", "isAsciiDigit", "conditional", "floatScale2", "logicalNeg", "isLessOrEqual") else "hard"),
            "source": "https://csapp.cs.cmu.edu/3e/datalab.html",
            "license": "题目 © Randal E. Bryant、David R. O'Hallaron（CS:APP Data Lab self-study handout，csapp.cs.cmu.edu/3e）；站内判题驱动由海纳协会编写。仅限本校非商业学习交流使用。",
            "statement": statement,
            "statementEn": statement_en,
            "editable": ["bits.c"],
            "focus": {"file": "bits.c", "symbol": pid},
            "tests": {
                "kind": "ctest",
                "testFiles": ["btest_hiana.c"],
                "cflags": ["-O2", "-fwrapv", "-Wall"],
                "cases": [
                    {"input": "", "output": "", "args": [pid]},
                    {"input": "", "output": "", "args": [pid, "extra"], "hidden": True},
                ],
                "compare": "exact",
            },
            "timeMs": 2000,
            "memoryMb": 256,
            "knowledge": [{"label": f"CSAPP {zh_lecs}（站内讲义）", "href": f"/courses/csapp/learn/{lecs[0]}"}],
            "hints": hints,
            "tags": ["位运算", "CSAPP"],
        })

    assignment = {
        "format": "hiana-assignment@1",
        "course": "csapp",
        "id": "datalab",
        "title": "Data Lab：位运算谜题（12 道官方原题，站内判题）",
        "semester": "fa15",
        "language": "zh",
        "source": "https://csapp.cs.cmu.edu/3e/datalab.html",
        "license": "题目 © Randal E. Bryant、David R. O'Hallaron（CS:APP Data Lab，卡内基梅隆大学；self-study 发放见 csapp.cs.cmu.edu/3e/labs.html）；站内判题驱动 btest_hiana.c 由海纳协会按官方规则改编实现。仅供本校非商业学习交流使用。",
        "item": "datalab",
        "repoDir": "lab/datalab",
        "intro": (
            "这是 CMU 15-213 的第一个实验：12 道「不许用语言本身的运算、只许用位运算」的谜题，全部是官方 Data Lab 原题。"
            "在线编辑 `bits.c` 逐题实现；每道题的规则（允许的运算符、操作数上限、禁用的结构）写在函数上方的注释里，与官方 handout 一致。\n\n"
            "**判题分两部分**：先做合法性检查（相当于官方的 dlc：用错运算符、用控制结构、常量超过 0xFF、超出操作数上限都会判 ILLEGAL），"
            "再做正确性检查（相当于官方的 btest：边界值 + 魔法值 + 确定性随机值，与标准行为比对；提交时有隐藏的扩展用例）。\n\n"
            "官方原版还需要跑 BDD 形式化验证，站内判题没有这一步；`floatPower2` 因官方用例要穷举 2^32 个值、站内不收录，其余 12 题全收。"
            "每题卡住时点开三级提示（方向 → 关键一步 → 伪代码）。"
        ),
        "problems": problems,
    }
    os.makedirs(ROOT, exist_ok=True)
    with open(os.path.join(ROOT, "assignment.json"), "w", encoding="utf8") as f:
        json.dump(assignment, f, ensure_ascii=False, indent=1)
    print(f"datalab assignment.json 已生成：{len(problems)} 题")


if __name__ == "__main__":
    main()
