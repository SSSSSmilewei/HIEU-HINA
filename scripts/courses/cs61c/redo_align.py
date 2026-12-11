"""从 .staging/cs61c-backup-1211/ 的英文原文重做对齐有问题的讲义（重译两侧），再重做全部讨论课页。

背景：两个并行翻译进程互相竞态写过同一批文件，部分讲义留下块漂移/公式损坏；
修好 translate.py 后从原始英文源一次性重做两侧。用法：python3 redo_align.py
"""
import os
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "../../.."))
OUT = os.path.join(ROOT, "content/courses/cs61c")
BACKUP = os.path.join(ROOT, ".staging/cs61c-backup-1211")
TRANSLATE = os.path.join(HERE, "translate.py")

# check 报出真问题的讲义（块漂移、$ 数不一致、锚点不一致）
LECTURES = ["lec02", "lec07", "lec08", "lec11", "lec14", "lec18", "lec21", "lec23", "lec27", "lec31"]


def run_file(pid):
    r = subprocess.run([sys.executable, TRANSLATE, "file", pid], capture_output=True, text=True)
    line = (r.stdout.strip().splitlines() or [r.stderr[-200:]])[-1]
    print(f"  {line}", flush=True)


def main():
    for pid in LECTURES:
        src = os.path.join(BACKUP, f"{pid}.md")
        if not os.path.exists(src):
            print(f"[skip] {pid}：备份里没有", flush=True)
            continue
        print(f"[重译] {pid}", flush=True)
        shutil.copy(src, os.path.join(OUT, f"{pid}.md"))
        en = os.path.join(OUT, f"{pid}.en.md")
        if os.path.exists(en):
            os.remove(en)
        run_file(pid)

    # 全部讨论课页重做（先恢复英文源，再按修好的逻辑双语化）
    sys.path.insert(0, HERE)
    import disc_pages as D  # noqa: E402
    for n in range(1, 14):
        pid = f"disc{n:02d}"
        print(f"[重做] {pid}", flush=True)
        open(os.path.join(OUT, f"{pid}.md"), "w", encoding="utf8").write(D.build_page(n))
        en = os.path.join(OUT, f"{pid}.en.md")
        if os.path.exists(en):
            os.remove(en)
        run_file(pid)
    print("done", flush=True)


if __name__ == "__main__":
    main()
