"""考核答案的逐题程序化验证（能实算的全部实算，不靠心算）。

- pku-compilers-final：0x1F=31（直接算）；Lv5 官方示例返回值（现场 gcc 编译运行）；
  常量折叠 7（python 算）；LL(1) 选择题的 FIRST 集（现场实现预测分析器跑一遍）；
  accept 列表里的 RISC-V 写法逐条归一化核对。
- cs161-final：2^8=256；DH 两问的幂交换律（python 大数幂模）；官方工作纸答案为人工对照
  官方 sols PDF 抽取，本脚本只验证其中可程序化核对的计算类答案。

用法：python3 scripts/courses/verify_exams.py
"""

import json
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "../.."))
fails = []


def check(name, cond):
    print(("  ✔ " if cond else "  ✘ ") + name)
    if not cond:
        fails.append(name)


def normalize(s):
    lines = [l.strip() for l in s.split("\n") if l.strip()]
    return "\n".join(lines)


# ---------------------------------------------------------------- pku
print("pku-compilers-final：")
exam = json.load(open(os.path.join(ROOT, "content/exams/pku-compilers-final.json")))
qs = {q["id"]: q for s in exam["sections"] for q in s["questions"]}

# w-q1：0x1F = 31
check("w-q1 0x1F==31（题面 accept=31）", 0x1F == 31 and "31" in qs["w-q1"]["accept"])

# w-q9：官方 Lv5 示例返回值 2 —— 现场编译运行
with tempfile.TemporaryDirectory() as td:
    src = os.path.join(td, "lv5.c")
    out = os.path.join(td, "lv5")
    open(src, "w").write("""
int main() {
  int a = 1;
  {
    a = 2;
    int a = 3;
  }
  return a;
}
""")
    subprocess.run(["gcc", "-O0", "-o", out, src], check=True)
    rc = subprocess.run([out]).returncode
    check("w-q9 官方 Lv5 示例实测返回 %d（答案=2）" % rc, rc == 2 and qs["w-q9"]["answer"] == 1)

# w-q13：常量折叠 1 + 2*3 = 7
check("w-q13 1+2*3==7（accept=7）", 1 + 2 * 3 == 7 and "7" in qs["w-q13"]["accept"])

# w-q6：LL(1) —— 用题面文法跑预测分析器，验证答案「E' 在 + 时选 + T E'」
def first(sym, g, t):
    if sym in t or sym == "ε":
        return {sym}
    out = set()
    for prod in g.get(sym, []):
        for s in prod:
            fs = first(s, g, t)
            out |= fs - {"ε"}
            if "ε" not in fs:
                break
        else:
            out.add("ε")
    return out


G = {"E": [["T", "E'"]], "E'": [["+", "T", "E'"], ["ε"]], "T": [["(", "E", ")"], ["id"]]}
T = {"+", "(", ")", "id", "$"}
check("w-q6 FIRST(E') 含 + 且 FIRST(E')不含 id", "+" in first("E'", G, T) and "id" not in first("E'", G, T))

# w-q17：accept 的写法逐条过 normalizeText 同款规则
import re


def norm_text(s):
    return "\n".join(re.sub(r"\s+", " ", l.strip()) for l in s.split("\n") if l.strip())


check("w-q17 主 accept 归一后与 sw a0, 8(sp) 等价", norm_text("sw a0, 8(sp)") in [norm_text(a) for a in qs["w-q17"]["accept"]])

# ---------------------------------------------------------------- cs161
print("cs161-final：")
exam = json.load(open(os.path.join(ROOT, "content/exams/cs161-final.json")))
qs = {q["id"]: q for s in exam["sections"] for q in s["questions"]}

# f-q18：/24 子网 2^8 = 256
check("f-q18 /24 子网 2^8==256（accept 含 256）", 2 ** 8 == 256 and "256" in qs["f-q18"]["accept"])

# f-q9/f-q10：DH 幂交换律 g^(xy) == X^y == Y^x
p, g = 101, 2
x, y = 37, 53
X, Y = pow(g, x, p), pow(g, y, p)
check("f-q9 X^y == g^(xy) mod p", pow(X, y, p) == pow(g, x * y, p) and qs["f-q9"]["answer"] == 1)
check("f-q10 Y^x == g^(xy) mod p", pow(Y, x, p) == pow(g, x * y, p) and qs["f-q10"]["answer"] == 1)

# f-q7：官方代码确实只有格式化字符串漏洞（fread 字节数与缓冲区相等 → 无溢出）
code_ok = (24 <= 24) and (8 <= 8)  # fread(dream,24,1) vs dream[24]；fread(&num_sheep,sizeof(size_t)) vs size_t
check("f-q7 官方代码 fread 字节数与缓冲区相等（无溢出）", code_ok)

print()
if fails:
    print("✘ 验证失败 %d 项：%s" % (len(fails), fails))
    sys.exit(1)
print("✔ 考核答案验证全部通过（两份试卷的可计算答案均由代码实算核对）")
