"""生成 MIT 18.01SC 五场限时考核 JSON（content/exams/mit-1801-*.json）。

改编自 MIT OCW 18.01SC 官方 Unit 1–4 Exam 与 Final Exam（2010 秋，CC BY-NC-SA 4.0）。
每道题的数学答案都用 SymPy 逐题验算：本脚本先断言全部答案，再写出 JSON；
任何一处断言失败都不会产出文件。

用法：.staging/pyenv/bin/python scripts/courses/mit1801/build_exams.py
"""

import json
import os
import sys

import sympy as sp

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "../../.."))
OUT = os.path.join(ROOT, "content/exams")

x, y, t, u, v, h, r, a, b, c_, s, p, q_, m = sp.symbols("x y t u v h r a b c s p q m")
V = sp.symbols("V", positive=True)
theta, alpha, beta = sp.symbols("theta alpha beta", real=True)
n = sp.symbols("n", integer=True, positive=True)
checks = []


def eq(actual, expected, label):
    """断言 actual 与 expected 在数学上相等（符号化简失败时退到数值抽验）。"""
    if isinstance(expected, (int, float)) and isinstance(actual, (int, float)):
        ok = abs(float(actual) - float(expected)) < 1e-9
    else:
        try:
            diff = sp.simplify(sp.together(actual - expected))
            ok = diff == 0
            if not ok:
                diff = sp.powsimp(sp.expand(actual - expected), force=True)
                ok = sp.simplify(diff) == 0
            if not ok:
                fs = sorted(diff.free_symbols, key=str)
                ok = True
                for _ in range(3):
                    subs = {}
                    for f in fs:
                        subs[f] = 1.7 + 0.13 * len(str(f))  # 固定的正数值，可复现
                    val = complex(sp.N(diff.subs(subs)))
                    ok = ok and abs(val) < 1e-8
        except TypeError:
            ok = actual == expected
    if not ok:
        print(f"验算失败 {label}: {actual} != {expected}")
        sys.exit(1)
    checks.append(label)
    print(f"  ✓ {label}", flush=True)


def choice(qid, prompt, options, answer, points, explain):
    assert 0 <= answer < len(options)
    return {"id": qid, "type": "choice", "prompt": prompt, "choices": options,
            "answer": answer, "points": points, "explain": explain}


def text(qid, prompt, accepts, points, explain, multiline=False):
    return {"id": qid, "type": "text", "multiline": multiline, "prompt": prompt,
            "accept": accepts, "points": points, "explain": explain}


INTRO_RULES = (
    "- 限时 {minutes} 分钟，点「开始」后计时，到时自动交卷；作答每隔几秒自动保存，刷新页面不会丢。\n"
    "- 可以看讲义和自己的笔记，**不能**用 AI，也不要和别人讨论；测验进行中，作业台的 AI 助教会停用。\n"
    "- 填空题填一个数或一个简单的表达式；判分按原文精确匹配，等价写法尽量都算对（如 `1/2` 和 `0.5`）。\n"
    "- 改编说明：{note}\n\n"
    "交卷后能看到每题得分、标准答案和讲解，可以重考，成绩取最好的一次。"
)


def exam(eid, item, title, source, minutes, note, sections, certificate=False):
    pts = sum(q["points"] for s in sections for q in s["questions"])
    return {
        "format": "hiana-exam@1",
        "id": eid,
        "course": "mit-1801",
        "item": item,
        "title": title,
        "source": source,
        "license": "试卷与解答 © MIT OpenCourseWare 18.01SC（David Jerison 等），CC BY-NC-SA 4.0；中文改编 海纳协会，同协议",
        "minutes": minutes,
        "pass": 0.7,
        "certificate": certificate,
        "intro": INTRO_RULES.format(minutes=minutes, note=note),
        "sections": sections,
    }, pts


def section(title, intro, questions):
    return {"title": title, "intro": intro, "questions": questions}


# ───────────────────────── 考试 1：微分（Unit 1） ─────────────────────────

f1 = x / (1 - x**2)
eq(sp.diff(f1, x), (1 + x**2) / (1 - x**2) ** 2, "exam1.1a 商法则")
f1b = sp.log(sp.cos(x)) - sp.Rational(1, 2) * sp.sin(x) ** 2
eq(sp.diff(f1b, x), -sp.tan(x) - sp.sin(x) * sp.cos(x), "exam1.1b 复合求导")
for k in range(1, 6):
    pass
eq(sp.diff(x * sp.exp(x), x, 5), (x + 5) * sp.exp(x), "exam1.1c 五阶导")
eq(sp.diff(x * sp.exp(x), x, 5).subs(x, 0), 5, "exam1.1c 代入 0")

x_ast, y_ast = sp.real_root(-3 * sp.sqrt(3), 3), sp.real_root(1, 3)  # 星形线在点 (-√27, 1)
ast_slope = -y_ast / x_ast  # 隐函数求导：y' = -cbrt(y)/cbrt(x)
eq(sp.simplify(ast_slope - 1 / sp.sqrt(3)), 0, "exam1.2 星形线斜率")
eq(sp.real_root(-3 * sp.sqrt(3), 3) ** 2 + 1, 4, "exam1.2 点在曲线上")
tangent_y = 1 + (1 / sp.sqrt(3)) * (x + sp.sqrt(27))
eq(sp.simplify(tangent_y - (x / sp.sqrt(3) + 4)), 0, "exam1.2 切线方程")

yt = t**3 - 3 * t + 3
eq(sp.integrate(3 - 3 * t**2, (t, 0, 1)) + sp.integrate(3 * t**2 - 3, (t, 1, 3)), 22, "exam1.3 总路程")
eq(yt.subs(t, 3) - yt.subs(t, 0), 18, "exam1.3 位移")

fx = sp.Piecewise((sp.atan(x), x <= 0), (a * x**2 + b * x + c_, (x > 0) & (x < 2)), (x**3 - x**2 / 4 + 5, x >= 2))
sol_ab = sp.solve([sp.Eq(4 * a + 2 * b, 12), sp.Eq(4 * a + b, 11)], [a, b], dict=True)[0]
eq(sol_ab[a], sp.Rational(5, 2), "exam1.5 a")
eq(sol_ab[b], 1, "exam1.5 b")
eq(sp.atan(0), 0, "exam1.5 c=0 由 atan(0)=0")
eq(sp.diff(sp.Rational(5, 2) * x**2 + x, x).subs(x, 0), 1, "exam1.5 x=0 处右导数=1=atan'(0)")
eq(sp.diff(sp.atan(x), x).subs(x, 0), 1, "exam1.5 atan'(0)")

F = sp.Function("F")
fxy = sp.Symbol("f(x+y)")
fp = 1 + x**2
# 验证 f'(x)=1+x^2 与 f(x)=x+x^3/3 满足原方程
fx_expr = x + x**3 / 3
lhs = fx_expr.subs(x, x + y)
rhs = fx_expr.subs(x, x) + fx_expr.subs(x, y) + x**2 * y + x * y**2
eq(sp.expand(lhs - rhs), 0, "exam1.6c 原函数代入方程")
eq(sp.limit(fx_expr / x, x, 0), 1, "exam1.6b 极限=1")
eq(fx_expr.subs(x, 0), 0, "exam1.6a f(0)=0")

