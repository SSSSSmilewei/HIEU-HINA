#!/usr/bin/env python3
"""生成查词用的英汉词典分片和词表（public/dict/）。

数据来源：ECDICT（https://github.com/skywind3000/ECDICT，MIT 许可）。原始 ecdict.csv 约 66MB，不进仓库，
放在 .staging/ecdict/ecdict.csv（没有就从 raw.githubusercontent.com/skywind3000/ECDICT/master/ecdict.csv 下载）。

收词规则（约 6 万词）：
- 单词：有中文释义，并且满足任一条——BNC 或当代语料词频排名在 6 万以内、带考试标签、柯林斯星级、牛津 3000；
  或者在站内英文讲义里出现过（课程里的专业词一定能查到）。
- 词组（含空格，最多 3 个词）：有柯林斯星级、牛津 3000 或考试标签的。
- 变形词（过去式、复数、比较级等）不是词条时，记一条 {"l": 原形}，查词时跳转一次。

分片：按小写词的前两个字符（a-z 以外的字符记 _，不足两个字符补 _），每片 {小写词: 条目}。
条目字段：w 原词、p 音标、t 中文释义（\n 分行）、d 英文释义、g 考试标签、x 变形、r 词频排名（0 表示没有）。

词表：考试标签各一张；课程词汇按讲义英文原文的词频排序，去掉最常见的 2000 词，取前 600。

用法：python3 scripts/dict.py
"""

import csv
import json
import os
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / ".staging" / "ecdict" / "ecdict.csv"
OUT = ROOT / "public" / "dict"
COURSES = ROOT / "content" / "courses"

RANK_LIMIT = 60000
WORD_RE = re.compile(r"^[A-Za-z][A-Za-z'\-]*$")
PHRASE_RE = re.compile(r"^[A-Za-z][A-Za-z'\-]*( [A-Za-z][A-Za-z'\-]*){1,2}$")
TOKEN_RE = re.compile(r"[A-Za-z][a-z]+(?:'[a-z]+)?")

TAG_LISTS = [
    ("cet4", "大学英语四级", "CET-4 考纲词汇"),
    ("cet6", "大学英语六级", "CET-6 考纲词汇"),
    ("ky", "考研英语", "全国硕士研究生招生考试英语词汇"),
    ("toefl", "托福", "TOEFL 常考词汇"),
    ("ielts", "雅思", "IELTS 常考词汇"),
    ("gre", "GRE", "GRE 常考词汇"),
]

# 课程词汇：课程 id → 显示名（只收英文讲义多的课）
COURSE_LISTS = [
    ("cs61a", "CS61A 讲义词汇"),
    ("cs61b", "CS61B 讲义词汇"),
    ("cs61c", "CS61C 讲义词汇"),
    ("cs50x", "CS50x 讲义词汇"),
    ("cs188", "CS188 讲义词汇"),
    ("csapp", "CSAPP 讲义词汇"),
    ("15445", "CMU 15-445 讲义词汇"),
    ("cs161", "CS161 讲义词汇"),
    ("mit6-s081", "MIT 6.S081 讲义词汇"),
    ("fullstackopen", "Full Stack Open 讲义词汇"),
]


def shard_of(key: str) -> str:
    s = "".join(ch if "a" <= ch <= "z" else "_" for ch in key[:2])
    return s.ljust(2, "_")


def rank_of(row) -> int:
    ranks = [int(x) for x in (row["bnc"], row["frq"]) if x and x.isdigit() and int(x) > 0]
    return min(ranks) if ranks else 0


def clean_translation(t: str) -> str:
    lines = [ln.strip() for ln in t.replace("\\n", "\n").split("\n") if ln.strip()]
    main = [ln for ln in lines if not ln.startswith("[网络]")]
    lines = main or lines[:1]
    return "\n".join(ln[:90] for ln in lines[:5])


def clean_definition(d: str) -> str:
    lines = [ln.strip() for ln in d.replace("\\n", "\n").split("\n") if ln.strip()]
    return "\n".join(ln[:120] for ln in lines[:3])


def english_markdown_files(course: str | None = None):
    base = COURSES / course if course else COURSES
    if not base.exists():
        return
    for p in base.rglob("*.md"):
        name = p.name
        # 英文讲义：*.en.md；有些课只有英文原文（没有 .en.md 时，正文英文字母占多数的也算）
        if name.endswith(".en.md"):
            yield p
        elif not (p.with_name(name[:-3] + ".en.md")).exists():
            try:
                text = p.read_text(encoding="utf-8", errors="ignore")
            except OSError:
                continue
            letters = sum(c.isascii() and c.isalpha() for c in text)
            if letters > 0.6 * max(1, len(text.strip())):
                yield p


def strip_code(text: str) -> str:
    text = re.sub(r"```.*?```", " ", text, flags=re.S)
    text = re.sub(r"`[^`]*`", " ", text)
    text = re.sub(r"\$\$.*?\$\$", " ", text, flags=re.S)
    text = re.sub(r"https?://\S+", " ", text)
    return text


def course_tokens(course: str | None = None) -> Counter:
    c = Counter()
    for p in english_markdown_files(course):
        text = strip_code(p.read_text(encoding="utf-8", errors="ignore"))
        for tok in TOKEN_RE.findall(text):
            c[tok.lower()] += 1
    return c


