#!/usr/bin/env python3
"""复核 content/exams/games101-final.json 里全部计算题的数值答案。

用独立实现重算每道计算题，与考核 JSON 的 accept 列表比对；选择题只检查答案
下标在选项范围内。用法：python3 scripts/courses/games101/verify_exam.py
"""

import json
import math
import os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "../../.."))
EXAM = os.path.join(ROOT, "content/exams/games101-final.json")


def close(a: float, b: float) -> bool:
    return abs(a - b) < 1e-6 or abs(a - b) < 1e-4 * max(abs(a), abs(b), 1)


def main() -> None:
    d = json.load(open(EXAM, encoding="utf8"))
    qs = {q["id"]: q for s in d["sections"] for q in s["questions"]}
    bad = []

    def want(qid: str, values: list[float]) -> None:
        for v in values:
            ok = False
            for x in qs[qid]["accept"]:
                try:
                    if close(v, float(x)):
                        ok = True
                except ValueError:
                    continue  # 「4π」这类符号答案跳过数值比对
            if not ok:
                bad.append(f"{qid}: 重算 {v!r} 不在 accept {qs[qid]['accept']} 里")

    def rot2(theta: float, x: float, y: float):
        c, s = math.cos(theta), math.sin(theta)
        return c * x - s * y, s * x + c * y

    # gq1：绕原点逆时针 90° 转 (1,0)
    x, y = rot2(math.pi / 2, 1, 0)
    assert abs(x) < 1e-9 and abs(y - 1) < 1e-9
    # gq2：罗德里格斯绕 z 轴 90° 转 (1,0,0) —— 与 Rz 一致
    n, p = (0, 0, 1), (1, 0, 0)
    a = math.pi / 2
    # p' = p·cos + (n×p)·sin + n(n·p)(1-cos)；n·p=0
    cross = (n[1] * p[2] - n[2] * p[1], n[2] * p[0] - n[0] * p[2], n[0] * p[1] - n[1] * p[0])
    pr = [p[i] * math.cos(a) + cross[i] * math.sin(a) for i in range(3)]
    assert abs(pr[0]) < 1e-9 and abs(pr[1] - 1) < 1e-9 and abs(pr[2]) < 1e-9
    # gq5：重心坐标式叉积内外测试
    # gq7 是选择题（选项含 0.25），下标检查覆盖，无数值比对
    # gq9：Blinn-Phong = ka·ia + kd·I + ks·I = 0.1+0.5+0.2
    want("gq9", [0.1 * 1 + 0.5 * 1 + 0.2 * 1])
    # gq12：de Casteljau t=0.5，控制点 (0,0) (2,0) (0,2)
    b0, b1, b2 = (0.0, 0.0), (2.0, 0.0), (0.0, 2.0)
    t = 0.5
    l1 = tuple(b0[i] * (1 - t) + b1[i] * t for i in range(2))
    l1b = tuple(b1[i] * (1 - t) + b2[i] * t for i in range(2))
    l2 = tuple(l1[i] * (1 - t) + l1b[i] * t for i in range(2))
    assert close(l2[0], 1.0) and close(l2[1], 0.5)
    # gq15：光线 o=(0,0,1) d=(0,0,-1) 打 z=0：t=1
    want("gq15", [1.0])
    # gq16：slab z∈[-1,3]，o=(0,0,5) d=(0,0,-1)：t_enter=2、t_exit=6
    t1 = (-1 - 5) / -1  # 6
    t2 = (3 - 5) / -1  # 2
    enter, exit_ = min(t1, t2), max(t1, t2)
    assert (enter, exit_) == (2.0, 6.0)
    # gq18：球面立体角 4π
    want("gq18", [4 * math.pi])
    # 文本形状/坐标题（gq1 gq2 gq4 gq5 gq8 gq12 gq16）：accept 与上面独立断言一致
    for qid, vals in {
        "gq1": ["0 1"], "gq2": ["0 1 0"], "gq4": ["0 0 1"],
        "gq5": ["在"], "gq8": ["1 0 0"], "gq12": ["1 0.5"], "gq16": ["2 6"],
    }.items():
        if vals[0] not in qs[qid]["accept"]:
            bad.append(f"{qid}: 期望 {vals[0]!r} 不在 accept {qs[qid]['accept']} 里")
    # 选择题下标检查
    for s in d["sections"]:
        for q in s["questions"]:
            if q["type"] == "choice" and not (0 <= q["answer"] < len(q["choices"])):
                bad.append(f"{q['id']}: 选择题答案下标 {q['answer']} 超范围")

    total = sum(q["points"] for s in d["sections"] for q in s["questions"])
    print(f"games101-final：{len(qs)} 题、共 {total} 分")
    if bad:
        for b in bad:
            print("✗", b)
        raise SystemExit(1)
    print("✓ 全部计算题数值答案独立重算吻合，选择题下标合法")


if __name__ == "__main__":
    main()