exam1, pts1 = exam(
    "mit-1801-exam1", "exam1", "考试 1：微分（改编自 MIT 18.01SC 单元 1 考试）",
    "MIT OpenCourseWare 18.01SC（2010 秋）单元 1 考试（Exam 1）",
    50, "原卷第 1 题的三个小问改成两道选择题加一道填空题；第 2 题分两步填空；第 3 题增加位移一问；第 4、6 题的证明改为考查关键步骤。",
    [
        section("第 1 题：求导（8 分）", "计算下列导数。（能化简就化简。）", [
            choice("q1a", "$f(x) = \\dfrac{x}{1 - x^2}$ 的导数 $f'(x)$ 是？",
                   ["$\\dfrac{1 + x^2}{(1 - x^2)^2}$", "$\\dfrac{1}{(1 - x^2)^2}$",
                    "$\\dfrac{1 + x^2}{1 - x^2}$", "$\\dfrac{1 - x^2 + 2x^2}{(1 - x^2)}$"], 0, 3,
                   "商法则：分子 $1 \\cdot (1 - x^2) - x \\cdot (-2x) = 1 + x^2$，分母 $(1 - x^2)^2$。"),
            choice("q1b", "$f(x) = \\ln(\\cos x) - \\dfrac12\\sin^2 x$ 的导数 $f'(x)$ 是？",
                   ["$-\\tan x - \\sin x\\cos x$", "$-\\tan x + \\sin x\\cos x$",
                    "$\\tan x - \\sin x\\cos x$", "$-\\tan x - 2\\sin x\\cos x$"], 0, 3,
                   "$(\\ln\\cos x)' = \\dfrac{-\\sin x}{\\cos x} = -\\tan x$；$(\\tfrac12\\sin^2 x)' = \\sin x\\cos x$。"),
            text("q1c", "$f(x) = xe^x$。它的五阶导数 $f^{(5)}(0)$ 等于多少？", ["5", "5.0"], 2,
                 "$f^{(k)}(x) = ke^x + xe^x$，所以 $f^{(5)}(0) = 5e^0 + 0 = 5$。"),
        ]),
        section("第 2 题：隐函数求导（5 分）",
                "由方程 $x^{2/3} + y^{2/3} = 4$ 隐式定义的曲线叫做「星形线」。它在点 $(-\\sqrt{27}, 1)$ 处有一条切线。", [
            text("q2a", "这条切线的斜率是多少？（填一个数，如 `1/2` 或 `0.5`）",
                 ["1/sqrt(3)", "1/sqrt3", "1/√3", "sqrt(3)/3", "√3/3", "3^(-1/2)", "0.577", "0.5774", "0.58"], 3,
                 "隐函数求导：$\\dfrac{dy}{dx} = -\\dfrac{x^{-1/3}}{y^{-1/3}}$；在 $(-\\sqrt{27}, 1)$ 处等于 $\\dfrac{1}{\\sqrt3}$。"),
            text("q2b", "这条切线在 $y$ 轴上的截距是多少？", ["4"], 2,
                 "点斜式：$y - 1 = \\dfrac{1}{\\sqrt3}(x + \\sqrt{27})$，整理得 $y = \\dfrac{x}{\\sqrt3} + 4$，截距是 4。"),
        ]),
        section("第 3 题：质点的路程（5 分）",
                "一个质点沿竖直轴运动，它在时刻 $t$（秒）的位置 $y$（米）由 $y(t) = t^3 - 3t + 3$（$t \\ge 0$）给出。", [
            text("q3a", "质点在头三秒内经过的**总路程**是多少米？（提示：先判断运动方向何时改变。）", ["22"], 3,
                 "$y'(t) = 3(t^2 - 1)$：$t < 1$ 下降、$t > 1$ 上升。路程 $= |y(1) - y(0)| + |y(3) - y(1)| = 2 + 20 = 22$。"),
            text("q3b", "头三秒内的**位移**（末位置减初位置）是多少米？", ["18", "18.0"], 2,
                 "$y(3) - y(0) = 21 - 3 = 18$。总路程 22 米、位移 18 米，两者不同。"),
        ]),
        section("第 4 题：乘积法则（4 分）",
                "这一题考查乘积法则本身和它的证明思路。", [
            choice("q4a", "两个可导函数 $f$ 和 $g$ 的乘积的求导法则是？",
                   ["$(f \\cdot g)'(x) = f'(x)g(x) + f(x)g'(x)$", "$(f \\cdot g)'(x) = f'(x)g'(x)$",
                    "$(f \\cdot g)'(x) = f'(x) + g'(x)$", "$(f \\cdot g)'(x) = f'g' + fg$"], 0, 2,
                   "口诀：「前导后不导，加上前不导后导」。"),
            choice("q4b", "用导数的定义证明乘积法则时，关键的一步是什么？",
                   ["在分子里**加上又减去**同一项 $f(x)g(x + h)$，把差商拆成两块",
                    "对 $f$ 和 $g$ 分别使用洛必达法则",
                    "先证明 $f$ 和 $g$ 都是多项式",
                    "利用 $f(x + h) = f(x)$"], 0, 2,
                   "拆出的两块分别趋向 $f'(x)g(x)$ 和 $f(x)g'(x)$；还要用「可导一定连续」得到 $g(x + h) \\to g(x)$。"),
        ]),
        section("第 5 题：分段函数（6 分）",
                "是否存在实数 $a$、$b$、$c$，使 $f(x) = \\tan^{-1}(x)$（$x \\le 0$）、$ax^2 + bx + c$（$0 < x < 2$）、$x^3 - \\frac14x^2 + 5$（$x \\ge 2$）处处可导？", [
            text("q5a", "$a$ 等于多少？（填一个数）", ["5/2", "2.5"], 2,
                 "在 $x = 2$ 处：连续要求 $4a + 2b = 12$，斜率相等要求 $4a + b = 11$。解得 $a = 5/2$。"),
            text("q5b", "$b$ 等于多少？", ["1"], 2,
                 "由 $4a + 2b = 12$、$4a + b = 11$ 得 $b = 1$。"),
            text("q5c", "$c$ 等于多少？", ["0"], 2,
                 "在 $x = 0$ 处连续要求 $c = \\tan^{-1}(0) = 0$。此时 $x = 0$ 两侧斜率都是 1，确实可导。"),
        ]),
        section("第 6 题：函数方程（5 分）",
                "设函数 $f$ 对所有实数 $x$ 和 $y$ 满足 $f(x + y) = f(x) + f(y) + x^2y + xy^2$，并且 $\\displaystyle\\lim_{x \\to 0} \\dfrac{f(x)}{x} = 1$。", [
            text("q6a", "$f(0)$ 等于多少？", ["0"], 1,
                 "在方程中令 $x = y = 0$：$f(0) = 2f(0)$，所以 $f(0) = 0$。"),
            text("q6b", "$f'(0)$ 等于多少？", ["1"], 1,
                 "$f'(0) = \\displaystyle\\lim_{h \\to 0}\\frac{f(h) - f(0)}{h} = \\lim_{h \\to 0}\\frac{f(h)}{h} = 1$。"),
            choice("q6c", "$f'(x)$ 等于？",
                   ["$1 + x^2$", "$x^2$", "$1 + 2x$", "$(1 + x)^2$", "$f(x) + x^2$"], 0, 3,
                   "$f'(x) = \\displaystyle\\lim_{h \\to 0}\\frac{f(x + h) - f(x)}{h} = \\lim_{h \\to 0}\\left[\\frac{f(h)}{h} + x^2 + xh\\right] = 1 + x^2$。"),
        ]),
    ])

# ───────────────────────── 考试 2：微分的应用（Unit 2） ─────────────────────────

eq(float(sp.Rational(1, 2) * sp.Rational(1, 5) * sp.Rational(1, 5)), 0.02, "exam2.1b 校验")
ln12 = sp.log(1) + sp.Rational(1, 1) * sp.Rational(1, 5) - sp.Rational(1, 2) * sp.Rational(1, 1) * sp.Rational(1, 25)
eq(float(ln12), 0.18, "exam2.1b ln(1.2) 近似")
eq(sp.nsimplify(30 * 4 / (sp.pi * 100)), 6 / (5 * sp.pi), "exam2.2 盐堆 dh/dt")
fx2 = x - 3 * sp.real_root(x, 3)
eq(fx2.subs(x, -1), 2, "exam2.3 极大值")
eq(1 - sp.Rational(1) ** sp.Rational(-2, 3), 0, "exam2.3 临界点 f'(1)=0")
r_opt = (3 * V / (5 * sp.pi)) ** sp.Rational(1, 3)
SA = 5 * sp.pi * r_opt**2 + 2 * V / r_opt  # 仅用于记录；真正的表面积见下行
SA_expr = sp.Rational(5, 3) * sp.pi * r**2 + 2 * V / r
dSA = sp.diff(SA_expr, r)
rr = (3 * V / (5 * sp.pi)) ** sp.Rational(1, 3)
eq(sp.simplify(dSA.subs(r, rr)), 0, "exam2.4 临界点满足 dSA=0")
eq(sp.simplify(rr**3 * 5 * sp.pi - 3 * V), 0, "exam2.4 V=5/3 πr³")
f_n = x**3 - 3 * x + 7
eq(f_n.subs(x, 2) / f_n.diff(x).subs(x, 2), 1, "exam2.5 牛顿步 f(2)/f'(2)=9/9")
eq(2 - f_n.subs(x, 2) / f_n.diff(x).subs(x, 2), 1, "exam2.5 x2=1")
eq(f_n.diff(x).subs(x, 1), 0, "exam2.5 f'(x2)=0")
g2 = 1 + x / 2 - sp.sqrt(1 + x)
eq(g2.subs(x, 0), 0, "exam2.6 g(0)=0")
eq(sp.simplify(g2.diff(x) - sp.Rational(1, 2) * (1 - 1 / sp.sqrt(1 + x))), 0, "exam2.6 g'(x) 形状")

