#!/usr/bin/env python3
"""复核 content/exams/cs224n-final.json 里全部计算题的数值答案。

独立实现重算每道计算题，与考核 JSON 逐题比对：
- text 题：重算值必须与 accept 里每个数值写法吻合（写法按自身小数位数正确舍入；
  「80%」这类百分数写法按百分数折算），且至少一个 accept 吻合；
- choice 题（数值选项）：answer 指向的选项必须等于重算值，其余选项必须与它不同；
- 依存转移步数：用一个小型 arc-standard 模拟器把句子真正解析一遍（先用官方幻灯片
  「I ate fish」6 步的例子校准口径，再算 4 词句子）；
- 结构：20 题、100 分、题号唯一、choice/multi 下标合法、讲义 1–11 每讲至少 1 题、
  item 与 content/courses/cs224n/course.json 的考核条目一致。
用法：python3 scripts/courses/cs224n/verify_exam.py
"""

import json
import math
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "../../.."))
EXAM = os.path.join(ROOT, "content/exams/cs224n-final.json")
COURSE = os.path.join(ROOT, "content/courses/cs224n/course.json")

bad = []
log = []


def _tok(s):
    t = s.replace("−", "-")
    return re.search(r"[-+]?\d+(?:\.\d+)?", t), t


def num(s):
    """从答案写法里抽出数值；百分数折成小数（「80%」→ 0.8）。"""
    m, t = _tok(s)
    if not m:
        return None
    x = float(m.group())
    return x / 100.0 if "%" in t else x


def rounding_ok(computed, s):
    """accept 写法 s 是否为重算值按自身小数位数的正确舍入。非数值写法返回 None。"""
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


