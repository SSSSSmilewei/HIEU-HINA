#!/usr/bin/env python3
"""CS231n 官方讲义抓取：cs231n/cs231n.github.io（MIT，© Andrej Karpathy 等）→ <id>.en.md。

- 数据源：GitHub 仓库 raw 文件（官方课程网站 cs231n.github.io 的源）。
- 缓存：.staging/course-cache/cs231/<name>.md（.staging 不进仓库，删了会自动重抓）。
- 处理：剥 Jekyll YAML 头；站内链接 /xxx/ → https://cs231n.github.io/xxx/（含图片
  /assets/…）；页首加英文免责声明（许可 MIT，翻译非官方）。
- 幂等：已存在且内容相同的 .en.md 跳过；--force 重抓。

用法（仓库根目录）：
    python3 scripts/courses/cs231n/fetch_notes.py            # 抓全部讲义
    python3 scripts/courses/cs231n/fetch_notes.py --force    # 强制重抓
"""

import argparse
import os
import re
import sys
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "../../.."))
CACHE = os.path.join(ROOT, ".staging/course-cache/cs231")
OUT = os.path.join(ROOT, "content/courses/cs231")

RAW = "https://raw.githubusercontent.com/cs231n/cs231n.github.io/master/%s.md"
SITE = "https://cs231n.github.io"

# 页面 id → 官方仓库名（id 也是 <id>.en.md / <id>.md 的文件名）
NOTES = {
    "python-numpy": "python-numpy-tutorial",
    "classification": "classification",
    "linear-classify": "linear-classify",
    "optimization-1": "optimization-1",
    "optimization-2": "optimization-2",
    "neural-networks-1": "neural-networks-1",
    "neural-networks-2": "neural-networks-2",
    "neural-networks-3": "neural-networks-3",
    "case-study": "neural-networks-case-study",
    "convolutional-networks": "convolutional-networks",
    "transfer-learning": "transfer-learning",
    "rnn": "rnn",
    "attention": "attention",
    "transformers": "transformers",
    "understanding-cnn": "understanding-cnn",
    "adversary-attacks": "adversary-attacks",
    "generative-models": "generative-models",
}

EN_DISCLAIMER = (
    "> This page carries the original English text of the official Stanford CS231n course notes "
    "(cs231n.github.io, maintained by the CS231n teaching staff; notes by Andrej Karpathy, "
    "Justin Johnson, Fei-Fei Li and others), fetched verbatim from the course repository. "
    "The site and notes are MIT-licensed (© 2015 Andrej Karpathy). A Simplified Chinese "
    "translation (machine-assisted, produced by the HINA Association and spot-checked) is "
    "available via the language toggle or shown paragraph-by-paragraph below the English; "
    "if the two disagree, the English original prevails. The translation is unofficial and "
    "for internal, non-commercial study use of this association only.\n"
)

FRONT_MATTER = re.compile(r"\A---\n.*?\n---\n", re.S)


def fetch(name):
    """抓一篇官方笔记；带缓存。返回原文。"""
    cache_path = os.path.join(CACHE, name + ".md")
    if os.path.exists(cache_path) and os.path.getsize(cache_path) > 200:
        return open(cache_path, encoding="utf8").read()
    os.makedirs(CACHE, exist_ok=True)
    req = urllib.request.Request(RAW % name, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=60) as r:
        text = r.read().decode("utf8")
    if len(text) < 200:
        raise SystemExit("抓到的 %s 太短（%d 字节），怀疑失败" % (name, len(text)))
    open(cache_path, "w", encoding="utf8").write(text)
    return text


def fix_links(body):
    """站内绝对/相对链接、/assets/、assets/、Jekyll {{site.baseurl}} → cs231n.github.io 全链接，避免在站内 404。"""
    body = re.sub(r"\{\{\s*site\.baseurl\s*\}\}", SITE, body)
    body = body.replace("(setup.md)", "(" + SITE + "/setup-instructions/)")
    body = re.sub(r"\]\((/[^)\s]*)\)", lambda m: "](" + SITE + m.group(1) + ")", body)
    # 尖括号自动链接、HTML img src / a href 的站内路径（支持单双引号以及无前导斜杠的 assets/...）
    body = re.sub(r"<(/assets/[^>\s]+)>", lambda m: "<" + SITE + m.group(1) + ">", body)
    body = re.sub(
        r"""(\bsrc\s*=\s*["'])(/?assets/[^"'\s]+)(["'])""",
        lambda m: m.group(1) + SITE + "/" + m.group(2).lstrip("/") + m.group(3),
        body,
        flags=re.I,
    )
    body = re.sub(
        r"""(\bhref\s*=\s*["'])(/assets/[^"'\s]+)(["'])""",
        lambda m: m.group(1) + SITE + m.group(2) + m.group(3),
        body,
        flags=re.I,
    )
    return body


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--force", action="store_true", help="无视缓存重抓")
    args = ap.parse_args()
    os.makedirs(OUT, exist_ok=True)
    for pid, name in NOTES.items():
        if args.force and os.path.exists(os.path.join(CACHE, name + ".md")):
            os.remove(os.path.join(CACHE, name + ".md"))
        raw = fetch(name)
        body = FRONT_MATTER.sub("", raw, count=1)
        body = fix_links(body.strip()) + "\n"
        out_path = os.path.join(OUT, pid + ".en.md")
        content = EN_DISCLAIMER + "\n" + body
        if os.path.exists(out_path) and open(out_path, encoding="utf8").read() == content:
            print("[skip] %s" % pid)
            continue
        open(out_path, "w", encoding="utf8").write(content)
        print("[ok] %s <- %s.md（%d 字节）" % (pid, name, len(content)))
    print("共 %d 篇" % len(NOTES))


if __name__ == "__main__":
    sys.exit(main())
