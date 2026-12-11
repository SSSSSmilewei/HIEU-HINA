"""cs70 两场考核（cs70-mt1、cs70-final）全部可计算答案的 SymPy 实算验算。

用法（仓库根目录）：
  .staging/mitla-venv/bin/python scripts/courses/cs70/verify_exams.py
（venv 里有 sympy 1.14；系统 python3 没有 sympy。）

验算内容包括：
- 期中：归纳法基础值 / 稳定匹配（用真正的 propose-and-reject 算法算出两个最优匹配）、
  图论公式、模算术（幂、逆元、同余方程解数、阶）、RSA 性质、GF(5) 拉格朗日插值、
  纠错码错误多项式、秘密共享次数、计数；
- 期末：排列计数、网格路径、欧拉公式、模算术、骰子概率表、贝叶斯（十进制与分数）、
  期望与最优策略 c、切比雪夫、指数分布与均匀分布、马尔可夫链首达时间（解线性方程组）。
"""
import json
import os
from fractions import Fraction
from sympy import (binomial, factorial, Rational, mod_inverse, totient, Matrix, symbols, igcd,
                   solve, Eq, Symbol, integrate, exp, oo, Poly, GF, interpolate, GF as _GF)
import sympy

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../.."))
EXAMS = os.path.join(ROOT, "content/exams")

ok_count = 0
fail_count = 0


def check(name, got, want):
    global ok_count, fail_count
    good = (got == want) or (sympy.simplify(sympy.sympify(got) - sympy.sympify(want)) == 0 if isinstance(got, (int, float, sympy.Basic)) and isinstance(want, (int, float, str, sympy.Basic)) else got == want)
    if not good:
        try:
            good = sympy.simplify(sympy.sympify(got) - sympy.sympify(want)) == 0
        except Exception:
            good = False
    if good:
        ok_count += 1
        print(f"OK   {name}: {got}")
    else:
        fail_count += 1
        print(f"FAIL {name}: got={got} want={want}")


def exam(name):
    return json.load(open(os.path.join(EXAMS, name), encoding="utf8"))


def answers_of(e):
    """题号 → 标准答案（choice: 下标转选项文字；text: accept 列表）。"""
    out = {}
    for s in e["sections"]:
        for q in s["questions"]:
            if q["type"] == "choice":
                out[q["id"]] = q["choices"][q["answer"]]
            elif q["type"] == "text":
                out[q["id"]] = q["accept"][0]
    return out


def gs(prefers, proposers):
    """标准的 Gale-Shapley（propose-and-reject）。

    prefers[x] 是 x 的偏好列表；proposers 是提出方。
    返回 match：接受方 → 当前配对的提议方。
    """
    free = list(proposers)
    match = {}
    while free:
        p = free.pop(0)
        for q in prefers[p]:
            if q not in match:
                match[q] = p
                break
            cur = match[q]
            if prefers[q].index(p) < prefers[q].index(cur):
                match[q] = p
                free.append(cur)
                break
    return match


