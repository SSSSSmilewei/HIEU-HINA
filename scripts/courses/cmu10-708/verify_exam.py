#!/usr/bin/env python3
"""复核 content/exams/cmu10-708-final.json 里全部计算题的数值答案。

独立实现重算每道计算题，与考核 JSON 逐题比对：
- text 题：重算值必须与 accept 里每个数值写法吻合（写法按自身小数位数正确舍入；
  「64%」这类百分数写法按百分数折算；「2/3」这类分数写法按精确分数比对）；
- choice 题（数值选项）：answer 指向的选项必须等于重算值，其余选项必须与它不同，
  干扰项还逐一核对是否等于讲义口径里「典型错法」的值；
- 多道题带双重复核：d-分离同时用「道德化祖先图分离」的图判据实现与精确分数的
  逐格条件独立检验；前向 / Viterbi 同时跑递推实现与全路径暴力枚举；
  MH 接受率另跑 20 万步固定种子模拟核对平稳分布与接受率；
- 结构：20 题、100 分、题号唯一、choice/multi 下标合法、讲义 1–9 每讲至少 1 题、
  item 与 content/courses/cmu10-708/course.json 的考核条目一致。
用法：python3 scripts/courses/cmu10-708/verify_exam.py
"""
import json
import math
import os
import random
import re
from fractions import Fraction as F

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "../../.."))
EXAM = os.path.join(ROOT, "content/exams/cmu10-708-final.json")
COURSE = os.path.join(ROOT, "content/courses/cmu10-708/course.json")

bad = []
log = []


def _tok(s):
    t = s.replace("−", "-")
    return re.search(r"[-+]?\d+(?:\.\d+)?", t), t


def num(s):
    """从答案写法里抽出数值；「2/3」按分数；「64%」折成小数。"""
    t = s.replace("−", "-")
    m = re.fullmatch(r"\s*(\d+)\s*/\s*(\d+)\s*", t)
    if m:
        return float(int(m.group(1)) / int(m.group(2)))
    m, t = _tok(s)
    if not m:
        return None
    x = float(m.group())
    return x / 100.0 if "%" in t else x


def rounding_ok(computed, s):
    """accept 写法 s 是否为重算值的正确表示（分数按精确相等、小数按位数舍入）。"""
    t = s.replace("−", "-")
    m = re.fullmatch(r"\s*(\d+)\s*/\s*(\d+)\s*", t)
    if m:
        return abs(computed - int(m.group(1)) / int(m.group(2))) < 1e-9
    m, t = _tok(s)
    if not m:
        return None
    tok = m.group()
    x = float(tok)
    d = len(tok.split(".", 1)[1]) if "." in tok else 0
    if "%" in t:
        return abs(round(computed * 100.0, d) - x) < 1e-9
    return abs(round(computed, d) - x) < 1e-9


def want_text(qs, qid, computed):
    q = qs[qid]
    if q["type"] != "text":
        bad.append(f"{qid}: 按 text 题验算，但 JSON 里是 {q['type']}")
        return
    hit = 0
    for s in q["accept"]:
        ok = rounding_ok(computed, s)
        if ok is None:
            bad.append(f"{qid}: accept 里的 {s!r} 抽不出数值，无法比对")
        elif ok:
            hit += 1
        else:
            bad.append(f"{qid}: accept 写法 {s!r} 不是重算值 {computed:.6f} 的正确舍入")
    if not hit:
        bad.append(f"{qid}: 重算值 {computed:.6f} 与全部 accept 都不吻合")
    else:
        log.append(f"{qid}: 重算 {computed:.6f} ↔ accept {q['accept']}")