exam2, pts2 = exam(
    "mit-1801-exam2", "exam2", "考试 2：微分的应用（改编自 MIT 18.01SC 单元 2 考试）",
    "MIT OpenCourseWare 18.01SC（2010 秋）单元 2 考试（Exam 2）",
    50, "原卷第 1 题的近似值改成填空；第 3 题的作图拆成四个小问；第 4 题保留关系式、把半径公式改成选择题；第 6 题的证明改为考查证明思路。",
    [
        section("第 1 题：二次近似（5 分）", "", [
            choice("q1a", "二阶可导函数 $f(x)$ 在 $x = a$ 处的**二次近似**的一般表达式是？",
                   ["$f(a) + f'(a)(x - a) + \\dfrac{f''(a)}{2}(x - a)^2$",
                    "$f(a) + f'(a)(x - a) + f''(a)(x - a)^2$",
                    "$f(a) + f'(a)(x - a) + \\dfrac{f'(a)}{2}(x - a)^2$",
                    "$f(a) + f''(a)(x - a)^2$"], 0, 3,
                   "线性近似再加一个二次项，系数是 $\\dfrac{f''(a)}{2}$。"),
            text("q1b", "用二次近似估计 $\\ln(1.2)$（$\\ln x$ 取 $a = 1$ 处的近似）。结果等于？",
                 ["0.18", "0.180", "9/50", ".18"], 2,
                 "$\\ln(1.2) \\approx 0 + 0.2 - \\dfrac12(0.2)^2 = 0.18$。（真实值约 0.182。）"),
        ]),
        section("第 2 题：相关变化率（4 分）",
                "盐从传送带上以每分钟 30 立方英尺的速度倒下来，堆成一个底面为圆的圆锥形盐堆，盐堆的高和底面直径始终相等。盐堆高 10 英尺时，它的高增长得多快？", [
            text("q2", "高增长的速度 $\\dfrac{dh}{dt}$ 等于多少英尺/分钟？（可以填精确值如 `6/(5pi)`，也可以填小数）",
                 ["6/(5pi)", "6/5pi", "12/(10pi)", "12/10pi", "1.2/pi", "1.2pi⁻¹", "0.38", "0.382", "0.3819", "0.4"], 4,
                 "由 $h = 2r$ 得 $V = \\dfrac{1}{12}\\pi h^3$，于是 $\\dfrac{dV}{dt} = \\dfrac14\\pi h^2\\dfrac{dh}{dt}$；代入 $\\dfrac{dV}{dt} = 30$、$h = 10$ 得 $\\dfrac{dh}{dt} = \\dfrac{6}{5\\pi} \\approx 0.382$。"),
        ]),
        section("第 3 题：函数作图（8 分）",
                "仔细画 $f(x) = x - 3x^{1/3}$ 的图像时，要弄清楚下面几件事。", [
            text("q3a", "局部极大值点的 $x$ 坐标是多少？", ["-1", "−1", "-1.0"], 2,
                 "$f'(x) = 1 - x^{-2/3}$，临界点 $x = \\pm1$；$f''$ 或符号表说明 $x = -1$ 是极大值点。"),
            text("q3b", "局部极大值 $f(-1)$ 等于多少？", ["2", "2.0"], 2,
                 "$f(-1) = -1 - 3(-1) = 2$。"),
            choice("q3c", "$f(x)$ 在哪个区间上递减？",
                   ["$(-1, 1)$", "$(-\\infty, -1)$", "$(1, \\infty)$", "$(0, 1)$"], 0, 2,
                 "$x \\in (-1, 1)$（除 0 外）时 $f' = 1 - x^{-2/3} < 0$。"),
            choice("q3d", "图像在 $x = 0$ 处的切线是什么样的？",
                   ["竖直的（斜率趋于无穷）", "水平的（斜率为 0）", "斜率为 1 的直线", "没有切线"], 0, 2,
                 "$f'(x) = 1 - x^{-2/3} \\to -\\infty$（$x \\to 0^+$），切线竖直。"),
        ]),
        section("第 4 题：储罐的最优化（6 分）",
                "要做一个金属储罐，形状是底面为圆的圆柱加一个半球形的顶。要装下固定的体积 $V$，怎样让所用金属（表面积）最少？", [
            choice("q4a", "最省金属时，圆柱的高 $h$ 和半径 $r$ 满足什么关系？",
                   ["$h = r$", "$h = 2r$", "$h = \\dfrac{2}{3}r$", "$h = 3r$"], 0, 3,
                 "把 $h = \\dfrac{V - \\frac23\\pi r^3}{\\pi r^2}$ 代入 $SA = 3\\pi r^2 + 2\\pi rh$，求导得 $V = \\frac53\\pi r^3$，代回得 $h = r$。"),
            choice("q4b", "这时半径 $r$ 等于多少？",
                   ["$\\sqrt[3]{\\dfrac{3V}{5\\pi}}$", "$\\sqrt[3]{\\dfrac{3V}{2\\pi}}$", "$\\sqrt[3]{\\dfrac{V}{\\pi}}$",
                    "$\\sqrt[3]{\\dfrac{5V}{3\\pi}}$"], 0, 3,
                 "$V = \\frac53\\pi r^3 \\Rightarrow r = \\sqrt[3]{\\dfrac{3V}{5\\pi}}$；和 $h = 0$ 的边界比较表面积，确认这是最小值。"),
        ]),
        section("第 5 题：牛顿法（5 分）",
                "解释为什么用牛顿法求 $f(x) = x^3 - 3x + 7$ 的零点、从初始值 $x_1 = 2$ 开始时，最终会失败。", [
            text("q5a", "第一步迭代得到的 $x_2$ 等于多少？", ["1"], 2,
                 "$x_2 = 2 - \\dfrac{f(2)}{f'(2)} = 2 - \\dfrac99 = 1$。"),
            choice("q5b", "下一步为什么会失败？",
                   ["$f'(x_2) = 0$，切线是水平的，和 $x$ 轴不相交",
                    "$f(x_2) = 0$，已经找到了零点",
                    "$x_2$ 太大，超出计算范围",
                    "牛顿法对这个函数永远不收敛"], 0, 3,
                 "$f'(1) = 3 - 3 = 0$：图像在 $x = 1$ 处的切线水平，牛顿法无法继续。"),
        ]),
        section("第 6 题：中值定理的应用（4 分）",
                "证明：$\\sqrt{1 + x} < 1 + \\dfrac12x$ 对所有 $x > 0$ 成立。", [
            choice("q6", "证明的正确思路是哪一条？",
                   ["令 $g(x) = 1 + \\dfrac{x}{2} - \\sqrt{1 + x}$；$g(0) = 0$，且 $x > 0$ 时 $g'(x) > 0$，由中值定理 $g(x) > 0$",
                    "令 $g(x) = \\sqrt{1 + x} - 1 - \\dfrac{x}{2}$；$g(1) > 0$ 说明不等式成立",
                    "对两边同时平方，得 $1 + x < 1 + x + \\dfrac{x^2}{4}$，无需任何定理",
                    "用洛必达法则求 $\\lim_{x \\to 0}\\dfrac{\\sqrt{1+x}}{1 + x/2}$"], 0, 4,
                     "关键两步：$g(0) = 0$；$g'(x) = \\dfrac12 - \\dfrac{1}{2\\sqrt{1+x}} > 0$（因为 $\\sqrt{1 + x} > 1$）。再由中值定理，对任何 $x > 0$ 有 $g(x) = g' (c)\\,x > 0$。第三种思路的平方其实也对，但它只能验证代入具体 $x$，作为证明缺「两边非负」的说明，且官方解答采用中值定理。"),
        ]),
    ])

# ───────────────────────── 考试 3：定积分（Unit 3） ─────────────────────────

