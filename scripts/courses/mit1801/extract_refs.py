"""为每个页面（pageId）抽取英文原文参考文本。

用 build.py 的 walk() 沿 OCW 课程包的页面结构走一遍，把每个条目的资源映射到
pageId，再用 pdftotext 把对应 PDF 抽成纯文本，写到 .staging/mit1801-en/refs/：
- sesN-notes：各讲座片段的讲义（SesNa、SesNb……，按片段顺序，用「片段 k」分隔）
- sesN-examples：例题原文与解答（Worked Example）
- psN：习题原文与解答
- examN / final：试卷与解答
"""

import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from build import walk, ZIP, EXAM_SESSION  # noqa: E402

ROOT = os.path.abspath(os.path.join(HERE, "../../.."))
REFS = os.path.join(ROOT, ".staging/mit1801-en/refs")
STATIC_DIR = os.path.join(ZIP, "static_resources")

STATIC = {}


def load_static():
    for f in os.listdir(STATIC_DIR):
        m = re.search(r"_mit18_01sc(f10)?_(.+)$", f.lower())
        if m:
            STATIC[m.group(2)] = f


def pdf_text(path):
    try:
        out = subprocess.run(["pdftotext", "-layout", path, "-"], capture_output=True, text=True, timeout=60)
        return out.stdout
    except Exception as e:  # noqa: BLE001
        return f"[pdftotext failed: {e}]"


def resolve_file(url):
    """资源 data.json 的 file 是网页路径；实际文件在 static_resources，按真名后缀查。"""
    if not url:
        return None
    base = os.path.basename(url)
    m = re.search(r"_mit18_01sc(f10)?_(.+)$", base, re.I)
    key = m.group(2).lower() if m else base.lower()
    if key in STATIC:
        return os.path.join(STATIC_DIR, STATIC[key])
    return None


def main():
    os.makedirs(REFS, exist_ok=True)
    load_static()
    pages = walk()
    for depth, path, title, res in pages:
        m = re.match(r"Session (\d+)", title)
        p = re.match(r"Problem Set (\d+)", title)
        if p:
            pid = f"ps{int(p.group(1))}"
            texts = []
            for rid, label in res:
                if "@rec:" in rid or "@mathlet:" in rid:
                    continue
                d_path = os.path.join(ZIP, "resources", rid, "data.json")
                import json
                if not os.path.exists(d_path):
                    continue
                d = json.load(open(d_path, encoding="utf8"))
                fp = resolve_file(d.get("file"))
                if fp:
                    texts.append(f"===== {label} =====\n" + pdf_text(fp))
            open(os.path.join(REFS, pid + ".txt"), "w", encoding="utf8").write("\n".join(texts))
            continue
        if not m:
            continue
        n = int(m.group(1))
        if n in EXAM_SESSION:
            pid = EXAM_SESSION[n]
            texts = []
            for rid, label in res:
                d_path = os.path.join(ZIP, "resources", rid, "data.json")
                import json
                if not os.path.exists(d_path):
                    continue
                d = json.load(open(d_path, encoding="utf8"))
                fp = resolve_file(d.get("file"))
                if fp:
                    texts.append(f"===== {label} =====\n" + pdf_text(fp))
            open(os.path.join(REFS, pid + ".txt"), "w", encoding="utf8").write("\n".join(texts))
            continue
        # 讲座：片段讲义（SesNa、SesNb……）+ 例题 PDF
        clips = []
        for k in range(26):
            key = f"ses{n}{chr(97 + k)}.pdf"
            if key not in STATIC:
                break
            fp = os.path.join(STATIC_DIR, STATIC[key])
            clips.append(f"===== Clip {k + 1} =====\n" + pdf_text(fp))
        notes_ref = os.path.join(REFS, f"ses{n}-notes.txt")
        if clips and (not os.path.exists(notes_ref) or not open(notes_ref, encoding="utf8").read().strip()):
            open(notes_ref, "w", encoding="utf8").write("\n\n".join(clips))
        ex_texts = []
        for rid, label in res:
            if "@rec:" in rid or "@mathlet:" in rid:
                continue
            d_path = os.path.join(ZIP, "resources", rid, "data.json")
            import json
            if not os.path.exists(d_path):
                continue
            d = json.load(open(d_path, encoding="utf8"))
            fp = resolve_file(d.get("file"))
            if fp:
                ex_texts.append(f"===== {label} =====\n" + pdf_text(fp))
        ex_ref = os.path.join(REFS, f"ses{n}-examples.txt")
        if ex_texts and (not os.path.exists(ex_ref) or not open(ex_ref, encoding="utf8").read().strip()):
            open(ex_ref, "w", encoding="utf8").write("\n\n".join(ex_texts))
    print("refs:", len(os.listdir(REFS)))


if __name__ == "__main__":
    main()
