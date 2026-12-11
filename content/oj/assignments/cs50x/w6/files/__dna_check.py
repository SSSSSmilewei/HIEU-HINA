"""dna 判题脚本：用官方 20 组数据（databases/*.csv + sequences/*.txt）跑学员的 dna.py，
期望结果与官方 check50 相同（Bob、No match、Alice、Lavender……）。"""
import io
import contextlib
import runpy
import sys

CASES = [
    ("databases/small.csv", "sequences/1.txt", "Bob"),
    ("databases/small.csv", "sequences/2.txt", "No match"),
    ("databases/small.csv", "sequences/3.txt", "No match"),
    ("databases/small.csv", "sequences/4.txt", "Alice"),
    ("databases/large.csv", "sequences/5.txt", "Lavender"),
    ("databases/large.csv", "sequences/6.txt", "Luna"),
    ("databases/large.csv", "sequences/7.txt", "Ron"),
    ("databases/large.csv", "sequences/8.txt", "Ginny"),
    ("databases/large.csv", "sequences/9.txt", "Draco"),
    ("databases/large.csv", "sequences/10.txt", "Albus"),
    ("databases/large.csv", "sequences/11.txt", "Hermione"),
    ("databases/large.csv", "sequences/12.txt", "Lily"),
    ("databases/large.csv", "sequences/13.txt", "No match"),
    ("databases/large.csv", "sequences/14.txt", "Severus"),
    ("databases/large.csv", "sequences/15.txt", "Sirius"),
    ("databases/large.csv", "sequences/16.txt", "No match"),
    ("databases/large.csv", "sequences/17.txt", "Harry"),
    ("databases/large.csv", "sequences/18.txt", "No match"),
    ("databases/large.csv", "sequences/19.txt", "Fred"),
    ("databases/large.csv", "sequences/20.txt", "No match"),
]

failed = 0
for db, seq, want in CASES:
    sys.argv = ["dna.py", db, seq]
    buf = io.StringIO()
    try:
        with contextlib.redirect_stdout(buf):
            runpy.run_path("dna.py", run_name="__main__")
    except SystemExit:
        pass
    got = buf.getvalue().strip()
    if got != want:
        failed += 1
        print(f"FAIL {db} {seq}: got {got!r}, want {want!r}")

if failed:
    print(f"{failed} of {len(CASES)} cases failed")
    sys.exit(1)
print(f"PASS ({len(CASES)}/{len(CASES)})")