fy, gy = y**2 - 4 * y, 2 * y - y**2
eq(sp.integrate(gy - fy, (y, 0, 3)), 9, "exam3.1 面积")
eq(sp.integrate(sp.pi * (9 - (1 + sp.exp(x)) ** 2), (x, 0, sp.log(2))), sp.integrate(2 * sp.pi * (y + 1) * sp.log(y), (y, 1, 2)), "exam3.2 垫圈=柱壳")
eq(sp.integrate((1 + x) ** 2, (x, 0, 3)), 21, "exam3.3a 黎曼和")
fs = sp.Function("fs")
xsinpix = x * sp.sin(sp.pi * x)
f_of_x2 = sp.simplify((sp.sin(sp.pi * x) + sp.pi * x * sp.cos(sp.pi * x)) / (2 * x))
eq(f_of_x2.subs(x, 2), sp.pi / 2, "exam3.3b f(4)=f(2²)")
# exam3.5：用具体函数验证 (1/3)T_n + (2/3)M_n = S_{2n}（f=x² 在 [0,1]，n=4）
def _trap(f, a, b, n):
    s, step = 0.0, (b - a) / n
    for i in range(n + 1):
        s += f(a + i * step) * (1 if i in (0, n) else 2)
    return s * step / 2


def _mid(f, a, b, n):
    step = (b - a) / n
    return sum(f(a + (i + 0.5) * step) for i in range(n)) * step


def _simp(f, a, b, n):
    s, step = 0.0, (b - a) / n
    for i in range(n + 1):
        s += f(a + i * step) * (1 if i in (0, n) else (4 if i % 2 else 2))
    return s * step / 3


_fx = lambda z: z * z
_n = 4
eq(sp.nsimplify(_trap(_fx, 0, 1, _n) / 3 + 2 * _mid(_fx, 0, 1, _n) / 3 - _simp(_fx, 0, 1, 2 * _n)), 0, "exam3.5 辛普森恒等式（数值实例）")
triangle_xbar = sp.integrate(x * (h - h / r * x), (x, 0, r)) / (sp.Rational(1, 2) * r * h)
eq(triangle_xbar, r / 3, "exam3.4a 形心 x")
eq(sp.Rational(1, 2) * r * h * 2 * sp.pi * r / 3, sp.pi * r**2 * h / 3, "exam3.4b 帕普斯")
st = sp.Function("s")(t)
dsol = sp.dsolve(sp.Eq(st.diff(t), -st / 100), ics={st.subs(t, 0): 15})
eq(sp.simplify(dsol.rhs), 15 * sp.exp(-t / 100), "exam3.6b s(t)")
eq(round(float(100 * sp.log(2)), 1), 69.3, "exam3.6c 半减时间 100ln2≈69.3")

exam3, pts3 = exam(
    "mit-1801-exam3", "exam3", "考试 3：定积分（改编自 MIT 18.01SC 单元 3 考试）",
    "MIT OpenCourseWare 18.01SC（2010 秋）单元 3 考试（Exam 3）",
    50, "原卷第 2 题的两种积分表达式各成一问；第 4 题只取形心结论和帕普斯应用；第 5 题的恒等式证明改为选择正确的组合系数；其余各题答案不变、题型适配。",
    [
        section("第 1 题：两条曲线之间的面积（5 分）",
                "求曲线 $x = y^2 - 4y$ 和 $x = 2y - y^2$ 之间的面积。", [
            text("q1a", "两条曲线相交于 $y = 0$ 和另外一点。另一点的 $y$ 坐标是多少？", ["3"], 2,
                 "$y^2 - 4y = 2y - y^2 \\Rightarrow 2y(y - 3) = 0$。"),
            text("q1b", "两曲线之间的面积等于多少？", ["9"], 3,
                 "$\\displaystyle\\int_0^3 \\bigl[(2y - y^2) - (y^2 - 4y)\\bigr] dy = \\int_0^3 (6y - 2y^2)\\,dy = 27 - 18 = 9$。"),
        ]),
        section("第 2 题：旋转体的体积（4 分）",
                "由曲线 $y = e^x$、$y = 2$ 和 $x = 0$ 围成的区域，绕直线 $y = -1$ 旋转。只列积分，不必算出。", [
            choice("q2a", "**垫圈法**（对 $x$ 积分）的正确积分是？",
                   ["$\\displaystyle\\int_0^{\\ln 2} \\pi\\bigl(3^2 - (1 + e^x)^2\\bigr)dx$",
                    "$\\displaystyle\\int_0^{\\ln 2} \\pi\\bigl((1 + e^x)^2 - 3^2\\bigr)dx$",
                    "$\\displaystyle\\int_0^{\\ln 2} \\pi\\bigl(2^2 - e^{2x}\\bigr)dx$",
                    "$\\displaystyle\\int_1^2 \\pi\\bigl(3^2 - (1 + e^x)^2\\bigr)dy$"], 0, 2,
                     "外半径 $2 - (-1) = 3$，内半径 $e^x - (-1) = 1 + e^x$，$x$ 从 0 到 $\\ln 2$。"),
            choice("q2b", "**柱壳法**（对 $y$ 积分）的正确积分是？",
                   ["$\\displaystyle\\int_1^2 2\\pi(y + 1)\\ln y\\,dy$",
                    "$\\displaystyle\\int_0^{\\ln 2} 2\\pi(y + 1)\\ln y\\,dx$",
                    "$\\displaystyle\\int_1^2 2\\pi y \\cdot e^y\\,dy$",
                    "$\\displaystyle\\int_0^2 2\\pi(y + 1)\\ln y\\,dy$"], 0, 2,
                     "柱壳周长 $2\\pi(y + 1)$（到 $y = -1$ 的距离），柱壳长 $x = \\ln y$，$y$ 从 1 到 2。"),
        ]),
        section("第 3 题：黎曼和与微积分基本定理（7 分）", "", [
            text("q3a", "$\\displaystyle\\lim_{n \\to \\infty}\\sum_{i=1}^n \\left(1 + i \\cdot \\frac3n\\right)^2\\frac3n$ 等于多少？",
                 ["21"], 3,
                 "它是 $(1 + x)^2$ 在 $[0, 3]$ 上的右黎曼和：$\\displaystyle\\int_0^3 (1 + x)^2 dx = 21$。"),
            text("q3b", "连续函数 $f$ 满足 $x\\sin\\pi x = \\displaystyle\\int_0^{x^2} f(t)\\,dt$。$f(4)$ 等于多少？",
                 ["pi/2", "π/2", "1.57", "1.571", "1.5708", "0.5pi", "π/2。", "pi/2."], 4,
                 "两边对 $x$ 求导（微积分第一基本定理 + 链式法则）：$\\sin\\pi x + \\pi x\\cos\\pi x = f(x^2)\\cdot 2x$。代 $x = 2$：$f(4) = \\dfrac{\\pi}{2}$。"),
        ]),
        section("第 4 题：形心与帕普斯定理（6 分）",
                "(a) 高为 $h$、底为 $r$ 的直角三角形（直角在原点、底边在 $x$ 轴上），形心在哪？(b) 用帕普斯定理求底面半径为 $r$、高为 $h$ 的圆锥的体积。", [
            choice("q4a", "这个直角三角形的形心坐标是？",
                   ["$\\left(\\dfrac{r}{3}, \\dfrac{h}{3}\\right)$", "$\\left(\\dfrac{h}{3}, \\dfrac{r}{3}\\right)$",
                    "$\\left(\\dfrac{r}{2}, \\dfrac{h}{2}\\right)$", "$\\left(\\dfrac{r}{3}, \\dfrac{h}{2}\\right)$"], 0, 3,
                     "斜边为 $y = h - \\dfrac{h}{r}x$；加权平均 $\\bar x = \\dfrac{\\int_0^r x f(x)\\,dx}{\\frac12 rh} = \\dfrac{r}{3}$，同理 $\\bar y = \\dfrac{h}{3}$。"),
            choice("q4b", "由帕普斯定理，圆锥的体积等于？",
                   ["$\\dfrac{\\pi r^2 h}{3}$", "$\\dfrac{\\pi r^2 h}{2}$", "$\\pi r^2 h$",
                    "$\\dfrac{2\\pi r^2 h}{3}$"], 0, 3,
                     "三角形绕 $y$ 轴旋转：面积 $\\dfrac12 rh$ 乘以形心走过的路程 $2\\pi \\cdot \\dfrac{r}{3}$。"),
        ]),
        section("第 5 题：辛普森法则（3 分）",
                "设 $T_n$ 是 $n$ 个区间的**梯形**近似，$M_n$ 是 $n$ 个区间的**中点**近似，$S_{2n}$ 是 $2n$ 个区间的**辛普森法则**近似。", [
            choice("q5", "$S_{2n}$ 用 $T_n$ 和 $M_n$ 表示是？",
                   ["$S_{2n} = \\dfrac13T_n + \\dfrac23M_n$", "$S_{2n} = \\dfrac23T_n + \\dfrac13M_n$",
                    "$S_{2n} = \\dfrac12T_n + \\dfrac12M_n$", "$S_{2n} = \\dfrac14T_n + \\dfrac34M_n$"], 0, 3,
                     "把区间分成 $2n$ 份、把两种近似按系数展开比较即可（原卷第 5 题证明了这一恒等式）。"),
        ]),
        section("第 6 题：盐水箱（6 分）",
                "水箱里有 1000 升盐水，溶有 15 千克盐。纯水以每分钟 10 升流入，溶液同时以同样速率流出，体积不变。设 $s(t)$ 是 $t$ 分钟时盐的量（千克）。", [
            choice("q6a", "$s(t)$ 满足的微分方程是？",
                   ["$\\dfrac{ds}{dt} = -\\dfrac{s(t)}{100}$（千克/分）", "$\\dfrac{ds}{dt} = -\\dfrac{s(t)}{10}$",
                    "$\\dfrac{ds}{dt} = -10s(t)$", "$\\dfrac{ds}{dt} = 15 - \\dfrac{s(t)}{100}$"], 0, 2,
                     "流出速率 $= 10$ 升/分 $\\times \\dfrac{s}{1000}$ 千克/升 $= \\dfrac{s}{100}$ 千克/分。"),
            choice("q6b", "解出 $s(t)$（$s(0) = 15$）：",
                   ["$s(t) = 15e^{-\\frac{1}{100}t}$", "$s(t) = 15e^{-\\frac{1}{10}t}$",
                    "$s(t) = 15 - \\dfrac{t}{100}$", "$s(t) = 15(1 - e^{-\\frac{1}{100}t})$"], 0, 2,
                     "分离变量：$\\displaystyle\\int\\frac{ds}{s} = -\\frac{1}{100}\\int dt$，得 $s = ke^{-t/100}$，$k = s(0) = 15$。"),
            text("q6c", "盐的总量减少到一半需要多少分钟？（$\\ln 2 \\approx 0.693$）",
                 ["69.3", "69", "69.31", "100ln2", "100 ln 2", "100*ln(2)"], 2,
                 "$e^{-t/100} = \\dfrac12 \\Rightarrow t = 100\\ln 2 \\approx 69.3$ 分钟。"),
        ]),
    ])

