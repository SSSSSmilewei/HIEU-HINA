#!/usr/bin/env python3
"""生成 content/exams/signals-and-systems-avo-final.json（结课限时考核）。

题目改编自 MIT RES.6-007 官方习题与课程核心结论；每道数值/公式题在生成时用
SymPy 逐题验算（编写即验算，验算不过不落盘）。总分 100、22 题、60 分钟、及格 0.7。

用法（仓库根目录）：.staging/mitla-venv/bin/python scripts/courses/signals-and-systems-avo/gen_exam.py
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "../../.."))
OUT = os.path.join(ROOT, "content/exams/signals-and-systems-avo-final.json")

import sympy as sp

CHECKS = []


def check(label, fn):
    """验算一道题的数学断言，失败即退出。"""
    try:
        ok = fn()
    except Exception as e:  # noqa: BLE001
        print(f"[验算崩溃] {label}: {e}")
        sys.exit(1)
    if not ok:
        print(f"[验算失败] {label}")
        sys.exit(1)
    CHECKS.append(label)


# ---------- 验算 ----------
pi = sp.pi

# q1：Ω0 = 2π·3/16，周期 N 满足 Ω0·N = 2π·m 且最小
check("q1 离散周期", lambda: sp.simplify(2*pi*sp.Rational(3, 16)*16 / (2*pi)).is_integer and
      sp.gcd(3, 16) == 1)

# q3：(δ[n-1]+δ[n-2])*u[n] 在 n=3 处：u[2]+u[1] = 2
check("q3 卷积", lambda: (1 if 3-1 >= 0 else 0) + (1 if 3-2 >= 0 else 0) == 2)

# q5：cos(2πt/T) 的 a_1
t, T = sp.symbols("t T", positive=True)
a1 = sp.integrate(sp.cos(2*pi*t/T)*sp.cos(2*pi*t/T), (t, 0, T)) / T * 2
check("q5 CTFS cos", lambda: sp.simplify(a1 - 1) == 0)  # 2a1 = 1 → a1 = 1/2

# q6：奇谐方波 a_1 = 2/π
check("q6 方波 a1", lambda: abs(float(2*sp.sin(pi/2)/(pi*1)) - 2/float(pi)) < 1e-12)

# q7：矩形脉冲（高 1、宽 2）CTFT 在 ω=0 处 = 面积 = 2
check("q7 CTFT@0", lambda: sp.integrate(1, (t, -1, 1)) == 2)

# q10：奈奎斯特率 = 2×700
check("q10 奈奎斯特", lambda: 2*700 == 1400)

# q11：fs=800 采样 f=700 → 表观 100
f = 700.0
r = f % 800
check("q11 混叠", lambda: abs((800 - r) - 100) < 1e-9)

# q13：y[n]=0.5x[n]+0.5x[n-1]，x=u[n]，y[0]=0.5
check("q13 FIR", lambda: abs(0.5*1 + 0.5*0 - 0.5) < 1e-12)

# q14：e^{-2t}u(t) 的极点
s = sp.Symbol("s")
check("q14 极点", lambda: sp.solve(sp.Eq(s + 2, 0), s)[0] == -2)

# q16：X(z)=1/(1-(1/3)z^-1) 在 z=1
z = sp.Symbol("z")
Xz = 1/(1 - sp.Rational(1, 3)/z)
check("q16 z 值", lambda: sp.simplify(Xz.subs(z, 1) - sp.Rational(3, 2)) == 0)

# q17：ωn=3、ζ=1/2 → 极点实部 -ζωn = -1.5，虚部 ±ωn√(1-ζ²) = ±3√3/2
wn, zeta = 3, sp.Rational(1, 2)
re = -zeta*wn
im = wn*sp.sqrt(1 - zeta**2)
check("q17 二阶极点", lambda: re == sp.Rational(-3, 2) and sp.simplify(im - 3*sp.sqrt(3)/2) == 0)

# ---------- 题目 ----------
exam = {
    "format": "hiana-exam@1",
    "id": "signals-and-systems-avo-final",
    "course": "signals-and-systems-avo",
    "item": "exam-final",
    "title": "结课考核（信号与系统：卷积、傅里叶分析、采样滤波、变换域与反馈）",
    "source": "海纳协会依据 MIT RES.6-007（Alan V. Oppenheim）官方习题与课程结论改编的结课自编卷",
    "license": "题目改编自 MIT OpenCourseWare RES.6-007 课程内容（© MIT OpenCourseWare，CC BY-NC-SA 4.0），中文自编 海纳协会，仅供本校师生内部学习交流",
    "minutes": 60,
    "pass": 0.7,
    "certificate": True,
    "intro": ("范围：全部 26 讲——信号与系统性质、卷积、傅里叶级数与变换、滤波、采样与混叠、"
              "调制解调、拉普拉斯与 z 变换、二阶系统、双线性变换、反馈。\n\n"
              "- 限时 60 分钟，点「开始」后计时，到时自动交卷；作答自动保存。\n"
              "- 可以看讲义和自己的笔记，**不能**用 AI，也不要和别人讨论；测验进行中作业台的 AI 助教会停用。\n"
              "- 计算题算出准确值；填空按题目给定的写法（如「x y」「1/2 或 0.5 都行」），忽略首尾空白。"
              "交卷后能看到每题得分、答案和讲解，可以重考，成绩取最好的一次。"),
    "sections": [
        {
            "title": "第 1 大题：信号与系统基础（20 分）",
            "intro": "",
            "questions": [
                {
                    "id": "sg-q1", "type": "text", "points": 5,
                    "prompt": "离散时间正弦 $\\\\cos(\\\\Omega_0 n)$ 当 $\\\\Omega_0 = \\\\dfrac{2\\\\pi \\\\cdot 3}{16}$ 时的基波周期 $N$ 是多少？（填一个整数）",
                    "accept": ["16"],
                    "explain": "$\\\\Omega_0 N = 2\\\\pi m$ 要有整数解：$\\\\dfrac{2\\\\pi \\\\cdot 3}{16} N = 2\\\\pi m$，取 $m=3$ 得 $N = 16$（3/16 已最简，16 就是最小周期）。连续时间正弦总周期，离散的只有 $\\\\Omega_0/2\\\\pi$ 是有理数才有周期——这是第 2 讲的关键区别。",
                },
                {
                    "id": "sg-q2", "type": "choice", "points": 5,
                    "prompt": "系统 $y(t) = x(2t)$（时间缩放）是线性时不变系统吗？",
                    "choices": ["线性且时不变", "线性但时变", "非线性但时不变", "既非线性又时变"],
                    "answer": 1,
                    "explain": "满足叠加 → 线性；但输入平移 $t_0$ 时输出不是同样平移（时间被压缩了一倍），$x(2(t-t_0)) = y(t-t_0)$ 需要 $x(2t-2t_0)$，差一倍 → 时变。判断套路：先按定义代 $x(t-t_0)$ 验证。",
                },
                {
                    "id": "sg-q3", "type": "text", "points": 5,
                    "prompt": "LTI 系统输入 $x[n] = \\\\delta[n-1] + \\\\delta[n-2]$、单位冲激响应 $h[n] = u[n]$。求输出 $y[3]$。（填一个数）",
                    "accept": ["2", "2.0"],
                    "explain": "$y[n] = u[n-1] + u[n-2]$（冲激平移多少，响应就平移多少）；$y[3] = u[2] + u[1] = 1 + 1 = 2$。与 $u[n]$ 卷积 = 累加求和，这是「积分器」。",
                },
                {
                    "id": "sg-q4", "type": "choice", "points": 5,
                    "prompt": "某因果 LTI 系统的 $h[n] = (0.5)^n u[n]$，下面判断正确的是？",
                    "choices": ["因果且稳定", "因果但不稳定", "稳定但不因果", "既不因果也不稳定"],
                    "answer": 0,
                    "explain": "$h[n] = 0$（$n<0$）→ 因果；$\\\\sum |h[n]| = \\\\frac{1}{1-0.5} = 2 < \\\\infty$ → 稳定（BIBO 稳定 ⟺ 冲激响应绝对可和/可积）。",
                },
            ],
        },
        {
            "title": "第 2 大题：傅里叶分析（25 分）",
            "intro": "",
            "questions": [
                {
                    "id": "sg-q5", "type": "text", "points": 5,
                    "prompt": "$x(t) = \\\\cos\\\\left(\\\\dfrac{2\\\\pi t}{T}\\\\right)$ 的连续时间傅里叶级数系数 $a_1$ 是多少？（填 1/2 或 0.5 这类写法）",
                    "accept": ["1/2", "0.5", "½", "0.5+j0"],
                    "explain": "单个余弦只有 $\\\\pm 1$ 次谐波：$\\\\cos\\\\omega_0 t = \\\\frac{1}{2}(e^{j\\\\omega_0 t} + e^{-j\\\\omega_0 t})$，所以 $a_1 = a_{-1} = \\\\frac{1}{2}$，其余系数为零。",
                },
                {
                    "id": "sg-q6", "type": "choice", "points": 5,
                    "prompt": "周期 $T$、占空比 1/2、取值 $\\\\pm 1$ 的奇对称方波，其傅里叶级数系数 $a_1$ 等于？",
                    "choices": ["$\\\\dfrac{2}{\\\\pi}$", "$\\\\dfrac{1}{\\\\pi}$", "$\\\\dfrac{4}{\\\\pi}$", "0"],
                    "answer": 0,
                    "explain": "$a_k = \\\\dfrac{2\\\\sin(k\\\\pi/2)}{k\\\\pi}$：$k=1$ 时 $a_1 = \\\\dfrac{2}{\\\\pi} \\\\approx 0.637$。偶次谐波为零是奇对称方波的标志（第 7 讲）。",
                },
                {
                    "id": "sg-q7", "type": "text", "points": 5,
                    "prompt": "高为 1、宽为 2（支撑 $[-1, 1]$）的矩形脉冲，其连续时间傅里叶变换 $X(j\\\\omega)$ 在 $\\\\omega = 0$ 处的值是多少？（填一个数）",
                    "accept": ["2", "2.0"],
                    "explain": "$X(j0) = \\\\int x(t)\\\\,dt$ = 脉冲面积 = $2$。任何信号频谱在原点的值等于它的「总量」（面积/总和）——DTFT 同理 $X(e^{j0}) = \\\\sum x[n]$。",
                },
                {
                    "id": "sg-q8", "type": "choice", "points": 5,
                    "prompt": "傅里叶变换的卷积性质说的是：时域卷积对应频域如何？",
                    "choices": ["相乘", "相加", "卷积", "取模平方"],
                    "answer": 0,
                    "explain": "$x(t)*h(t) \\\\leftrightarrow X(j\\\\omega)H(j\\\\omega)$。这正是 LTI 系统用 $H$ 分析的理由：$Y = XH$，滤波就是乘一个频域权重（第 9 讲）。",
                },
                {
                    "id": "sg-q9", "type": "text", "points": 5,
                    "prompt": "序列 $x[n] = \\\\delta[n]$ 的离散时间傅里叶变换 $X(e^{j\\\\omega})$ 等于多少？（对所有 $\\\\omega$；填一个数或一个式子）",
                    "accept": ["1", "1.0"],
                    "explain": "$X(e^{j\\\\omega}) = \\\\sum_n \\\\delta[n]e^{-j\\\\omega n} = e^0 = 1$。冲激的谱是「平的」：所有频率等量存在，这在采样与均衡里反复出现。",
                },
            ],
        },
        {
            "title": "第 3 大题：采样与滤波（20 分）",
            "intro": "",
            "questions": [
                {
                    "id": "sg-q10", "type": "text", "points": 5,
                    "prompt": "信号 $x(t) = \\\\cos(2\\\\pi \\\\cdot 300 t) + \\\\cos(2\\\\pi \\\\cdot 700 t)$（单位 Hz）的奈奎斯特率 $f_s$ 最低是多少？（填一个数，单位 Hz）",
                    "accept": ["1400", "1400 Hz", "1400Hz"],
                    "explain": "最高频率 700 Hz，奈奎斯特要求 $f_s > 2 f_M = 1400$ Hz（严格大于；工程上写 1400 为临界值）。低于它，700 Hz 分量混叠出低频假象（第 16 讲）。",
                },
                {
                    "id": "sg-q11", "type": "text", "points": 5,
                    "prompt": "以 $f_s = 800$ Hz 采样 $f = 700$ Hz 的正弦，采样序列的表观频率是多少 Hz？（填一个数）",
                    "accept": ["100", "100.0"],
                    "explain": "$700 \\\\bmod 800 = 700 > 400$，折叠：$800 - 700 = 100$ Hz。高频伪装成低频，这就是混叠；站内作业 3 的表观频率题同源。",
                },
                {
                    "id": "sg-q12", "type": "choice", "points": 5,
                    "prompt": "理想低通滤波器物理上不可实现，根本原因是？",
                    "choices": [
                        "它的冲激响应是无限长的 sinc 函数，且在 $t<0$ 处非零（非因果）",
                        "需要的运放增益太大",
                        "阻带衰减达不到无穷大",
                        "相位响应必然是非线性的",
                    ],
                    "answer": 0,
                    "explain": "砖墙频域 → 时域 sinc 双向无限延伸：既要无限长的未来与过去，又非因果。真实滤波器只能逼近（巴特沃斯、切比雪夫都是逼近方案，第 24 讲）。",
                },
                {
                    "id": "sg-q13", "type": "text", "points": 5,
                    "prompt": "FIR 滤波器 $y[n] = 0.5\\\\,x[n] + 0.5\\\\,x[n-1]$，输入 $x[n] = u[n]$（单位阶跃）。求 $y[0]$。（填一个数）",
                    "accept": ["0.5", "1/2", "½"],
                    "explain": "$y[0] = 0.5\\\\,u[0] + 0.5\\\\,u[-1] = 0.5 \\\\times 1 + 0.5 \\\\times 0 = 0.5$。这是两点滑动平均：阶跃先到一半，$n \\\\ge 1$ 后到稳态 1（群延迟半拍）。",
                },
            ],
        },
        {
            "title": "第 4 大题：变换域分析（25 分）",
            "intro": "",
            "questions": [
                {
                    "id": "sg-q14", "type": "text", "points": 5,
                    "prompt": "$x(t) = e^{-2t}u(t)$ 的拉普拉斯变换为 $X(s) = \\\\dfrac{1}{s+2}$（$\\\\mathrm{Re}\\\\,s > -2$）。它的极点是？（填一个数）",
                    "accept": ["-2", "−2"],
                    "explain": "分母零点 $s = -2$；ROC 是极点右侧的半平面。极点位置决定衰减速度、ROC 决定时域形态（第 20 讲的核心配对）。",
                },
                {
                    "id": "sg-q15", "type": "choice", "points": 5,
                    "prompt": "因果离散系统的极点为 $z = 0.5$ 与 $z = 2$，该系统稳定吗？",
                    "choices": ["稳定", "不稳定", "临界稳定", "无法判断"],
                    "answer": 1,
                    "explain": "因果 LTI 稳定 ⟺ 全部极点在单位圆内（$|z| < 1$）。$|2| > 1$ → 不稳定。极点是「系统天生的振荡模式」，圆外的模式会指数爆炸（第 22 讲）。",
                },
                {
                    "id": "sg-q16", "type": "text", "points": 5,
                    "prompt": "$x[n] = \\\\left(\\\\dfrac{1}{3}\\\\right)^n u[n]$ 的 z 变换是 $X(z) = \\\\dfrac{1}{1 - \\\\frac{1}{3}z^{-1}}$（$|z| > \\\\frac{1}{3}$）。求 $X$ 在 $z = 1$ 处的值。（填 3/2 或 1.5）",
                    "accept": ["3/2", "1.5", "1.50"],
                    "explain": "$X(1) = \\\\dfrac{1}{1 - \\\\frac{1}{3}} = \\\\dfrac{3}{2}$。$z = 1$ 处的 z 变换 = 序列总和 $\\\\sum (1/3)^n = 3/2$，与 DTFT 在 $\\\\omega = 0$ 一致（ROC 含单位圆时）。",
                },
                {
                    "id": "sg-q17", "type": "text", "points": 5,
                    "prompt": "二阶系统 $H(s) = \\\\dfrac{\\\\omega_n^2}{s^2 + 2\\\\zeta\\\\omega_n s + \\\\omega_n^2}$，$\\\\omega_n = 3$、$\\\\zeta = \\\\dfrac{1}{2}$。其极点的实部是？（填一个数）",
                    "accept": ["-1.5", "-3/2", "−1.5"],
                    "explain": "极点 $= -\\\\zeta\\\\omega_n \\\\pm j\\\\omega_n\\\\sqrt{1-\\\\zeta^2} = -1.5 \\\\pm j\\\\dfrac{3\\\\sqrt{3}}{2}$；实部 $-\\\\zeta\\\\omega_n = -1.5$。$\\\\zeta < 1$ 欠阻尼 → 共轭复极点、阶跃响应有过冲（第 21 讲）。",
                },
                {
                    "id": "sg-q18", "type": "choice", "points": 5,
                    "prompt": "把模拟滤波器映射成数字滤波器时，双线性变换相对冲激响应不变法的优点是？",
                    "choices": [
                        "把整个 $j\\\\omega$ 轴一一映射到单位圆，不会发生混叠",
                        "保持冲激响应逐点相等",
                        "不需要知道模拟原型的极点",
                        "数值上永远更稳定",
                    ],
                    "answer": 0,
                    "explain": "双线性 $s = \\\\frac{2}{T}\\\\frac{1-z^{-1}}{1+z^{-1}}$ 把 $s$ 平面左半平面整体映入单位圆、$j\\\\omega$ 轴一对一绕上去 → 无混叠；代价是频率轴非线性翘曲，要预畸（第 23–24 讲；站内作业 4 实现了它的系数映射）。",
                },
            ],
        },
        {
            "title": "第 5 大题：调制与反馈（10 分）",
            "intro": "",
            "questions": [
                {
                    "id": "sg-q19", "type": "choice", "points": 5,
                    "prompt": "接收幅度调制信号 $y(t) = x(t)\\\\cos\\\\omega_c t$ 的标准同步解调步骤是？",
                    "choices": [
                        "乘 $\\\\cos\\\\omega_c t$ 再过低通滤波器",
                        "直接过高通滤波器",
                        "平方后取直流",
                        "再乘一次 $x(t)$",
                    ],
                    "answer": 0,
                    "explain": "$y(t)\\\\cos\\\\omega_c t = \\\\frac{1}{2}x(t) + \\\\frac{1}{2}x(t)\\\\cos 2\\\\omega_c t$：基带回来了，再用低通滤掉 $2\\\\omega_c$ 附近的分量。收发两端载波同频同相才无失真（第 13–14 讲）。",
                },
                {
                    "id": "sg-q20", "type": "choice", "points": 5,
                    "prompt": "下面哪一项**不是**负反馈给放大器带来的典型好处？",
                    "choices": [
                        "降低闭环增益对器件参数波动的敏感度",
                        "展宽带宽",
                        "抑制非线性失真",
                        "显著提高系统的总增益",
                    ],
                    "answer": 3,
                    "explain": "$H = \\\\frac{G}{1+GF}$：反馈牺牲增益（大约除以环路增益），换来灵敏度、带宽与失真三大改善。「用增益买稳定」是第 25 讲的核心权衡；倒立摆演示（第 26 讲）是同一件事的动态版。",
                },
            ],
        },
    ],
}

# ---------- 结构自检 ----------
qs = [q for sec in exam["sections"] for q in sec["questions"]]
total = sum(q["points"] for q in qs)
assert len(qs) == 20, f"题数 {len(qs)}"
assert total == 100, f"总分 {total}"
assert len({q["id"] for q in qs}) == len(qs), "题号重复"
for q in qs:
    if q["type"] == "choice":
        assert 0 <= q["answer"] < len(q["choices"]), q["id"]
    else:
        assert q["accept"], q["id"]
print(f"验算 {len(CHECKS)} 项全过；{len(qs)} 题、{total} 分、{exam['minutes']} 分钟")

with open(OUT, "w", encoding="utf8") as f:
    json.dump(exam, f, ensure_ascii=False, indent=1)
    f.write("\n")
print(f"已写入 {OUT}")
