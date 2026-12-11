"""修复补丁前生成的讨论课页（disc01–06）：重出英文源、删过期 .en.md、按新逻辑重做双语。
只碰 01–06；07–13 由 translate_rest.py 按已修复的代码生成。
"""
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import disc_pages as D  # noqa: E402

OUT = os.path.join(D.ROOT, "content/courses/cs61c")

for n in range(1, 7):
    pid = f"disc{n:02d}"
    open(os.path.join(OUT, f"{pid}.md"), "w", encoding="utf8").write(D.build_page(n))
    en = os.path.join(OUT, f"{pid}.en.md")
    if os.path.exists(en):
        os.remove(en)
    print(f"[redo] {pid}")
    r = subprocess.run([sys.executable, os.path.join(HERE, "translate.py"), "file", pid],
                       capture_output=True, text=True)
    print("   ", (r.stdout.strip().splitlines() or ["(no output)"])[-1])
print("done")