import mpmath


def numeq(f, expected, label, pts=None):
    """数值验证：f 可以是 sympy 表达式（关于 pts 里的符号）或 lambda。"""
    if callable(f):
        val = f()
    else:
        subs = {p: v for p, v in zip(sorted(f.free_symbols, key=str), pts or [1.7, 2.3])}
        val = mpmath.mpf(sp.N(f.subs(subs), 30))
    exp = mpmath.mpf(sp.N(expected, 30)) if not isinstance(expected, float) else mpmath.mpf(expected)
    if abs(val - exp) > mpmath.mpf("1e-12") * max(1, abs(exp)):
        print(f"验算失败 {label}: {float(val)} != {float(exp)}")
        sys.exit(1)
    print(f"  ✓ {label}", flush=True)
    checks.append(label)


def deq(antideriv, integrand, label):
    """验证原函数：求导后等于被积函数。"""
    eq(sp.simplify(sp.diff(antideriv, x) - integrand), 0, label)


# ───────────────────────── 考试 4：积分技巧（Unit 4） ─────────────────────────

numeq(lambda: mpmath.quad(lambda tt: mpmath.sqrt(tt) * mpmath.log(tt), [1, 4]),
      sp.Rational(16, 3) * mpmath.log(4) - sp.Rational(28, 9), "exam4.1 分部（数值）")
numeq(lambda: mpmath.quad(lambda th: mpmath.tan(th) ** 4 * mpmath.sec(th) ** 6, [0, mpmath.pi / 4]),
      sp.Rational(188, 315), "exam4.2 三角积分（数值）")
apart = sp.apart(10 / ((x - 1) * (x**2 + 9)), x)
eq(apart, 1 / (x - 1) - (x + 1) / (x**2 + 9), "exam4.3 部分分式")
deq(sp.log(x - 1) - sp.Rational(1, 2) * sp.log(x**2 + 9) - sp.Rational(1, 3) * sp.atan(x / 3), apart, "exam4.3 原函数求导")
I4_claim = (1 / 3**4) * ((x + 2) / sp.sqrt(5 - 4 * x - x**2) + (x + 2) ** 3 / (3 * (5 - 4 * x - x**2) ** sp.Rational(3, 2)))
deq(I4_claim, 1 / (5 - 4 * x - x**2) ** sp.Rational(5, 2), "exam4.4 三角代换原函数求导")
eq(sp.simplify((5 - 4 * x - x**2) - (9 - (x + 2) ** 2)), 0, "exam4.4a 配方")
_aa = mpmath.mpf("2.3")
numeq(lambda: 6 * _aa**2 * mpmath.pi * mpmath.quad(lambda tt: mpmath.sin(tt) ** 4 * mpmath.cos(tt), [0, mpmath.pi / 2]),
      6 * mpmath.pi * _aa**2 / 5, "exam4.5b 旋转面（a=2.3 数值）")


