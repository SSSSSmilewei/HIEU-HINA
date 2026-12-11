"""CS161 课程素材抓取：官方教材源仓库 + fa26 课程官网课表（逐讲录像与教材章节映射）。

产物（全部在 .staging/course-cache/cs161/，gitignore）：
- textbook-src/     官方教材源仓库 github.com/cs161-staff/textbook（Jekyll，.md 即原文）
- fa26-home.html    fa26.cs161.org 课程主页（课表：每讲的 Slides / Recording / 教材章节链接）
- lectures.json     课表解析结果：[{no, title, recording, slides, chapters[]}]
- examprep/         官方考试复习工作纸 + 官方解答 PDF（真题级改编题源）

用法（仓库根目录）：python3 scripts/courses/cs161/fetch.py
"""

import json
import os
import re
import subprocess
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "../../.."))
CACHE = os.path.join(ROOT, ".staging/course-cache/cs161")
TEXTBOOK = os.path.join(CACHE, "textbook-src")
UA = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64; rv:130.0) Gecko/20100101 Firefox/130.0"}


def curl(url, dest):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=120) as r, open(dest, "wb") as f:
        f.write(r.read())
    return dest


def fetch_textbook():
    if not os.path.isdir(os.path.join(TEXTBOOK, ".git")):
        os.makedirs(CACHE, exist_ok=True)
        subprocess.run(["git", "clone", "--depth", "1",
                        "https://github.com/cs161-staff/textbook.git", TEXTBOOK], check=True)


def parse_calendar():
    """fa26 课表 → lectures.json。每讲单元格形如：
    <td class="..." rowspan="1">3. Memory Safety Vulnerabilities<br /><a …>Slides</a> /
    <a …>Recording</a> / <a …>Ch. 3.1</a>…</td>
    """
    html = open(os.path.join(CACHE, "fa26-home.html"), encoding="utf8").read()
    lectures = []
    # 讲座单元格：以「数字. 标题」开头
    for m in re.finditer(r'<td class="[^"]*"[^>]*>(\d+\.\s[^<]*(?:<(?!/td>)[^<]*)*?)</td>', html, re.S):
        cell = m.group(1)
        head = re.match(r"\s*(\d+)\.\s*([^<]+)", cell)
        if not head:
            continue
        no, title = int(head.group(1)), head.group(2).strip()
        rec = re.search(r'href="(https://(?:www\.)?youtube\.com/watch\?v=[\w-]+)"[^>]*aria-label="Recording', cell)
        if not rec:
            rec = re.search(r'href="(https://(?:www\.)?youtube\.com/watch\?v=[\w-]+)"[^>]*>\s*Recording', cell)
        slides = re.search(r'href="(https://docs\.google\.com/presentation/d/[\w-]+[^"]*)"', cell)
        chapters = re.findall(r'href="(https://textbook\.cs161\.org[^"]*)"', cell)
        lectures.append({
            "no": no,
            "title": title,
            "recording": rec.group(1) if rec else None,
            "slides": slides.group(1) if slides else None,
            "chapters": chapters,
        })
    with open(os.path.join(CACHE, "lectures.json"), "w", encoding="utf8") as f:
        json.dump(lectures, f, ensure_ascii=False, indent=1)
    return lectures


def main():
    os.makedirs(CACHE, exist_ok=True)
    fetch_textbook()
    curl("https://fa26.cs161.org/", os.path.join(CACHE, "fa26-home.html"))
    lectures = parse_calendar()
    rec = sum(1 for l in lectures if l["recording"])
    chap = sum(1 for l in lectures if l["chapters"])
    print("课表解析：%d 讲，其中带官方录像 %d 讲、带教材章节链接 %d 讲" % (len(lectures), rec, chap))
    for l in lectures[:6]:
        print("  %2d. %s | rec=%s | chapters=%s" % (l["no"], l["title"], (l["recording"] or "-")[-16:], l["chapters"]))


if __name__ == "__main__":
    main()
