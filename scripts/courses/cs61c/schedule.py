"""把 CS61C 2026 秋季官网首页的课表解析成结构化数据。

用法：python3 scripts/courses/cs61c/schedule.py  → 打印 JSON
输入：.staging/course-cache/cs61c/fa26-index.html（官网首页缓存）：
    curl -sL -A 'Mozilla/5.0' https://cs61c.org/fa26/ -o .staging/course-cache/cs61c/fa26-index.html
表格 8 列：周、日期、讲座、考试、讨论课、实验、作业、项目（rowspan 展开还原）。
"""

import html
import json
import os
import re

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../.."))
SITE = os.path.join(ROOT, ".staging/course-cache/cs61c/fa26-index.html")
BASE = "https://cs61c.org"


def _text(cell):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", cell))).strip()


def _links(cell):
    out = []
    for href, text in re.findall(r'<a [^>]*href="([^"]+)"[^>]*>(.*?)</a>', cell, re.S):
        text = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", text))).strip()
        url = BASE + href if href.startswith("/") else href
        out.append((url, text))
    return out


def parse():
    s = open(SITE, encoding="utf8").read()
    i = s.find("<table")
    s = s[i:s.find("</table>")]
    rows = re.findall(r"<tr[^>]*>(.*?)</tr>", s, re.S)[1:]
    span = [0] * 8
    hold = [None] * 8
    grid = []
    for r in rows:
        cells = re.findall(r"<t[dh]([^>]*)>(.*?)</t[dh]>", r, re.S)
        line, k = [None] * 8, 0
        for col in range(8):
            if span[col] > 0:
                line[col] = hold[col]
                span[col] -= 1
                continue
            if k >= len(cells):
                continue
            attr, body = cells[k]
            k += 1
            n = int((re.search(r'rowspan="(\d+)"', attr) or [0, 1])[1])
            line[col] = body
            hold[col], span[col] = body, n - 1
        grid.append(line)
    out = []
    for line in grid:
        week = _text(line[0] or "")
        m = re.match(r"(\d+)", week)
        out.append({
            "week": int(m.group(1)) if m else None,
            "date": _text(line[1] or ""),
            **{name: {"t": _text(line[i] or ""), "links": _links(line[i] or "")}
               for i, name in ((2, "lecture"), (3, "exam"), (4, "disc"), (5, "lab"), (6, "hw"), (7, "proj"))},
        })
    return out


if __name__ == "__main__":
    print(json.dumps(parse(), ensure_ascii=False, indent=1))