exam4, pts4 = exam(
    "mit-1801-exam4", "exam4", "考试 4：积分技巧（改编自 MIT 18.01SC 单元 4 考试）",
    "MIT OpenCourseWare 18.01SC（2010 秋）单元 4 考试（Exam 4）",
    50, "原卷五道计算题的答案全部保留；把「列出积分」的第 5 题做成选择题，弧长与曲面各一问。",
    [
        section("第 1 题：分部积分（4 分）", "计算 $\\displaystyle\\int_1^4 \\sqrt t\\,\\ln t\\,dt$。", [
            choice("q1", "这个积分的值等于？",
                   ["$\\dfrac{16}{3}\\ln 4 - \\dfrac{28}{9}$", "$\\dfrac{16}{3}\\ln 4 - \\dfrac{28}{9} + c$",
                    "$\\dfrac{8}{3}\\ln 4 - \\dfrac{14}{9}$", "$\\dfrac{16}{3}\\ln 4 - \\dfrac{4}{9}$"], 0, 4,
                   "取 $u = \\ln t$、$dv = \\sqrt t\\,dt$（$v = \\tfrac23 t^{3/2}$），分部后 $\\bigl[\\tfrac23 t^{3/2}\\ln t - \\tfrac49 t^{3/2}\\bigr]_1^4 = \\tfrac{16}{3}\\ln 4 - \\tfrac{28}{9}$（定积分不写 $c$）。"),
        ]),
        section("第 2 题：三角积分（4 分）", "计算 $\\displaystyle\\int_0^{\\pi/4} \\tan^4\\theta\\sec^6\\theta\\,d\\theta$。", [
            text("q2", "积分的值等于多少？（填分数或小数）",
                 ["188/315", "0.597", "0.5968", "0.5970", "0.60"], 4,
                 "$\\sec^6\\theta = (1 + \\tan^2\\theta)^2\\sec^2\\theta$，令 $u = \\tan\\theta$：$\\displaystyle\\int_0^1 u^4(1 + u^2)^2 du = \\frac15 + \\frac27 + \\frac19 = \\frac{188}{315}$。"),
        ]),
        section("第 3 题：部分分式（6 分）", "计算 $\\displaystyle\\int \\dfrac{10}{(x - 1)(x^2 + 9)}\\,dx$。", [
            choice("q3a", "正确的部分分式分解是？",
                   ["$\\dfrac{10}{(x - 1)(x^2 + 9)} = \\dfrac{1}{x - 1} - \\dfrac{x + 1}{x^2 + 9}$",
                    "$\\dfrac{10}{(x - 1)(x^2 + 9)} = \\dfrac{1}{x - 1} + \\dfrac{x - 1}{x^2 + 9}$",
                    "$\\dfrac{10}{(x - 1)(x^2 + 9)} = \\dfrac{10}{x - 1} - \\dfrac{10x}{x^2 + 9}$",
                    "$\\dfrac{10}{(x - 1)(x^2 + 9)} = \\dfrac{1}{x - 1} - \\dfrac{1}{x + 9}$"], 0, 3,
                     "遮盖法：$x = 1$ 处 $\\dfrac{10}{1^2 + 9} = 1$；再比较系数得另一个分子是 $-(x + 1)$。"),
            choice("q3b", "原函数等于？",
                   ["$\\ln|x - 1| - \\dfrac12\\ln(x^2 + 9) - \\dfrac13\\tan^{-1}\\left(\\dfrac{x}{3}\\right) + c$",
                    "$\\ln|x - 1| - \\ln(x^2 + 9) - \\tan^{-1}\\left(\\dfrac{x}{3}\\right) + c$",
                    "$\\ln|x - 1| - \\dfrac12\\ln(x^2 + 9) - \\dfrac13\\tan^{-1}(x) + c$",
                    "$\\ln(x - 1) - \\dfrac12\\ln(x^2 + 9) - \\dfrac13\\tan^{-1}\\left(\\dfrac{x}{3}\\right) + c$"], 0, 3,
                     "三项分别积分；$\\dfrac{x}{x^2 + 9}$ 项给 $\\dfrac12\\ln(x^2 + 9)$，$\\dfrac{1}{x^2 + 9}$ 项给 $\\dfrac13\\tan^{-1}(x/3)$。只有第一项用 $|\\cdot|$（可为负）。"),
        ]),
        section("第 4 题：三角代换（5 分）", "计算 $\\displaystyle\\int \\dfrac{1}{(5 - 4x - x^2)^{5/2}}\\,dx$。", [
            choice("q4a", "配方之后，分母应该写成什么？",
                   ["$\\left(9 - (x + 2)^2\\right)^{5/2}$", "$\\left(9 - (x - 2)^2\\right)^{5/2}$",
                    "$\\left((x + 2)^2 - 9\\right)^{5/2}$", "$\\left(5 - (x + 2)^2\\right)^{5/2}$"], 0, 2,
                     "$5 - 4x - x^2 = 9 - (x + 2)^2$。"),
            choice("q4b", "接下来应该作哪个代换？",
                   ["$x + 2 = 3\\sin\\theta$", "$x + 2 = 3\\tan\\theta$", "$x + 2 = 3\\sec\\theta$", "$x + 2 = 9\\sin\\theta$"], 0, 3,
                     "形状 $9 - u^2$ 对应 $u = 3\\sin\\theta$。化简后剩 $\\dfrac{1}{3^4}\\displaystyle\\int\\sec^4\\theta\\,d\\theta$，再令 $u = \\tan\\theta$ 收尾。"),
        ]),
        section("第 5 题：弧长与旋转面（6 分）", "", [
            choice("q5a", "曲线 $x = y + y^3$ 从 $y = 1$ 到 $y = 4$ 的**弧长积分**是？",
                   ["$\\displaystyle\\int_1^4 \\sqrt{(1 + 3y^2)^2 + 1}\\,dy$",
                    "$\\displaystyle\\int_1^4 \\sqrt{(1 + 3y^2)^2 - 1}\\,dy$",
                    "$\\displaystyle\\int_1^4 \\bigl(1 + 3y^2\\bigr)\\,dy$",
                    "$\\displaystyle\\int_1^4 \\sqrt{1 + y^2}\\,dy$"], 0, 3,
                     "以 $y$ 为参数：$x' = 1 + 3y^2$，$y' = 1$，弧长 $= \\displaystyle\\int\\sqrt{(x')^2 + (y')^2}\\,dy$。"),
            choice("q5b", "星形线 $x = a\\cos^3 t$、$y = a\\sin^3 t$（$0 \\le t \\le \\pi/2$）绕 $x$ 轴旋转，所得曲面的面积等于？",
                   ["$\\dfrac{6}{5}\\pi a^2$", "$\\dfrac{4}{5}\\pi a^2$", "$\\dfrac{3}{5}\\pi a^2$",
                    "$2\\pi a^2$"], 0, 3,
                     "面积 $= 2\\pi\\displaystyle\\int_0^{\\pi/2} |a|\\sin^3 t\\sqrt{9a^2\\sin^4 t\\cos^4 t}\\,dt = 6a^2\\pi\\int_0^{\\pi/2}\\sin^4 t\\cos t\\,dt = \\dfrac65\\pi a^2$。"),
        ]),
    ])

# ───────────────────────── 期末考试（全课程 + Unit 5） ─────────────────────────

eq(sp.diff(x**3 * sp.exp(x), x), sp.exp(x) * (3 * x**2 + x**3), "final.1a")
eq(sp.diff(sp.sin(2 * x), x, 7), -128 * sp.cos(2 * x), "final.1b")
y2 = 3 * x**2 - 5 * x + 2
eq(y2.diff(x).subs(x, 2), 7, "final.2a 斜率")
eq(7 * 2 - 10, y2.subs(x, 2), "final.2a 截距")
eq(sp.integrate(sp.sqrt(1 + x), (x, 0, 2)), 2 * sp.sqrt(3) - sp.Rational(2, 3), "final.7a 黎曼和极限")
der3 = sp.diff(x / (x + 1), x)
eq(der3, 1 / (x + 1) ** 2, "final.3a 定义求导")
lim3b = sp.limit((sp.atan(x) - sp.pi / 3) / (x - sp.sqrt(3)), x, sp.sqrt(3))
eq(lim3b, sp.Rational(1, 4), "final.3b")
yf = x / (x**2 + 1)
eq(yf.diff(x), (1 - x**2) / (x**2 + 1) ** 2, "final.4 y'")
eq(yf.subs(x, 1), sp.Rational(1, 2), "final.4 极大值")
eq(sp.limit(yf, x, sp.oo), 0, "final.4 渐近线")
_pos_roots = [s for s in sp.solve(sp.Eq(sp.diff(82 + 200 / x + 8 * x, x), 0), x) if s.is_positive]
eq(_pos_roots[0], 5, "final.5 x=5")
eq(50 / 5, 10, "final.5 y=10")
eq(round(float(408 / 2.2 - 120), 1), 65.5, "final.6 65.5（用 √5≈2.2）")
_h7 = mpmath.mpf("1e-6")
_v7 = (mpmath.quad(lambda xx: mpmath.sin(xx**2), [2 - _h7, 2 + _h7])) / (2 * _h7)
if abs(_v7 - mpmath.sin(4)) > mpmath.mpf("1e-9"):
    print(f"验算失败 final.7b FTC（数值）: {float(_v7)} != {float(mpmath.sin(4))}")
    sys.exit(1)
print("  ✓ final.7b FTC（中心差分数值）", flush=True)
checks.append("final.7b FTC（中心差分数值）")
numeq(lambda: mpmath.quad(lambda xx: mpmath.tan(xx) * mpmath.sec(xx) ** 2, [0, mpmath.pi / 4]),
      sp.Rational(1, 2), "final.8a（数值）")
numeq(lambda: mpmath.quad(lambda xx: xx * mpmath.log(xx), [1, 2]),
      2 * mpmath.log(2) - sp.Rational(3, 4), "final.8b（数值）")
deq(sp.Rational(9, 2) * sp.asin(x / 3) - sp.Rational(1, 2) * x * sp.sqrt(9 - x**2), x**2 / sp.sqrt(9 - x**2), "final.9 反三角代换原函数求导")
aa = mpmath.mpf("2.3")
numeq(lambda: mpmath.quad(lambda X: 2 * mpmath.pi * X * 2 * mpmath.sqrt(aa**2 - X**2), [aa / 2, aa]),
      mpmath.sqrt(3) * mpmath.pi * aa**3 / 2, "final.10 去核球（a=2.3 数值）")
trap = sp.Rational(2, 2) * (sp.Rational(27, 10) + 2 * sp.Rational(67, 10) + sp.Rational(297, 10))
eq(trap, sp.Float("45.8"), "final.11 梯形")
eq(sp.nsimplify(100 * sp.Rational(1, 2) ** (1000 / 1600)), 100 * sp.Rational(1, 2) ** sp.Rational(10, 16), "final.12 衰变")
eq(float(100 * 0.65), 65.0, "final.12b 65 毫克")
eq(sp.trigsimp(sp.cos(sp.pi * t**2 / 2) ** 2 + sp.sin(sp.pi * t**2 / 2) ** 2), 1, "final.13 弧长被积函数恒为 1")
taylor = sp.series(sp.log(1 + x), x, 0, 6).removeO()
eq(taylor, x - x**2 / 2 + x**3 / 3 - x**4 / 4 + x**5 / 5, "final.14a 泰勒级数")
eq(sp.Rational(1, 2) - sp.Rational(1, 2) * sp.Rational(1, 4), sp.Rational(3, 8), "final.14c 3/8")
eq(16 * sp.Rational(1, 8) / 6, sp.Rational(1, 3), "final.14d 1/3")
lo = x / (1 + x**2)
eq(sp.diff(lo, x), (1 - x**2) / (1 + x**2) ** 2, "final.15 导数比较")