def want_choice(qs, qid, computed):
    q = qs[qid]
    if q["type"] != "choice":
        bad.append(f"{qid}: 按 choice 题验算，但 JSON 里是 {q['type']}")
        return
    if not (0 <= q["answer"] < len(q["choices"])):
        bad.append(f"{qid}: 答案下标 {q['answer']} 超出选项范围")
        return
    if computed is None:
        return  # 非数值选择题（概念题）只查下标
    s = q["choices"][q["answer"]]
    ok = rounding_ok(computed, s)
    if ok is not True:
        bad.append(f"{qid}: answer 选项 {s!r} ≠ 重算值 {computed:.6f}")
        return
    correct = num(s)
    for i, c in enumerate(q["choices"]):
        if i != q["answer"]:
            v = num(c)
            if v is not None and abs(v - correct) < 1e-9:
                bad.append(f"{qid}: 干扰项 {c!r} 与正确值相同")
    log.append(f"{qid}: 重算 {computed:.6f} ↔ answer 选项 {s!r}")


def check_distractors(qs, qid, expect):
    """数值选择题的干扰项应等于「典型错法」值；expect: {选项值: 含义}。"""
    q = qs[qid]
    seen = []
    for i, c in enumerate(q["choices"]):
        if i == q["answer"]:
            continue
        v = num(c)
        if v is None:
            bad.append(f"{qid}: 干扰项 {c!r} 抽不出数值")
            continue
        seen.append(v)
    for val, label in expect.items():
        # 选项按 3 位小数展示，按展示精度比对（±5e-4）
        if not any(abs(v - val) < 5e-4 for v in seen):
            bad.append(f"{qid}: 预期的「{label}」干扰项 {val:.6g} 没出现在选项里")
    log.append(f"{qid}: 干扰项核对通过（{'; '.join(label for label in expect.values())}）")


# ---------- d-分离：道德化祖先图判据（K&F 定义） ----------
def make_dsep(nodes, edges, parents):
    def dsep(X, Y, Z):
        anc, frontier = set(), list(set(X) | set(Y) | set(Z))
        while frontier:
            v = frontier.pop()
            if v in anc:
                continue
            anc.add(v)
            frontier += parents.get(v, [])
        g = {v: set() for v in anc}
        for (u, v) in edges:
            if u in anc and v in anc:
                g[u].add(v)
                g[v].add(u)
        for v in anc:  # moralize
            ps = parents.get(v, [])
            for a in ps:
                for b in ps:
                    if a != b and a in anc and b in anc:
                        g[a].add(b)
                        g[b].add(a)
        seen, stack = {X[0]}, [X[0]]
        while stack:
            u = stack.pop()
            for w in g[u]:
                if w not in seen and w not in set(Z):
                    seen.add(w)
                    stack.append(w)
        return not any(y in seen for y in Y)
    return dsep