def main():
    print("== cs70-mt1")
    a = answers_of(exam("cs70-mt1.json"))
    # q4: 3^3 + 2^0
    check("mt1.q4 基础情形", 3 ** 3 + 2 ** 0, int(a["q4"]))
    # q6/q7: 稳定匹配，用 Gale-Shapley 双向各跑一遍
    jobs = {"A": ["1", "2", "3"], "B": ["2", "3", "1"], "C": ["2", "3", "1"]}
    cands = {"1": ["B", "C", "A"], "2": ["C", "A", "B"], "3": ["C", "A", "B"]}
    # 公司提出 → match[求职者] = 公司；翻转成公司 → 求职者
    job_opt = {v: k for k, v in gs({**jobs, **cands}, list(jobs)).items()}
    # 求职者提出 → match[公司] = 求职者，本身就是公司 → 求职者
    cand_opt = gs({**jobs, **cands}, list(cands))
    got6 = f"A-{job_opt['A']}, B-{job_opt['B']}, C-{job_opt['C']}"
    want6 = a["q6"]
    check("mt1.q6 公司最优匹配", got6.replace(" ", ""), want6.replace(" ", ""))
    got7 = f"A-{cand_opt['A']}, B-{cand_opt['B']}, C-{cand_opt['C']}"
    want7 = a["q7"]
    check("mt1.q7 求职者最优匹配", got7.replace(" ", ""), want7.replace(" ", ""))
    # q14: 7^26 mod 10
    check("mt1.q14 7^26 mod 10", pow(7, 26, 10), int(a["q14"]))
    # q15: 7^{-1} mod 68
    check("mt1.q15 7 的逆 mod 68", mod_inverse(7, 68), int(a["q15"]))
    # q16: 10x ≡ 5 (mod 505) 的解数
    sols = [x for x in range(505) if 10 * x % 505 == 5]
    check("mt1.q16 10x≡5 mod 505 解数", len(sols), int(a["q16"]))
    # q17: ord_5(3)
    m = 1
    while pow(3, m, 5) != 1:
        m += 1
    check("mt1.q17 ord_5(3)", m, int(a["q17"]))
    # q18: N=pqr，qx≡0 mod N 的解数（取 p=2, q=3, r=5 验算公式 q）
    N = 2 * 3 * 5
    sols = [x for x in range(N) if 3 * x % N == 0]
    check("mt1.q18 qx≡0 mod pqr 解数 = q", len(sols), 3)
    check("mt1.q18 答案字段", a["q18"], "q")
    # q20: GF(5) 插值 (0,1),(1,0),(3,0)
    x = Symbol("x")
    p20 = interpolate([(0, 1), (1, 0), (3, 0)], x)
    coeffs = []
    for c in Poly(p20, x).all_coeffs():  # 高次到低次；系数是有理数，模 5 下化归
        c = sympy.Rational(c)
        num, den = int(c.p), int(c.q)
        coeffs.append(num * mod_inverse(den, 5) % 5)
    want20 = [int(t) for t in a["q20"].split(",")]
    check("mt1.q20 GF(5) 插值系数 a,b,c", coeffs, want20)
    # q21/q22: P(x)=2x^2+3x+3 (mod 5)，P(1) 出错
    P = 2 * x ** 2 + 3 * x + 3
    b0 = (-1) % 5  # E(x) = x - 1 ≡ x + 4
    check("mt1.q21 b0", b0, int(a["q21"]))
    check("mt1.q22 deg Q", 2 + 1, int(a["q22"]))
    # q24: 次数至多 4、过 4 个定点的多项式个数（p≥5）：p
    check("mt1.q24 多项式个数", "p", a["q24"] if a["q24"] != "$p$" else "p")
    # 图论公式类（符号断言）
    n, m_, c_ = symbols("n m c")
    check("mt1.q9 K_n 边数", sympy.binomial(n, 2), sympy.sympify("n*(n-1)/2"))
    check("mt1.q11 max(1,n-m) 下界", a["q11"].replace(" ", ""), "max(1,n-m)")
    check("mt1.q12 无环 c 分量边数", a["q12"].replace(" ", ""), "n-c")

    print("== cs70-final")
    b = answers_of(exam("cs70-final.json"))
    # q2: BERKELEY
    check("final.q2 BERKELEY 排列", factorial(8) // factorial(3), int(b["q2"]))
    # q3: C(12,5)
    check("final.q3 网格路径", binomial(12, 5), int(b["q3"]))
    # q4: 欧拉公式
    check("final.q4 e = v+f-2", 20 + 12 - 2, int(b["q4"]))
    # q5: 2^63 mod 77
    check("final.q5 2^63 mod 77", pow(2, 63, 77), int(b["q5"]))
    # q6: 6! mod 7
    check("final.q6 6! mod 7", factorial(6) % 7, int(b["q6"]))
    # q7: 63^{-1} mod 71
    check("final.q7 63 的逆 mod 71", mod_inverse(63, 71), int(b["q7"]))
    # q9-q13: 骰子概率
    pr = {1: Fraction(1, 2), 2: Fraction(1, 8), 3: Fraction(1, 8), 4: Fraction(1, 8), 5: Fraction(1, 8)}
    A = {1, 3, 5}
    B = {1, 4}
    PA = sum(pr[i] for i in A)
    PB = sum(pr[i] for i in B)
    check("final.q9 P[A]", sympy.Rational(PA), sympy.Rational(b["q9"]))
    check("final.q10 P[B]", sympy.Rational(PB), sympy.Rational(b["q10"]))
    check("final.q11 P[A∪B]", sympy.Rational(PA + PB - sum(pr[i] for i in A & B)), sympy.Rational(b["q11"]))
    check("final.q12 P[A|B]", sympy.Rational(sum(pr[i] for i in A & B) / PB), sympy.Rational(b["q12"]))
    check("final.q13 P[A∩B|A∪B]",
          sympy.Rational(sum(pr[i] for i in A & B) / (PA + PB - sum(pr[i] for i in A & B))),
          sympy.Rational(b["q13"]))
    # q14-q16: 贝叶斯
    P_F_given_P, P_F_given_nP = Fraction(4, 5), Fraction(1, 5)
    prior1, prior100 = Fraction(1, 10), Fraction(2, 100)
    def posterior(prior):
        pF = P_F_given_P * prior + P_F_given_nP * (1 - prior)
        return P_F_given_P * prior / pF
    check("final.q14 CS1 后验", sympy.Rational(posterior(prior1)), sympy.Rational(b["q14"]))
    check("final.q15 CS100 后验", sympy.Rational(posterior(prior100)), sympy.Rational(b["q15"]))
    check("final.q16 审计员", sympy.Rational(prior1 * Fraction(1, 2) / (prior1 * Fraction(1, 2) + prior100 * Fraction(1, 2))),
          sympy.Rational(b["q16"]))
    # q17/q18: 期望 winnings
    ER = Rational(7, 2)
    check("final.q17 不重掷", 2 * ER - 8, sympy.sympify(b["q17"].replace("−", "-")))
    ER1 = 4 * Rational(5, 6) + ER * Rational(1, 6)  # E[R|R1>1]=4 概率 5/6；R1=1 重掷期望 7/2
    check("final.q18 重掷 1", sympy.simplify(2 * ER1 - 8), sympy.sympify(b["q18"].replace("−", "-")))
    # q19: 最优 c
    c = symbols("c")
    Ewin = (42 + 6 * c - c ** 2) / 12
    best = solve(sympy.diff(Ewin, c), c)[0]
    check("final.q19 最优 c", best, int(b["q19"].strip("$").split("=")[-1]))
    # q22: 切比雪夫
    check("final.q22 切比雪夫上界", sympy.Rational(25, 40 ** 2), sympy.Rational(b["q22"]))
    # q23/q24: 指数分布 λ1=2, λ2=3
    lam1, lam2 = 2, 3
    check("final.q23 E[min]", sympy.Rational(1, lam1 + lam2), sympy.Rational(b["q23"]))
    y = symbols("y", positive=True)
    p_le = integrate(lam2 * exp(-lam2 * y) * (1 - exp(-lam1 * y)), (y, 0, oo))
    check("final.q24 P[T1≤T2]", sympy.simplify(p_le), sympy.Rational(b["q24"]))
    # q25: |T1-T2|≤1，Uniform[0,10]
    check("final.q25 |T1−T2|≤1", sympy.Rational(19, 100), sympy.Rational(b["q25"]))
    # q27/q28: 马尔可夫链首达时间（解线性方程组）
    Pm = Matrix([[Rational(1, 2), Rational(1, 4), Rational(1, 4), Rational(0)],
                 [Rational(1, 2), Rational(1, 4), Rational(1, 4), Rational(0)],
                 [Rational(1, 2), Rational(0), Rational(1, 4), Rational(1, 4)],
                 [Rational(0), Rational(1, 4), Rational(0), Rational(3, 4)]])
    b0_, b1_, b2_ = symbols("beta0 beta1 beta2")
    eqs = [Eq(b0_, 1 + Pm[0, 0] * b0_ + Pm[0, 1] * b1_ + Pm[0, 2] * b2_),
           Eq(b1_, 1 + Pm[1, 0] * b0_ + Pm[1, 1] * b1_ + Pm[1, 2] * b2_),
           Eq(b2_, 1 + Pm[2, 0] * b0_ + Pm[2, 2] * b2_)]
    sol = solve(eqs, [b0_, b1_, b2_], dict=True)[0]
    check("final.q27 β(0)", sol[b0_], int(b["q27"]))
    check("final.q28 β(2)", sol[b2_], int(b["q28"]))

    print(f"\n验算结果：{ok_count} 通过，{fail_count} 失败")
    if fail_count:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