def arc_standard_steps(heads):
    """arc-standard 模拟器（官方讲义 3 / wi23 幻灯片口径）。

    heads[k] 是第 k+1 号词的头（0 = ROOT）。返回从初始构型（栈上只有 ROOT、
    缓冲里是全部词）到终型（栈上只剩 ROOT、缓冲为空）的转移步数。
    LEFT-ARC：头=栈顶、弹次栈顶；RIGHT-ARC：头=次栈顶、弹栈顶（须其依存全部挂好）。
    """
    n = len(heads)
    head = {k + 1: h for k, h in enumerate(heads)}
    kids = {k: [] for k in range(0, n + 1)}
    for child, h in head.items():
        kids[h].append(child)
    done = set()
    stack, buf, steps = [0], list(range(1, n + 1)), 0
    while buf or len(stack) > 1:
        if (len(stack) >= 2 and head.get(stack[-2]) == stack[-1] and stack[-2] != 0
                and all((stack[-2], d) in done for d in kids[stack[-2]])):
            done.add((stack[-1], stack[-2]))  # LEFT-ARC
            stack.pop(-2)
        elif (len(stack) >= 2 and head.get(stack[-1]) == stack[-2]
                and all((stack[-1], d) in done for d in kids[stack[-1]])):
            done.add((stack[-2], stack[-1]))  # RIGHT-ARC
            stack.pop()
        elif buf:
            stack.append(buf.pop(0))  # SHIFT
        else:
            raise ValueError("卡死：树不投射或口径不符")
        steps += 1
    assert len(done) == n, "应恰好建 n 条弧"
    return steps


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
    if (d.get("id"), d.get("course"), d.get("item")) != ("cs224n-final", "cs224n", "exam-final"):
        bad.append("id/course/item 与规范不符")
    if len(d["sections"]) != 5 or any(len(s["questions"]) != 4 for s in d["sections"]):
        bad.append("应为 5 个大题 × 各 4 题")
    if any(q["points"] != 5 for q in qs.values()):
        bad.append("每题应 5 分")
    course = json.load(open(COURSE, encoding="utf8"))
    items = [it for m in course["modules"] for it in m["items"]]
    if not any(it.get("id") == "exam-final" and it.get("kind") == "exam" for it in items):
        bad.append("course.json 里没有 item=exam-final 的考核条目")
    for k in range(1, 12):  # 讲义 1–11 每讲至少 1 题
        if not any(re.search(rf"讲义 {k}(?!\d)", q["prompt"]) for q in qs.values()):
            bad.append(f"讲义 {k} 没有任何题目覆盖")
    for q in qs.values():
        if q["type"] == "multi" and not (q["answers"] and all(0 <= a < len(q["choices"]) for a in q["answers"])):
            bad.append(f"{q['id']}: multi 答案下标不合法")
        if not q.get("explain"):
            bad.append(f"{q['id']}: 缺讲解")

    e = math.exp
    # 第 1 题：负采样 σ(2)（讲义 1 / 作业 A2）
    want_text(qs, "f-q1", 1 / (1 + e(-2)))
    # 第 2 题：softmax (2,1,0) 第一项（讲义 1 / 作业 A2）
    want_choice(qs, "f-q2", e(2) / (e(2) + e(1) + e(0)))
    # 第 4 题：PPMI = ln[(2/18)/((2/10)(3/10))]（讲义 1 / 作业 A1 玩具语料）
    want_text(qs, "f-q4", math.log((2 / 18) / ((2 / 10) * (3 / 10))))
    # 第 5 题：交叉熵 −ln(e²/(e²+e))（讲义 2 / 作业 A2）
    want_choice(qs, "f-q5", -math.log(e(2) / (e(2) + e(1))))
    # 第 6 题：窗口特征 (2c+1)d = 5×50（讲义 2 / 作业 A3）
    want_choice(qs, "f-q6", float((2 * 2 + 1) * 50))
    # 第 7 题：arc-standard 4 词句子步数（讲义 3 / 作业 A3），模拟器真跑
    sim_3 = arc_standard_steps([2, 0, 2])      # I ate fish：官方幻灯片例子，应 6 步
    sim_4 = arc_standard_steps([2, 0, 4, 2])   # I ate an apple：I←ate, ate←ROOT, an←apple, apple←ate
    if sim_3 != 6:
        bad.append(f"模拟器口径异常：官方幻灯片「I ate fish」应 6 步，实际 {sim_3}")
    want_text(qs, "f-q7", float(sim_4))
    # 第 9 题：PPL = exp(平均 NLL) = 64^(1/4)（讲义 4 / 作业 A4）
    probs = [0.5, 0.5, 0.25, 0.25]
    want_choice(qs, "f-q9", e(sum(-math.log(p) for p in probs) / len(probs)))
    # 第 11 题：BLEU 简短惩罚 e^{min(0, 1−10/8)}（讲义 6 / 作业 A4）
    want_text(qs, "f-q11", e(min(0.0, 1 - 10 / 8)))
    # 第 14 题：512/8 = 64 每头，√64 = 8（讲义 7 / 作业 A5）
    want_text(qs, "f-q14", math.sqrt(512 / 8))
    # 第 16 题：BERT 选中位置里 80% 换 	@+$^$?（讲义 8 / BERT 论文）
    want_choice(qs, "f-q16", 0.80)
    # 第 18 题：RAG 边缘化 0.7×0.2 + 0.3×0.1（讲义 10 / RAG 论文）
    want_text(qs, "f-q18", 0.7 * 0.2 + 0.3 * 0.1)
    # 概念选择题只查下标：LSTM（讲义 5）、beam 长度归一（讲义 6）、注意力复杂度（讲义 7）、RLHF 次序（讲义 9）
    for qid in ("f-q10", "f-q12", "f-q13", "f-q17"):
        want_choice(qs, qid, None)

    kinds = {t: sum(1 for q in qs.values() if q["type"] == t) for t in ("choice", "text", "multi")}
    print(f"cs224n-final：{len(qs)} 题、共 {total} 分；choice {kinds['choice']} / text {kinds['text']} / multi {kinds['multi']}")
    print(f"arc-standard 模拟器：I ate fish（3 词）→ {sim_3} 步（对照官方幻灯片 6 步）；"
          f"I ate an apple（4 词）→ {sim_4} 步 = 2n")
    for line in log:
        print("✓", line)
    if bad:
        for b in bad:
            print("✗", b)
        raise SystemExit(1)
    print("✓ 全部计算题独立重算吻合，选择题下标合法，讲义 1–11 每讲至少 1 题")


if __name__ == "__main__":
    main()
