"""下载 61c-teach/course-notes 的全部 Markdown 到本地缓存（缺哪个补哪个，不重复下载）。

用法：python3 scripts/courses/cs61c/fetch_notes.py
缓存：.staging/course-cache/cs61c/notes/（不进仓库）。
"""

import os
import subprocess
import sys
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "../../.."))
CACHE = os.path.join(ROOT, ".staging/course-cache/cs61c/notes")
RAW = "https://raw.githubusercontent.com/61c-teach/course-notes/main/"
MISC = ["myst.yml"]


def all_paths():
    """仓库里 content/ 下的全部 .md 路径（用 gh API 列目录树，避免漏掉子页）。"""
    out = subprocess.run(
        ["gh", "api", "repos/61c-teach/course-notes/git/trees/main?recursive=1", "--jq", ".tree[].path"],
        capture_output=True, text=True, check=True,
    ).stdout.split()
    return [p for p in out if p.startswith("content/") and p.endswith(".md")]


def main():
    os.makedirs(CACHE, exist_ok=True)
    paths = all_paths()
    ok = miss = fail = 0
    for p in paths + MISC:
        dest = os.path.join(CACHE, p.removeprefix("content/"))
        if os.path.exists(dest) and os.path.getsize(dest) > 0:
            ok += 1
            continue
        os.makedirs(os.path.dirname(dest), exist_ok=True)
        try:
            urllib.request.urlretrieve(RAW + p, dest)
            ok += 1
        except Exception as e:  # noqa: BLE001
            print("FAIL", p, e)
            fail += 1
    print(f"notes 缓存：{ok} 个文件就绪，{fail} 个失败（共 {len(paths)} 个 content md）")
    return 1 if fail else 0


if __name__ == "__main__":
    sys.exit(main())
