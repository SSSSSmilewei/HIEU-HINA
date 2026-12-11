#!/usr/bin/env python3
"""修复 rnn.en.md 里「行首 $$ 行内公式」破坏分块结构的问题。

官方笔记的散文段落里，行内公式 $$...$$ 恰好折行落在行首（74/124/133/170/252/288 行）。
分块器（与前端 bilingual.ts 的 splitMdBlocks 一致）把任何以 $$ 开头的行当公式围栏，
于是把大段散文+图注吞进「数学锚点」——锚点原样拷贝，导致这些散文整段漏译，
且翻译检查器看不见（两侧锚点一致）。

修复：把这些接续行并回上一行（只动换行，不改任何字符）。重跑：
python3 scripts/courses/cs231n/fix_rnn_en.py
"""

import re

PATH = "content/courses/cs231/rnn.en.md"


def main() -> None:
    lines = open(PATH, encoding="utf8").read().split("\n")
    fixed = []
    i = 0
    joined = 0
    while i < len(lines):
        line = lines[i]
        if (
            i > 0
            and fixed
            and re.match(r"^ {0,3}\$\$", line)
            and not re.match(r"^ {0,3}\$\$\s*$", line)          # 不是纯围栏行
            and not re.match(r"^ {0,3}\$\$.+\$\$\s*$", line)     # 不是整行公式
            and fixed[-1].strip()                                 # 上一行是散文接续
            and not re.match(r"^ {0,3}(\$|```|#|>|-|\*|\||<)", fixed[-1])
        ):
            fixed[-1] = fixed[-1].rstrip() + " " + line.strip()
            joined += 1
        else:
            fixed.append(line)
        i += 1
    open(PATH, "w", encoding="utf8").write("\n".join(fixed))
    print(f"合并 {joined} 个行首公式接续行")
    # 自查：不再有以 $$ 开头的散文行
    bad = [n for n, l in enumerate(fixed, 1) if re.match(r"^ {0,3}\$\$", l)
           and not re.match(r"^ {0,3}\$\$\s*$", l) and not re.match(r"^ {0,3}\$\$.+\$\$\s*$", l)]
    assert not bad, bad
    print("自查通过：无行首公式散文行")


if __name__ == "__main__":
    main()
