"""终版重做：13 篇讨论课页 + 9 篇讲义，从干净源一次性重建两侧（修好后的 translate.py）。"""
import os
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "../../.."))
OUT = os.path.join(ROOT, "content/courses/cs61c")
BACKUP = os.path.join(ROOT, ".staging/cs61c-backup-1211")
TRANSLATE = os.path.join(HERE, "translate.py")

LECTURES = ["lec07", "lec08", "lec11", "lec14", "lec18", "lec21", "lec23", "lec27", "lec31"]


def run_file(pid):
    r = subprocess.run([sys.executable, TRANSLATE, "file", pid], capture_output=True, text=True)
    line = (r.stdout.strip().splitlines() or [r.stderr[-200:]])[-1]
    print(f"  {line}", flush=True)


def main():
    for pid in LECTURES:
        src = os.path.join(BACKUP, f"{pid}.md")
        print(f"[重译] {pid}", flush=True)
        shutil.copy(src, os.path.join(OUT, f"{pid}.md"))
        en = os.path.join(OUT, f"{pid}.en.md")
        if os.path.exists(en):
            os.remove(en)
        run_file(pid)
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
    print("FINAL REDO DONE", flush=True)


if __name__ == "__main__":
    main()
