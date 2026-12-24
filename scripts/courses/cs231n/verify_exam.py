#!/usr/bin/env python3
"""复核 content/exams/cs231-final.json 里全部计算题的数值答案。

用独立实现重算每道计算题，与考核 JSON 的 accept 列表比对；选择题只检查答案
下标在选项范围内。用法：python3 scripts/courses/cs231n/verify_exam.py
"""

import json
import math
import os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "../../.."))
EXAM = os.path.join(ROOT, "content/exams/cs231-final.json")


def close(a: float, b: float) -> bool:
    return abs(a - b) < 1e-6 or abs(a - b) < 1e-4 * max(abs(a), abs(b), 1)


def main() -> None:
    d = json.load(open(EXAM, encoding="utf8"))
    qs = {q["id"]: q for s in d["sections"] for q in s["questions"]}
    bad = []

    def want(qid: str, values: list[float]) -> None:
        """values：独立重算出的全部可接受数值；必须与 JSON accept 里的每个数都吻合。"""
        for v in values:
            ok = any(close(v, float(x)) for x in qs[qid]["accept"])
            if not ok:
                bad.append(f"{qid}: 重算 {v!r} 不在 accept {qs[qid]['accept']} 里")

    # 第 1 题：L2 距离 sqrt(4²+3²)
    want("f-q1", [math.hypot(4, 3)])
    # 第 3 题：hinge max(0, 1.5-2.5+1)
    want("f-q3", [max(0.0, 1.5 - 2.5 + 1.0)])
    # 第 4 题：softmax e²/(e²+e)
    e = math.exp
    want("f-q4", [e(2) / (e(2) + e(1))])
    # 第 6 题：f=x·y 在 (4,3)，∂f/∂y = x = 4
    want("f-q6", [4.0])
    # 第 8 题：δ(3×1)·hᵀ(1×5) → 3×5（形状题，accept 是文本，跳过数值比对）
    # 第 10 题：conv (32+2*1-4)/2+1 = 16（整除）
    assert (32 + 2 * 1 - 4) % 2 == 0
    want("f-q10", [float((32 + 2 * 1 - 4) // 2 + 1)])
    # 第 11 题：3×3×3+1 = 28
    want("f-q11", [float(3 * 3 * 3 + 1)])
    # 第 13 题：pool (64-2)/2+1 = 32
    want("f-q13", [float((64 - 2) // 2 + 1)])
    # 第 17 题：√4 = 2
    want("f-q17", [math.sqrt(4)])
    # 选择题下标检查
    for s in d["sections"]:
        for q in s["questions"]:
            if q["type"] == "choice" and not (0 <= q["answer"] < len(q["choices"])):
                bad.append(f"{q['id']}: 选择题答案下标 {q['answer']} 超范围")

    total = sum(q["points"] for s in d["sections"] for q in s["questions"])
    print(f"cs231-final：{len(qs)} 题、共 {total} 分")
    if bad:
        for b in bad:
            print("✗", b)
        raise SystemExit(1)
    print("✓ 全部计算题数值答案独立重算吻合，选择题下标合法")


if __name__ == "__main__":
    main()
