"""等主翻译跑完后，把新写的页面全部双语化：disc01–13 走 bootstrap（英→中），其余走 to-en（中→英）。"""
import os
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "../../.."))
TRANSLATE = os.path.join(HERE, "translate.py")

BOOTSTRAP = [f"disc{n:02d}" for n in range(1, 14)]
TO_EN = (["guide", "lec01", "lec35", "lec38", "lec39", "lec40"]
         + ["lab00", "lab01", "lab02", "lab03", "lab04", "lab05", "lab06", "lab07"]
         + [f"hw{n:02d}" for n in range(1, 11)]
         + ["proj1", "proj2", "proj3", "proj4"]
         + ["exam-quest", "exam-mt1", "exam-mt2", "exam-final"])


def main_running():
    r = subprocess.run(["pgrep", "-f", "translate.py all"], capture_output=True, text=True)
    return bool(r.stdout.strip())


while main_running():
    print("主翻译还在跑，等 60 秒……", flush=True)
    time.sleep(60)

fails = []
for pid in BOOTSTRAP:
    print(f"[bootstrap] {pid}", flush=True)
    r = subprocess.run([sys.executable, TRANSLATE, "file", pid], capture_output=True, text=True)
    if r.returncode != 0:
        fails.append((pid, "file", r.stdout[-300:] + r.stderr[-300:]))
        print(f"  FAIL {pid}: {(r.stdout + r.stderr)[-200:]}", flush=True)
for pid in TO_EN:
    print(f"[to-en] {pid}", flush=True)
    r = subprocess.run([sys.executable, TRANSLATE, "to-en", pid], capture_output=True, text=True)
    if r.returncode != 0:
        fails.append((pid, "to-en", r.stdout[-300:] + r.stderr[-300:]))
        print(f"  FAIL {pid}: {(r.stdout + r.stderr)[-200:]}", flush=True)

print("\n== 完成 ==")
print(f"失败 {len(fails)} 个：{[f[0] for f in fails]}")
for f in fails:
    print(f[0], f[1], f[2][:200])
sys.exit(1 if fails else 0)