def main():
    d = json.load(open(EXAM, encoding="utf8"))
    qs = {q["id"]: q for s in d["sections"] for q in s["questions"]}
    total = sum(q["points"] for q in qs.values())

    # —— 结构自检 ——
    if len(qs) != 20:
        bad.append(f"题数 {len(qs)} ≠ 20")
    if total != 100:
        bad.append(f"总分 {total} ≠ 100")
    if d.get("minutes") != 60 or d.get("pass") != 0.7 or d.get("certificate") is not False:
        bad.append("minutes/pass/certificate 与规范不符")
    if (d.get("id"), d.get("course"), d.get("item")) != ("cmu10-708-final", "cmu10-708", "exam-final"):
        bad.append("id/course/item 与规范不符")
    if len(d["sections"]) != 5 or any(len(s["questions"]) != 4 for s in d["sections"]):
        bad.append("应为 5 个大题 × 各 4 题")
    if any(q["points"] != 5 for q in qs.values()):
        bad.append("每题应 5 分")
    course = json.load(open(COURSE, encoding="utf8"))
    items = [it for m in course["modules"] for it in m["items"]]
    if not any(it.get("id") == "exam-final" and it.get("kind") == "exam" for it in items):
        bad.append("course.json 里没有 item=exam-final 的考核条目")
    for k in range(1, 10):  # 讲义 1–9 每讲至少 1 题
        if not any(re.search(rf"讲义 {k}(?!\d)", q["prompt"]) for q in qs.values()):
            bad.append(f"讲义 {k} 没有任何题目覆盖")
    for q in qs.values():
        if q["type"] == "choice" and not (0 <= q["answer"] < len(q["choices"])):
            bad.append(f"{q['id']}: choice 答案下标不合法")
        if q["type"] == "multi" and not (q["answers"] and all(0 <= a < len(q["choices"]) for a in q["answers"])):
            bad.append(f"{q['id']}: multi 答案下标不合法")
        if not q.get("explain"):
            bad.append(f"{q['id']}: 缺讲解")

    # ===== 第 1 题：参数计数（讲义 1–2 / HW1）=====
    def bn_params(parents):
        return sum(2 ** len(p) for p in parents)  # 二值：每节点 2^|pa| 行 × 1 自由参数
    orig = [(), (), (3,), (2,), (2,), (3, 4), (6,), (5, 6)]
    mod = [(), (), (3,), (2,), (2,), (3, 4), (6, 3), (5, 6)]  # 加边 X3→X7
    if bn_params(orig) != 18:
        bad.append(f"f-q1: 讲义 1 的通路图应为 18 个参数，重算 {bn_params(orig)}")
    want_text(qs, "f-q1", float(bn_params(mod)))

    # ===== 第 2 题：钻石网 d-分离（讲义 2 / HW1），图判据 + 精确分数数值检验 =====
    edges = [(0, 1), (0, 2), (1, 3), (2, 3)]  # A=0,B=1,C=2,D=3
    parents = {1: [0], 2: [0], 3: [1, 2]}
    dsep = make_dsep([0, 1, 2, 3], edges, parents)
    claims = [("B⊥C|A", [1], [2], [0]), ("B⊥C|D", [1], [2], [3]),
              ("B⊥C|{A,D}", [1], [2], [0, 3]), ("A⊥D|{B,C}", [0], [3], [1, 2]),
              ("A⊥D", [0], [3], [])]
    graph_verdict = [dsep(X, Y, Z) for _, X, Y, Z in claims]
    # 数值复核：用讲义 4 的钻石 CPT 逐格检验条件独立（精确分数）
    PA = {0: F(3, 5), 1: F(2, 5)}
    Pb = {(1, 1): F(7, 10), (1, 0): F(3, 10), (0, 1): F(2, 10), (0, 0): F(8, 10)}
    Pc = {(1, 1): F(1, 2), (1, 0): F(1, 2), (0, 1): F(9, 10), (0, 0): F(1, 10)}
    Pd1 = {(1, 1): F(9, 10), (1, 0): F(6, 10), (0, 1): F(3, 10), (0, 0): F(1, 10)}
    import itertools
    marg = {}
    for combo in itertools.product((0, 1), repeat=4):
        a, b, c, dd = combo
        pdd = Pd1[(b, c)] if dd == 1 else 1 - Pd1[(b, c)]
        marg[combo] = PA[a] * Pb[(a, b)] * Pc[(a, c)] * pdd
    assert sum(marg.values()) == 1

    def numeric_ci(Xi, Yi, cond):
        tot = sum(m for c, m in marg.items() if all(c[k] == v for k, v in cond.items()))
        def Pxy(x, y):
            return sum(m for c, m in marg.items()
                       if c[Xi] == x and c[Yi] == y and all(c[k] == v for k, v in cond.items())) / tot
        px = {x: Pxy(x, 0) + Pxy(x, 1) for x in (0, 1)}
        py = {y: Pxy(0, y) + Pxy(1, y) for y in (0, 1)}
        return all(Pxy(x, y) == px[x] * py[y] for x in (0, 1) for y in (0, 1))
    conds = [{"A": 1}, {"D": 1}, {"A": 1, "D": 1}, {"B": 1, "C": 1}, {}]
    names = ["A", "B", "C", "D"]
    num_verdict = []
    for (name, X, Y, Z), cond in zip(claims, conds):
        ok_all = all(numeric_ci(X[0], Y[0], {names.index(k): v for k, v in cond.items()}) for _ in [0]) \
            if cond != {"A": 1} else numeric_ci(1, 2, {0: 1}) and numeric_ci(1, 2, {0: 0})
        num_verdict.append(ok_all)
    if graph_verdict != num_verdict:
        bad.append(f"f-q2: 图判据 {graph_verdict} 与数值检验 {num_verdict} 不一致")
    if qs["f-q2"]["answers"] != [i for i, v in enumerate(graph_verdict) if v]:
        bad.append(f"f-q2: multi 答案 {qs['f-q2']['answers']} 与重算的成立集合 "
                   f"{[i for i, v in enumerate(graph_verdict) if v]} 不符")
    log.append(f"f-q2: d-分离（道德化祖先图）= {graph_verdict}，精确分数逐格条件独立检验一致")

    # ===== 第 3 题：学生网络 P(I=1|S=1)（讲义 2 / HW1），48 状态全枚举 =====
    P_D = {1: F(4, 10), 0: F(6, 10)}
    P_I = {1: F(3, 10), 0: F(7, 10)}
    PS = {1: F(8, 10), 0: F(5, 100)}
    PG = {(0, 0): [F(3, 10), F(4, 10), F(3, 10)], (0, 1): [F(9, 10), F(8, 100), F(2, 100)],
          (1, 0): [F(5, 100), F(25, 100), F(7, 10)], (1, 1): [F(1, 2), F(4, 10), F(1, 10)]}
    PL = [F(9, 10), F(6, 10), F(1, 10)]
    num_I1S1 = F(0)
    den_S1 = F(0)
    for dvl in (0, 1):
        for ivl in (0, 1):
            for gi in range(3):
                p_g = PG[(dvl, ivl)][gi]
                p_s = PS[ivl]
                p_joint = P_D[dvl] * P_I[ivl] * p_g * p_s
                den_S1 += p_joint
                if ivl == 1:
                    num_I1S1 += p_joint
    post = num_I1S1 / den_S1
    want_text(qs, "f-q3", float(post))

    # ===== 第 5 题：讲义 3 反例数值支撑（成对成立、全局失败） =====
    Pq = {(0, 0, 0): F(1, 2), (1, 1, 1): F(1, 2)}
    def P3(a, b, c):
        return Pq.get((a, b, c), F(0))
    # 图「A−B + 孤立 C」：成对性质 A⊥C|B 与 B⊥C|A 逐格成立
    def degen_ci(Xi, Yi, cond):
        tot = sum(P3(a, b, c) for a in (0, 1) for b in (0, 1) for c in (0, 1)
                  if all({0: a, 1: b, 2: c}[k] == v for k, v in cond.items()))
        if tot == 0:
            return None
        cells = {}
        for x in (0, 1):
            for y in (0, 1):
                cells[(x, y)] = sum(P3(a, b, c) for a in (0, 1) for b in (0, 1) for c in (0, 1)
                                    if {0: a, 1: b, 2: c}[Xi] == x and {0: a, 1: b, 2: c}[Yi] == y
                                    and all({0: a, 1: b, 2: c}[k] == v for k, v in cond.items())) / tot
        px = {x: cells[(x, 0)] + cells[(x, 1)] for x in (0, 1)}
        py = {y: cells[(0, y)] + cells[(1, y)] for y in (0, 1)}
        return all(cells[(x, y)] == px[x] * py[y] for x in (0, 1) for y in (0, 1))
    pw1 = all(degen_ci(0, 2, {1: v}) for v in (0, 1))   # A⊥C|B
    pw2 = all(degen_ci(1, 2, {0: v}) for v in (0, 1))   # B⊥C|A
    pC = {cv: sum(P3(a, b, cv) for a in (0, 1) for b in (0, 1)) for cv in (0, 1)}
    pAB = {(a, b): sum(P3(a, b, c) for c in (0, 1)) for a in (0, 1) for b in (0, 1)}
    gl = all(P3(a, b, c) == pC[c] * pAB[(a, b)] for a in (0, 1) for b in (0, 1) for c in (0, 1))
    if not (pw1 and pw2 and not gl):
        bad.append("f-q5: 讲义 3 反例（成对成立、全局失败）数值复核不符")
    else:
        log.append("f-q5: 数值支撑 ✓ 退化分布满足成对性质（A⊥C|B、B⊥C|A 成立）"
                   "但不满足全局性质（C⊥{A,B} 失败，P(1,1,1)=1/2 ≠ 1/4）")
    if qs["f-q5"]["answers"] != [0, 1, 3, 4]:
        bad.append("f-q5: multi 答案与讲义 3 口径不符（应为 0,1,3,4）")

    # ===== 第 6 题：三点链 MRF P(B=1)（讲义 3 / HW2），全枚举 =====
    psiAB = {(0, 0): F(2), (0, 1): F(1), (1, 0): F(1), (1, 1): F(3)}
    psiBC = {(0, 0): F(1), (0, 1): F(2), (1, 0): F(3), (1, 1): F(1)}
    Z = sum(psiAB[(a, b)] * psiBC[(b, c)]
            for a in (0, 1) for b in (0, 1) for c in (0, 1))
    PB1 = sum(psiAB[(a, 1)] * psiBC[(1, c)]
              for a in (0, 1) for c in (0, 1)) / Z
    want_text(qs, "f-q6", float(PB1))

    # ===== 第 7 题：因子乘法表项数（讲义 4 / HW2）=====
    scope = list(dict.fromkeys(["A", "B"] + ["B", "C"]))  # 辖域取并，B 只数一次
    n_entries = 3 ** len(scope)
    want_choice(qs, "f-q7", float(n_entries))

    # ===== 第 8 题：钻石网 VE，顺序 D→C→B（讲义 4 / HW2）=====
    mD = {(b, c): Pd1[(b, c)] for b in (0, 1) for c in (0, 1)}
    mC = {(a, b): sum(Pc[(a, c)] * mD[(b, c)] for c in (0, 1))
          for a in (0, 1) for b in (0, 1)}
    mB = {a: sum(Pb[(a, b)] * mC[(a, b)] for b in (0, 1)) for a in (0, 1)}
    pa_d = {a: PA[a] * mB[a] for a in (0, 1)}
    post_A = pa_d[1] / (pa_d[0] + pa_d[1])
    if post_A != F(195, 394):
        bad.append(f"f-q8: 顺序 D,C,B 的 VE 应给出 P(A=1|d=1)=195/394，重算 {post_A}")
    want_text(qs, "f-q8", float(mC[(0, 0)]))
    log.append(f"f-q8: 顺序 D,C,B 的 VE 最终 P(A=1|d=1) = {float(post_A):.4f}（与讲义顺序 D,B,C 一致）")

    # ===== 第 9 题：拉普拉斯平滑（讲义 5 / HW3）=====
    n11, n10 = 5, 1
    want_text(qs, "f-q9", float(F(n11 + 1, n11 + n10 + 2)))

    # ===== 第 10 题：GMM M 步（讲义 5–6 / HW3）=====
    x = [0, 2, 4]
    tau1 = [F(4, 5), F(1, 2), F(1, 5)]
    N1 = sum(tau1)
    mu1 = sum(t * xx for t, xx in zip(tau1, x)) / N1
    pi1 = N1 / F(3)
    want_choice(qs, "f-q10", float(mu1))
    check_distractors(qs, "f-q10", {
        float(sum(t * xx for t, xx in zip(tau1, x))): "忘了除以 N1",
        float(F(sum(x), 3)): "不计权样本均值",
        float(sum(t * xx for t, xx in zip(tau1, x)) / 3): "除以 N=3",
    })
    log.append(f"f-q10: 顺带 π₁ = N₁/N = {float(pi1)}")

    # ===== 第 13 题：前向算法一步（讲义 6 / HW3），递推 + 暴力对拍 =====
    pi = {0: F(6, 10), 1: F(4, 10)}          # 0=雨 1=晴
    Atr = {(0, 0): F(7, 10), (0, 1): F(3, 10), (1, 0): F(3, 10), (1, 1): F(7, 10)}
    Bem = {(0, 0): F(9, 10), (0, 1): F(1, 10), (1, 0): F(2, 10), (1, 1): F(8, 10)}  # (state, obs) obs: 0=伞 1=无伞
    obs = [1, 0, 0]                          # 无伞, 伞, 伞
    alpha = [{j: pi[j] * Bem[(j, obs[0])] for j in (0, 1)}]
    for t in (1, 2):
        alpha.append({j: sum(alpha[t - 1][i] * Atr[(i, j)] for i in (0, 1)) * Bem[(j, obs[t])]
                     for j in (0, 1)})
    brute_a2 = sum(pi[y1] * Bem[(y1, obs[0])] * Atr[(y1, 0)] * Bem[(0, obs[1])] for y1 in (0, 1))
    if alpha[1][0] != brute_a2:
        bad.append("f-q13: 前向递推与暴力枚举不一致")
    want_choice(qs, "f-q13", float(alpha[1][0]))
    pre_emission = sum(alpha[0][i] * Atr[(i, 0)] for i in (0, 1))
    check_distractors(qs, "f-q13", {
        float(pre_emission): "忘乘发射概率",
        float(max(alpha[0][i] * Atr[(i, 0)] for i in (0, 1)) * Bem[(0, obs[1])]): "把求和换成 max（Viterbi δ）",
        float(alpha[0][0] * Atr[(0, 0)] * Bem[(0, obs[1])]): "只算「从雨来」一路",
    })

    # ===== 第 14 题：Viterbi（讲义 6 / HW3），递推 + 全路径暴力 =====
    delta = [{j: pi[j] * Bem[(j, obs[0])] for j in (0, 1)}]
    bp = [{}]
    for t in (1, 2):
        nd, nb = {}, {}
        for j in (0, 1):
            cands = {i: delta[t - 1][i] * Atr[(i, j)] for i in (0, 1)}
            best = max(cands, key=cands.get)
            nd[j] = cands[best] * Bem[(j, obs[t])]
            nb[j] = best
        delta.append(nd)
        bp.append(nb)
    paths = {}
    for p in itertools.product((0, 1), repeat=3):
        w = pi[p[0]] * Bem[(p[0], obs[0])]
        for t in (1, 2):
            w *= Atr[(p[t - 1], p[t])] * Bem[(p[t], obs[t])]
        paths[p] = w
    best_path = max(paths, key=paths.get)
    y3 = max(delta[2], key=delta[2].get)
    back = (bp[1][bp[2][y3]], bp[2][y3], y3)
    if back != best_path:
        bad.append(f"f-q14: Viterbi 回溯 {back} 与暴力最优 {best_path} 不一致")
    want_choice(qs, "f-q14", float(paths[best_path]))
    sorted_paths = sorted(paths.values(), reverse=True)
    pobs = sum(paths.values())
    opt_names = {best_path: None}
    check_distractors(qs, "f-q14", {
        float(sorted_paths[1]): "次优路径概率",
        float(paths[(1, 1, 0)]): "（晴,晴,雨）路径概率",
        float(pobs): "全部路径概率之和 P(x)",
    })
    log.append(f"f-q14: 最优路径 {[('雨','晴')[i] for i in best_path]}，联合概率 {float(paths[best_path]):.6f}；"
               f"P(x) = {float(pobs):.6f}（前向口径 {float(sum(alpha[2].values())):.6f}）")

    # ===== 第 15 题：MH 接受率（讲义 8 / HW4）+ 20 万步模拟 =====
    pt_a, pt_b = F(3), F(5)
    A_ab = min(F(1), pt_a / pt_b)  # 对称翻转提议，Q 相消
    want_text(qs, "f-q15", float(A_ab))
    pi_a = pt_a / (pt_a + pt_b)
    theo_rate = float(pi_a * 1 + (1 - pi_a) * A_ab)
    random.seed(42)
    st, acc, n = 1, 0, 200000
    cnt = [0, 0]
    for _ in range(n):
        cand = 1 - st
        ap = min(1.0, float(pt_a / pt_b) if st == 1 else float(pt_b / pt_a))
        if random.random() < ap:
            st, acc = cand, acc + 1
        cnt[st] += 1
    if abs(acc / n - theo_rate) > 0.01 or abs(cnt[0] / n - float(pi_a)) > 0.01:
        bad.append(f"f-q15: MH 模拟与理论不符（接受率 {acc/n:.4f} vs {theo_rate:.4f}；"
                   f"频率 {cnt[0]/n:.4f} vs {float(pi_a):.4f}）")
    log.append(f"f-q15: 模拟 {n} 步：接受率 {acc/n:.4f} ≈ 理论 {theo_rate:.4f}，"
               f"平稳频率 ({cnt[0]/n:.4f}, {cnt[1]/n:.4f}) ≈ ({float(pi_a)}, {1-float(pi_a)})")

    # ===== 第 16 题：Gibbs 全条件（讲义 8 / HW4），3 变量全枚举 =====
    PAq = {1: F(4, 10), 0: F(6, 10)}
    PBq = {1: F(1, 2), 0: F(1, 2)}
    PCq = {(1, 1): F(9, 10), (1, 0): F(6, 10), (0, 1): F(3, 10), (0, 0): F(1, 10)}
    def jointV(a, b, c):
        return PAq[a] * PBq[b] * (PCq[(a, b)] if c == 1 else 1 - PCq[(a, b)])
    num16 = jointV(1, 1, 1)
    den16 = jointV(0, 1, 1) + jointV(1, 1, 1)
    want_text(qs, "f-q16", float(num16 / den16))

    # ===== 第 17 题：ELBO（讲义 7 / HW4）=====
    qz = {0: F(1, 2), 1: F(1, 2)}
    pxz = {0: F(2, 10), 1: F(6, 10)}
    elbo = float(sum(qz[z] * math.log(float(pxz[z] / qz[z])) for z in (0, 1)))
    logpx = math.log(float(sum(pxz.values())))
    eq_logp = float(sum(qz[z] * math.log(float(pxz[z])) for z in (0, 1)))
    want_choice(qs, "f-q17", elbo)
    check_distractors(qs, "f-q17", {
        logpx: "对数似然 log p(x)（q=后验时才取等）",
        eq_logp: "E_q[log p(x,z)]（丢了熵项）",
        logpx - elbo: "KL gap（log p − ELBO）",
    })

    # ===== 第 18 题：平均场更新 σ(0.9)（讲义 7 / HW4）=====
    m1 = 0.5
    # 独立推导：E_{q1}[log p] 在 z2=1 处 = 0.5 + 0.8·m1（z2=0 处为 0）
    e1 = 0.5 + 0.8 * m1
    m2 = math.exp(e1) / (math.exp(e1) + math.exp(0.0))
    if abs(m2 - 1 / (1 + math.exp(-0.9))) > 1e-12:
        bad.append("f-q18: 平均场更新的两种推导不一致")
    want_text(qs, "f-q18", m2)

    # ===== 概念题：只查下标（讲义 9 重参数化等）=====
    want_choice(qs, "f-q19", None)
    for qid in ("f-q4", "f-q11", "f-q12", "f-q20"):
        q = qs[qid]
        if q["type"] != "multi":
            bad.append(f"{qid}: 按 multi 概念题验算，但 JSON 里是 {q['type']}")

    kinds = {t: sum(1 for q in qs.values() if q["type"] == t) for t in ("choice", "text", "multi")}
    print(f"cmu10-708-final：{len(qs)} 题、共 {total} 分；choice {kinds['choice']} / text {kinds['text']} / multi {kinds['multi']}")
    print(f"钻石网 VE 两种消除顺序汇合：P(A=1|d=1) = {float(post_A):.4f}（195/394）；"
          f"HMM 递推与全路径暴力枚举对拍一致")
    for line in log:
        print("✓", line)
    if bad:
        for b in bad:
            print("✗", b)
        raise SystemExit(1)
    print("✓ 全部计算题独立重算吻合，选择题下标合法，讲义 1–9 每讲至少 1 题")


if __name__ == "__main__":
    main()
