"""data100 结课考核答案独立验算：重算全部数值/回归/概率题，与 data100-final.json 里的答案逐一比对。

不看 gen_exam.py 的中间变量，只按题面条件重新推导，两头独立才算验算。
用法（仓库根）：python3 scripts/courses/data100/verify_exam.py
"""

import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "../../.."))
EXAM = json.load(open(os.path.join(ROOT, "content/exams/data100-final.json"), encoding="utf8"))

qs = {q["id"]: q for s in EXAM["sections"] for q in s["questions"]}
problems = []


def check(qid, got, want, what):
    ok = abs(got - want) < 1e-9 if isinstance(want, float) else got == want
    problems.append((qid, what, ok, f"重算={got!r} 卷面={want!r}"))
    return ok


import itertools

# q2-regex：正则捕获组
_m = re.search(r"[A-Za-z]+(\d+)", "abc123def456")
assert _m is not None
check("q2-regex", _m.group(1),
      qs["q2-regex"]["accept"][0], "正则捕获组")

# q7-dice：和为 7 的概率 = 6/36；正确选项的下标 1 的选项文字是 1/6
n7 = sum(1 for a in range(1, 7) for b in range(1, 7) if a + b == 7)
p7 = n7 / 36
choice = qs["q7-dice"]
check("q7-dice", p7, 1 / 6, "骰子概率")
assert "1/6" in choice["choices"][choice["answer"]], "q7-dice 正确选项应为 1/6"

# q9-slr：斜率 2（选项核对 text accept）
xs, ys = [1, 2, 3, 4], [2, 4, 6, 8]
mx, my = sum(xs) / 4, sum(ys) / 4
slope = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / sum((x - mx) ** 2 for x in xs)
check("q9-slr", float(qs["q9-slr"]["accept"][0]), slope, "回归斜率")

# q10-residual：残差 0.5，正确选项下标
check("q10-residual", 5 - 4.5, 0.5, "残差")
assert qs["q10-residual"]["answer"] == 1 and "0.5" in qs["q10-residual"]["choices"][1], "q10 选项"

# q11-loss：multi 全选
assert qs["q11-loss"]["answers"] == [0, 1, 2, 3], "q11-loss 应四项全对"
problems.append(("q11-loss", "multi 下标", True, "[0,1,2,3]"))

# q12-ridge / q1 / q3 / q4 / q5 / q6 / q8 / q14 / q18 / q20：概念题，答案下标核对
CONCEPT = {
    "q1-lifecycle": 0, "q3-granularity": 0, "q4-missing": 1, "q5-histogram": 0,
    "q6-sampling": 0, "q8-clt": 1, "q12-ridge": 0, "q14-bias": 0, "q15-sql-groupby": 0,
    "q18-auc": 0, "q20-kmeans": 0,
}
for qid, idx in CONCEPT.items():
    assert qs[qid]["answer"] == idx, f"{qid} 答案下标应为 {idx}"
    problems.append((qid, "概念题下标", True, f"{idx}"))

# q13-se：σ/√n = 1
check("q13-se", 10 / 100 ** 0.5, float(qs["q13-se"]["accept"][0]), "样本均值标准差")

# q15-sql-groupby：重算 SQL 语义
orders = [("alice", 30), ("bob", 10), ("alice", 20), ("carol", 40), ("bob", 5)]
rows = sorted((c, sum(a for cc, a in orders if cc == c)) for c in {c for c, _ in orders})
assert rows == [("alice", 50), ("bob", 15), ("carol", 40)], "q15 SQL 重算"
assert "alice 50" in qs["q15-sql-groupby"]["choices"][qs["q15-sql-groupby"]["answer"]]
problems.append(("q15-sql-groupby", "SQL 重算", True, rows))

# q16-sql-count
cnt = sum(1 for _, a in orders if a >= 20)
check("q16-sql-count", cnt, int(qs["q16-sql-count"]["accept"][0]), "SQL COUNT")

# q17-precision：30/40 = 0.75；accept 里每种写法都要与 0.75 等价
tp, fp, fn, tn = 30, 10, 20, 40
prec = tp / (tp + fp)
for acc in qs["q17-precision"]["accept"]:
    val = {"75%": 0.75, "75": 0.75, "3/4": 0.75}.get(acc, None)
    if val is None:
        val = float(acc)
    check("q17-precision", val, prec, f"accept 写法 {acc}")
check("q17-precision", prec, 0.75, "precision 数值")
rec = tp / (tp + fn)
acc_ = (tp + tn) / 100
f1 = 2 * prec * rec / (prec + rec)
check("q17-precision", rec, 0.6, "recall（讲解里的数字）")
check("q17-precision", acc_, 0.7, "accuracy（讲解里的数字）")
check("q17-precision", round(f1, 4), 0.6667, "F1（讲解里的数字）")

# q19-pca：9/12 = 0.75
check("q19-pca", 9 / 12, 0.75, "PCA 方差占比")
for acc in qs["q19-pca"]["accept"]:
    val = {"75%": 0.75, "75": 0.75, "3/4": 0.75}.get(acc, None)
    if val is None:
        val = float(acc)
    assert abs(val - 0.75) < 1e-9, f"q19-pca accept 写法 {acc}"
problems.append(("q19-pca", "accept 全写法", True, "0.75"))

# 结构：题数、总分、题号唯一、item 匹配
n = len(qs)
pts = sum(q["points"] for q in qs.values())
assert len(qs) == len([q for s in EXAM["sections"] for q in s["questions"]]) == 20, "题数应为 20"
assert pts == 100, f"总分应为 100，实际 {pts}"
assert EXAM["item"] == "exam-final", "item 必须匹配 course.json 的 exam-final 条目"
problems.append(("exam", "结构", True, f"{n} 题 / {pts} 分 / item=exam-final"))

bad = [p for p in problems if not p[2]]
for qid, what, ok, detail in problems:
    print(f"{'✔' if ok else '✘'} {qid} {what}: {detail}")
print("验算通过" if not bad else f"验算失败 {len(bad)} 项")
raise SystemExit(1 if bad else 0)