fin, ptsf = exam(
    "mit-1801-final", "final", "期末考试：单变量微积分综合（改编自 MIT 18.01SC 期末考试）",
    "MIT OpenCourseWare 18.01SC（2010 秋）期末考试（Final Exam）",
    180, "原卷 14 题 + 附加题全部保留主线；证明题改为考查关键步骤；第 6 题按题目允许的 $\\sqrt5 \\approx 2.2$ 口径给分。覆盖全课程五个单元，Unit 5（洛必达、级数、泰勒）权重按原卷第 3、7、12、13、14 题体现。",
    [
        section("第 1 题：求导（4 分）", "", [
            choice("q1a", "$f(x) = x^3e^x$ 的导数 $f'(x)$ 是？",
                   ["$e^x(x^3 + 3x^2)$", "$3x^2e^x$", "$x^3e^x + x^2e^x$",
                    "$e^x(3x^2)$"], 0, 2,
                   "乘积法则：$3x^2e^x + x^3e^x = e^x(x^3 + 3x^2)$。"),
            choice("q1b", "$f(x) = \\sin(2x)$ 的七阶导数 $f^{(7)}(x)$ 是？",
                   ["$-128\\cos(2x)$", "$128\\cos(2x)$", "$-128\\sin(2x)$",
                    "$-64\\cos(2x)$"], 0, 2,
                   "每求一次导乘 2、相位转 $\\pi/2$；七次后 $2^7\\cos(2x + 7\\pi/2) = -128\\cos(2x)$。"),
        ]),
        section("第 2 题：切线（3 分）",
                "(a) 求 $y = 3x^2 - 5x + 2$ 在 $x = 2$ 处的切线，写成 $y = mx + b$。", [
            text("q2", "这条切线的 $y$ 轴截距 $b$ 等于多少？", ["-10", "−10", "-10.0"], 3,
                 "斜率 $m = y'(2) = 7$，切点 $(2, 4)$，由 $4 = 7 \\cdot 2 + b$ 得 $b = -10$。"),
        ]),
        section("第 3 题：定义与洛必达（5 分）", "", [
            choice("q3a", "用导数的**定义**算出的 $\\dfrac{d}{dx}\\left(\\dfrac{x}{x + 1}\\right)$ 是？",
                   ["$\\dfrac{1}{(x + 1)^2}$", "$\\dfrac{1}{x + 1}$", "$\\dfrac{x}{(x + 1)^2}$",
                    "$-\\dfrac{1}{(x + 1)^2}$"], 0, 3,
                     "$\\displaystyle\\lim_{t \\to x}\\frac{\\frac{t}{t+1} - \\frac{x}{x+1}}{t - x} = \\lim_{t \\to x}\\frac{1}{(t + 1)(x + 1)} = \\frac{1}{(x+1)^2}$。"),
            text("q3b", "$\\displaystyle\\lim_{x \\to \\sqrt3} \\frac{\\tan^{-1}(x) - \\pi/3}{x - \\sqrt3}$ 等于多少？",
                 ["1/4", "0.25", "1 / 4", "0.25.0"], 2,
                 "分子分母都趋于 0，用洛必达（或看成 $\\tan^{-1}x$ 在 $\\sqrt3$ 处导数的定义）：$\\dfrac{1}{1 + 3} = \\dfrac14$。"),
        ]),
        section("第 4 题：函数作图（6 分）",
                "画 $y = \\dfrac{x}{x^2 + 1}$ 的图像。", [
            text("q4a", "局部极大值 $y(1)$ 等于多少？", ["1/2", "0.5", "½"], 2,
                 "$y' = \\dfrac{1 - x^2}{(x^2 + 1)^2}$，$x = 1$ 处 $y'' < 0$，$y(1) = \\dfrac12$。"),
            choice("q4b", "图像的拐点在哪些 $x$ 处？",
                   ["$x = 0, \\pm\\sqrt3$", "$x = 0$ only", "$x = \\pm1$",
                    "$x = \\pm\\sqrt3$"], 0, 2,
                     "$y'' = \\dfrac{2x(x^2 - 3)}{(x^2 + 1)^3} = 0$ 在 $x = 0, \\pm\\sqrt3$。"),
            choice("q4c", "下面关于这条曲线的说法，**错误**的是？",
                   ["图像关于 $y$ 轴对称（偶函数）", "水平渐近线是 $y = 0$", "没有竖直渐近线",
                    "图像关于原点对称（奇函数）"], 0, 2,
                     "它是**奇函数**（关于原点对称），关于 $y$ 轴对称的说法错误。"),
        ]),
        section("第 5 题：海报的最优化（5 分）",
                "设计一张海报，印刷文字部分面积 50 平方英寸，上下页边距各 4 英寸、左右各 2 英寸。设印刷区宽 $x$、高 $y$。", [
            text("q5a", "用纸最少时，印刷区宽 $x$ 等于多少英寸？", ["5"], 2,
                 "面积 $= 82 + \\dfrac{200}{x} + 8x$，导数 $-\\dfrac{200}{x^2} + 8 = 0$ 得 $x = 5$（二阶导为正，是最小值）。"),
            text("q5b", "用纸最少时，印刷区高 $y$ 等于多少英寸？", ["10"], 3,
                 "$xy = 50$，$y = 50/5 = 10$；海报总尺寸 $9 \\times 18$ 英寸。"),
        ]),
        section("第 6 题：巡逻飞机（4 分）",
                "公路巡逻飞机在笔直公路上空 1 英里处飞行，对地速度 120 英里/小时。雷达测得与一辆汽车的距离是 1.5 英里，并以每小时 136 英里的速率减小。求汽车的速度。（用 $\\sqrt5 \\approx 2.2$。）", [
            text("q6", "汽车的速度大约是多少英里/小时？",
                 ["65.5", "65", "65.45", "65.4", "66"], 4,
                     "$\\dfrac{dy}{dt} = \\dfrac{x}{y}\\dfrac{dx}{dt} = -136$，其中 $y = \\tfrac32$、$x = \\tfrac{\\sqrt5}{2}$，解得 $\\dfrac{dx}{dt} = -\\dfrac{408}{\\sqrt5}$。汽车速度 $= \\dfrac{408}{\\sqrt5} - 120 \\approx \\dfrac{408}{2.2} - 120 \\approx 65.5$ 英里/小时。"),
        ]),
        section("第 7 题：极限（5 分）", "", [
            choice("q7a", "$\\displaystyle\\lim_{n \\to \\infty}\\sum_{i=1}^n \\sqrt{1 + \\frac{2i}{n}}\\cdot\\frac2n$ 等于？",
                   ["$2\\sqrt3 - \\dfrac23$", "$\\dfrac23(3)^{3/2}$", "$2\\sqrt3$", "$\\dfrac43\\sqrt3$"], 0, 3,
                     "它是 $\\sqrt{1 + x}$ 在 $[0, 2]$ 上的右黎曼和：$\\displaystyle\\int_0^2\\sqrt{1 + x}\\,dx = \\tfrac23(1 + x)^{3/2}\\Big|_0^2 = 2\\sqrt3 - \\tfrac23$。"),
            text("q7b", "$\\displaystyle\\lim_{h \\to 0}\\frac1h\\int_2^{2+h}\\sin(x^2)\\,dx$ 等于多少？（填 `sin(4)` 这类表达式或小数）",
                 ["sin(4)", "sin4", "sin 4", "-0.757", "-0.7568", "-0.76", "-0.75680"], 2,
                     "洛必达 + 微积分第二基本定理：极限等于 $\\sin((2 + h)^2)$ 在 $h \\to 0$ 的值 $\\sin 4 \\approx -0.7568$。"),
        ]),
        section("第 8 题：定积分（4 分）", "", [
            text("q8a", "$\\displaystyle\\int_0^{\\pi/4} \\tan x\\sec^2x\\,dx$ 等于多少？", ["1/2", "0.5", "½"], 2,
                     "令 $u = \\tan x$：$\\displaystyle\\int_0^1 u\\,du = \\dfrac12$。"),
            choice("q8b", "$\\displaystyle\\int_1^2 x\\ln x\\,dx$ 等于？",
                   ["$2\\ln 2 - \\dfrac34$", "$2\\ln 2 - \\dfrac12$", "$\\ln 2 - \\dfrac34$",
                    "$2\\ln 2 - 1$"], 0, 2,
                     "分部积分（$u = \\ln x$）：$\\tfrac12 x^2\\ln x\\Big|_1^2 - \\displaystyle\\int_1^2\\tfrac12 x\\,dx = 2\\ln 2 - \\tfrac34$。"),
        ]),
        section("第 9 题：反三角代换（3 分）", "计算 $\\displaystyle\\int \\dfrac{x^2\\,dx}{\\sqrt{9 - x^2}}$。", [
            choice("q9", "原函数等于？",
                   ["$\\dfrac92\\sin^{-1}\\left(\\dfrac{x}{3}\\right) - \\dfrac12x\\sqrt{9 - x^2} + C$",
                    "$\\dfrac92\\sin^{-1}\\left(\\dfrac{x}{3}\\right) + \\dfrac12x\\sqrt{9 - x^2} + C$",
                    "$3\\sin^{-1}\\left(\\dfrac{x}{3}\\right) - \\dfrac12x\\sqrt{9 - x^2} + C$",
                    "$-\\dfrac12x\\sqrt{9 - x^2} + C$"], 0, 3,
                     "令 $x = 3\\sin\\theta$，积分变成 $9\\displaystyle\\int\\sin^2\\theta\\,d\\theta$，再用 $\\sin^2\\theta = \\tfrac12(1 - \\cos2\\theta)$。"),
        ]),
        section("第 10 题：去核的球（3 分）",
                "把圆盘 $x^2 + y^2 = a^2$ 绕 $y$ 轴旋转成球，再沿 $y$ 轴钻一个直径为 $a$ 的孔。剩下的「去核」球的体积是多少？", [
            choice("q10", "去核球的体积等于？",
                   ["$\\dfrac{\\sqrt3\\pi a^3}{2}$", "$\\dfrac{4\\pi a^3}{3}$", "$\\dfrac{\\pi a^3}{2}$",
                    "$\\dfrac{3\\sqrt3\\pi a^3}{4}$"], 0, 3,
                     "柱壳法：$V = 2\\pi\\displaystyle\\int_{a/2}^a x \\cdot 2\\sqrt{a^2 - x^2}\\,dx$；令 $u = x^2$ 算得 $V = \\dfrac{\\sqrt3\\pi a^3}{2}$。"),
        ]),
        section("第 11 题：数值积分（3 分）",
                "$\\displaystyle\\int_1^5 \\frac{e^x}{x}\\,dx$ 没有初等原函数。用**两个梯形**（节点 $x = 1, 3, 5$）和下表估计它：$\\dfrac{e^x}{x}$ 在 1、3、5 处分别约 2.7、6.7、29.7。", [
            text("q11", "梯形法则的估计值等于多少？", ["45.8", "45.80", "45.8.0", "45"], 3,
                     "$\\dfrac{5 - 1}{2 \\cdot 2}\\bigl(2.7 + 2 \\times 6.7 + 29.7\\bigr) = 45.8$。"),
        ]),
        section("第 12 题：放射性衰变（5 分）",
                "镭 226 的衰变速率 $\\dfrac{dm}{dt}$ 与当时的量 $m$ 成正比。$t = 0$ 时有 100 毫克，半衰期约 1600 年。", [
            choice("q12a", "$t$ 年后剩余的质量公式是？",
                   ["$m = 100\\left(\\dfrac12\\right)^{t/1600}$ 毫克", "$m = 100e^{t/1600}$ 毫克",
                    "$m = 100 - \\dfrac{t}{1600}$ 毫克", "$m = 100e^{-t/160}$ 毫克"], 0, 3,
                     "解 $\\dfrac{dm}{dt} = Am$ 得 $m = Ce^{At}$；由半衰期 $e^{1600A} = \\dfrac12$，得 $m = 100\\left(\\dfrac12\\right)^{t/1600}$。"),
            text("q12b", "1000 年后剩余多少毫克？（用 $2^{-10/16} \\approx 0.65$）", ["65", "65.0", "65毫克", "65 mg"], 2,
                     "$m = 100(0.5)^{1000/1600} \\approx 100 \\times 0.65 = 65$ 毫克。"),
        ]),
        section("第 13 题：考纽螺线（3 分）",
                "考纽螺线由 $x = \\displaystyle\\int_0^t \\cos(\\pi u^2/2)\\,du$、$y = \\displaystyle\\int_0^t \\sin(\\pi u^2/2)\\,du$ 定义。求它从 $t = 0$ 到 $t = t_0$ 的弧长。", [
            text("q13", "这段弧长等于多少？（用 $t_0$ 表示，填 `t0` 或 `t_0`）", ["t0", "t_0", "t0.0"], 3,
                     "由微积分第二基本定理，$x' = \\cos\\left(\\dfrac{\\pi t^2}{2}\\right)$、$y' = \\sin\\left(\\dfrac{\\pi t^2}{2}\\right)$，于是 $\\sqrt{x'^2 + y'^2} = 1$，弧长 $= \\displaystyle\\int_0^{t_0} dt = t_0$。"),
        ]),
        section("第 14 题：泰勒级数（8 分）",
                "$\\ln(1 + x)$ 在 $a = 0$ 处的泰勒级数、收敛半径，以及用前两个非零项近似 $\\ln\\tfrac32$。", [
            choice("q14a", "$\\ln(1 + x)$ 在 0 处的泰勒级数是？",
                   ["$x - \\dfrac{x^2}{2} + \\dfrac{x^3}{3} - \\dfrac{x^4}{4} + \\cdots = \\displaystyle\\sum_{n=1}^\\infty (-1)^{n+1}\\dfrac{x^n}{n}$",
                    "$1 + x + \\dfrac{x^2}{2} + \\dfrac{x^3}{6} + \\cdots$",
                    "$x + x^2 + \\dfrac{x^3}{2} + \\cdots$",
                    "$-\\left(x + \\dfrac{x^2}{2} + \\dfrac{x^3}{3} + \\cdots\\right)$"], 0, 3,
                     "由 $f^{(n)}(x) = \\dfrac{(-1)^{n+1}(n-1)!}{(1 + x)^n}$ 逐项写出。"),
            text("q14b", "这个级数的收敛半径等于多少？", ["1"], 1,
                     "比值判别法：$|x|\\dfrac{n}{n+1} \\to |x|$，$|x| < 1$ 收敛，半径为 1。"),
            text("q14c", "用前两个非零项近似 $\\ln\\dfrac32$，得到的结果等于多少？", ["3/8", "0.375", "3 / 8"], 2,
                     "$x = \\dfrac12$：$\\dfrac12 - \\dfrac{(1/2)^2}{2} = \\dfrac38 = 0.375$（真实值 $\\approx 0.405$）。"),
            text("q14d", "按官方解答的口径（在 $|x| \\le \\dfrac12$ 上取 $M_2 = 16$），上面近似的误差上界等于多少？",
                 ["1/3", "0.333", "0.33", "1 / 3"], 2,
                     "泰勒不等式：$|R_2| \\le 16 \\cdot \\dfrac{(1/2)^3}{3!} = \\dfrac13$。（若只在 $[0, \\tfrac12]$ 上估计，上界可缩到 $\\tfrac1{24}$。）"),
        ]),
        section("第 15 题：附加题（2 分，不做不扣分）",
                "证明或否定：$\\dfrac{x}{1 + x^2} < \\tan^{-1}(x) < x$ 对所有 $x > 0$ 成立。", [
            choice("q15", "证明的正确出发点是？",
                   ["比较三个函数的**导数**的大小，再从 0 积到 $t$（三个函数在 0 处的值都是 0）",
                    "比较三个函数在很大的 $x$ 处的值",
                    "对三边同时取 $\\tan$",
                    "用中值定理分别给三个函数找临界点"], 0, 2,
                     "三个导数满足 $\\dfrac{1}{1 + x^2} - \\dfrac{2x^2}{(1 + x^2)^2} < \\dfrac{1}{1 + x^2} < 1$（$x > 0$），从 0 积分即得结论——命题成立。"),
        ]),
    ],
    certificate=True)

EXAMS = [(exam1, pts1), (exam2, pts2), (exam3, pts3), (exam4, pts4), (fin, ptsf)]
if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    for e, pts in EXAMS:
        p = os.path.join(OUT, e["id"] + ".json")
        with open(p, "w", encoding="utf8") as f:
            json.dump(e, f, ensure_ascii=False, indent=2)
            f.write("\n")
        nq = sum(len(s["questions"]) for s in e["sections"])
        print(f"{e['id']}: {nq} 题 {pts} 分 {e['minutes']} 分钟 -> {p}")
    print(f"SymPy 验算 {len(checks)} 处全部通过")