def main():
    if not SRC.exists():
        sys.exit(f"缺少 {SRC}，先下载 ECDICT 的 ecdict.csv")
    csv.field_size_limit(10**8)
    rows = {}
    with SRC.open(encoding="utf-8") as f:
        for row in csv.DictReader(f):
            w = row["word"].strip()
            if not w or not row["translation"].strip():
                continue
            key = w.lower()
            prev = rows.get(key)
            # 同一个小写形式有多条（Polish / polish）时优先全小写那条
            if prev is None or (w == key and prev["word"] != key):
                rows[key] = row

    print(f"ECDICT 有释义的词条 {len(rows)}")
    seen = course_tokens()
    print(f"讲义英文词形 {len(seen)}")

    # 先确定哪些词形是变形（用于把讲义里的 running 归到 run）
    lemma_of = {}
    for key, row in rows.items():
        for part in (row["exchange"] or "").split("/"):
            if ":" not in part:
                continue
            k, v = part.split(":", 1)
            if k == "0" and v:
                lemma_of[key] = v.lower()

    chosen = {}
    for key, row in rows.items():
        w = row["word"].strip()
        tags = (row["tag"] or "").split()
        collins = int(row["collins"]) if (row["collins"] or "").isdigit() else 0
        oxford = row["oxford"] == "1"
        rank = rank_of(row)
        if WORD_RE.match(w):
            in_course = key in seen and seen[key] >= 2
            ok = (0 < rank <= RANK_LIMIT) or tags or collins or oxford or in_course
        elif PHRASE_RE.match(w):
            ok = bool(collins or oxford or tags)
        else:
            ok = False
        if ok:
            chosen[key] = row

    # 讲义里出现的变形词，要保证原形在
    for tok in list(seen):
        lem = lemma_of.get(tok)
        if lem and lem in rows and lem not in chosen:
            chosen[lem] = rows[lem]

    shards: dict[str, dict] = {}
    for key, row in chosen.items():
        entry = {"w": row["word"].strip()}
        if row["phonetic"]:
            entry["p"] = row["phonetic"].strip()
        entry["t"] = clean_translation(row["translation"])
        d = clean_definition(row["definition"] or "")
        if d:
            entry["d"] = d
        if row["tag"]:
            entry["g"] = row["tag"].strip()
        if row["exchange"]:
            entry["x"] = row["exchange"].strip()
        r = rank_of(row)
        if r:
            entry["r"] = r
        shards.setdefault(shard_of(key), {})[key] = entry

    redirects = 0
    for key, row in chosen.items():
        for part in (row["exchange"] or "").split("/"):
            if ":" not in part:
                continue
            k, v = part.split(":", 1)
            if k in "pdi3srt" and len(k) == 1 and v:
                form = v.strip().lower()
                if form and form not in chosen and WORD_RE.match(form):
                    sh = shards.setdefault(shard_of(form), {})
                    if form not in sh:
                        sh[form] = {"l": key}
                        redirects += 1

    if OUT.exists():
        for p in OUT.glob("*.json"):
            p.unlink()
    OUT.mkdir(parents=True, exist_ok=True)
    total = 0
    for name, data in sorted(shards.items()):
        (OUT / f"{name}.json").write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":"), sort_keys=True), encoding="utf-8")
        total += os.path.getsize(OUT / f"{name}.json")
    print(f"词条 {len(chosen)}，变形跳转 {redirects}，分片 {len(shards)} 个，共 {total / 1e6:.1f} MB")

    # 词表
    lists_dir = OUT / "lists"
    lists_dir.mkdir(exist_ok=True)
    for p in lists_dir.glob("*.json"):
        p.unlink()
    index = []

    def rank_key(k):
        r = rank_of(chosen[k])
        return (r == 0, r, k)

    for tag, title, desc in TAG_LISTS:
        words = sorted((k for k, row in chosen.items() if tag in (row["tag"] or "").split() and " " not in k), key=rank_key)
        (lists_dir / f"{tag}.json").write_text(json.dumps(words, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
        index.append({"id": tag, "title": title, "desc": desc, "count": len(words), "group": "exam"})

    common = {k for k, row in chosen.items() if 0 < rank_of(row) <= 2000}
    for cid, title in COURSE_LISTS:
        cnt = course_tokens(cid)
        if not cnt:
            continue
        merged = Counter()
        for tok, n in cnt.items():
            lem = lemma_of.get(tok, tok)
            if lem in chosen and " " not in lem:
                merged[lem] += n
        words = [w for w, n in merged.most_common() if w not in common and n >= 3 and len(w) > 2][:600]
        if len(words) < 30:
            continue
        lid = f"course-{cid}"
        (lists_dir / f"{lid}.json").write_text(json.dumps(words, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
        index.append({"id": lid, "title": title, "desc": "按英文讲义里出现的次数排序，去掉了最常见的 2000 个词", "count": len(words), "group": "course", "course": cid})

    (lists_dir / "index.json").write_text(json.dumps(index, ensure_ascii=False, indent=1), encoding="utf-8")
    print("词表：" + "、".join(f"{x['title']} {x['count']}" for x in index))


if __name__ == "__main__":
    main()
