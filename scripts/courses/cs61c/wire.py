"""把新写的页面和练手题接进 content/courses/cs61c/course.json（一次性接线，build.py 重跑时以此为旧版输入）。

- 给原本只有外链的条目加 pages（页面 .md/.en.md 已在同目录）；
- 练手题以 practice.py 的 PRACTICE（含 practice2、practice_disc 合并）为准整条替换；
- 条目 id、标题、学时、optional、链接、视频一律不动（进度记录挂在条目 id 上）。

用法（在仓库根目录）：python3 scripts/courses/cs61c/wire.py
"""

import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "../../.."))
COURSE = os.path.join(ROOT, "content/courses/cs61c/course.json")

sys.path.insert(0, HERE)
from practice import PRACTICE  # noqa: E402

# 每个条目的页面（id = 条目 id，文件 <id>.md / <id>.en.md 同目录）
PAGE_TITLES = {
    "guide": "学习指南",
    "lec01": "课程介绍（站内整理要点）",
    "lec34": "官方课程笔记（英文）",
    "lec35": "客座讲座要点（站内整理）",
    "lec38": "客座讲座要点（站内整理）",
    "lec39": "客座讲座要点（站内整理）",
    "lec40": "总结与复习要点（站内整理）",
    "lab00": "实验指南（站内说明）", "lab01": "实验说明摘要（站内）", "lab02": "实验说明摘要（站内）",
    "lab03": "实验说明摘要（站内）", "lab04": "实验说明摘要（站内）",
    "lab05": "实验指南（站内教程）",
    "lab06": "实验指南（站内教程）",
    "lab07": "实验指南（站内说明）",
    "disc01": "练习册选编（官方）", "disc02": "练习册选编（官方）", "disc03": "练习册选编（官方）",
    "disc04": "练习册选编（官方）", "disc05": "练习册选编（官方）", "disc06": "练习册选编（官方）",
    "disc07": "练习册选编（官方）", "disc08": "练习册选编（官方）", "disc09": "练习册选编（官方）",
    "disc10": "练习册选编（官方）", "disc11": "练习册选编（官方）", "disc12": "练习册选编（官方）",
    "disc13": "练习册选编（官方）",
    "hw01": "作业指南（站内说明）", "hw02": "作业指南（站内说明）", "hw03": "作业指南（站内说明）",
    "hw04": "作业指南（站内说明）", "hw05": "作业指南（站内说明）", "hw06": "作业指南（站内说明）",
    "hw07": "作业指南（站内说明）", "hw08": "作业指南（站内说明）", "hw09": "作业指南（站内说明）",
    "hw10": "作业指南（站内说明）",
    "proj1": "项目指南（站内说明）", "proj2": "项目指南（站内说明）",
    "proj3": "项目指南（站内说明）", "proj4": "项目指南（站内说明）",
    "exam-quest": "考核说明（站内说明）", "exam-mt1": "考核说明（站内说明）",
    "exam-mt2": "考核说明（站内说明）", "exam-final": "考核说明（站内说明）",
}


def main():
    course = json.load(open(COURSE, encoding="utf8"))
    items = {it["id"]: it for m in course["modules"] for it in m["items"]}
    changed_pages, changed_practice = [], []
    for iid, it in items.items():
        if iid in PAGE_TITLES:
            zh = os.path.join(os.path.dirname(COURSE), f"{iid}.md")
            if os.path.exists(zh) and not it.get("pages"):
                it["pages"] = [{"id": iid, "title": PAGE_TITLES[iid]}]
                changed_pages.append(iid)
        if iid in PRACTICE:
            new = PRACTICE[iid]
            if it.get("practice") != new:
                it["practice"] = new
                changed_practice.append(iid)
    json.dump(course, open(COURSE, "w", encoding="utf8"), ensure_ascii=False, indent=1)
    open(COURSE, "a", encoding="utf8").write("\n")
    print(f"页面接线 {len(changed_pages)} 个条目：{changed_pages}")
    print(f"练手题替换 {len(changed_practice)} 个条目：{changed_practice}")
    total_q = sum(len(PRACTICE[k]) for k in changed_practice)
    print(f"共 {total_q} 道题")


if __name__ == "__main__":
    main()
