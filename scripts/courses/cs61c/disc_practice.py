"""讨论课练手题生成：把官方预习自测的判断题改编成站内练手题（choice：对/错），写进 practice.py 的格式。

与 disc_pages.py 同一套解析；只收有官方答案（True/False）的题，每节课最多 4 道。
生成结果追加到 scripts/courses/cs61c/practice.py 的 PRACTICE 字典（由接线脚本合并进 course.json）。
"""

import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import disc_pages as D  # noqa: E402

# 每节收几题（预习自测里能自动判的判断题）
CAP = 4


def disc_practice(n):
    if n == 4:
        pre, sols = D.read(n, ""), D.read(n, "-sols")  # disc04 用练习册
        label = "讨论课 4 练习册"
    else:
        pre, sols = D.read(n, "-pre"), D.read(n, "-pre-sols")
        label = f"讨论课 {n} 预习自测"
    items = D.parse_items(pre) if pre else []
    solmap = D.parse_solutions(sols) if sols else {}
    out = []
    for num, text in items:
        if len(out) >= CAP:
            break
        if num not in solmap or not solmap[num][0]:
            continue
        verdict, body = solmap[num]
        answer_idx = 0 if verdict == "True" else 1
        statement = text
        # 判断题的陈述里常带 "True or False:" 前缀，去掉
        statement = re.sub(r"^True or False:\s*", "", statement, flags=re.I)
        # 题干截断（保持完整句）
        if len(statement) > 220:
            statement = statement[:220].rsplit(" ", 1)[0] + "……"
        explain = re.sub(r"\s+", " ", body or "").strip()
        if len(explain) > 260:
            explain = explain[:260].rsplit(" ", 1)[0] + "……（完整推理见官方答案 PDF）"
        zh_verdict = "对" if verdict == "True" else "错"
        out.append({
            "id": f"disc{n:02d}-pre-{num.replace('.', '-')}",
            "type": "choice",
            "prompt": f"判断正误（官方{label} {num}）：{statement}",
            "options": ["对", "错"],
            "answer": answer_idx,
            "explain": f"官方答案：{zh_verdict}。{explain}",
            "origin": "official",
        })
    return out


def main():
    body = {}
    total = 0
    for n in range(4, 14):
        qs = disc_practice(n)
        if qs:
            body[f"disc{n:02d}"] = qs
            total += len(qs)
            print(f"disc{n:02d}: {len(qs)} 题")
    out = (
        '"""讨论课 4–13 预习自测改编练手题（由 disc_practice.py 从官方 PDF 自动生成，不要手改）。"""\n'
        + "PRACTICE_DISC = " + repr(body) + "\n"
    )
    path = os.path.join(HERE, "practice_disc.py")
    open(path, "w", encoding="utf8").write(out)
    print("written", path, "total", total)


if __name__ == "__main__":
    main()
