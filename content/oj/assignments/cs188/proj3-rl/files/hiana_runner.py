#!/usr/bin/env python3
"""海纳 OJ 判题包装（CS188 官方 autograder 适配器）。

官方 autograder.py 无论对错都以退出码 0 结束，站内判题（otest）以退出码定对错。
本脚本按站内约定：

    python3 hiana_runner.py qN

1. 在沙箱工作目录（含 autograder.py 与 test_cases/）运行
   [sys.executable, "autograder.py", "-q", "qN", "--no-graphics"]，限时 900 秒；
2. 原样转发其输出；
3. 解析输出的全部「Question qX: a/b」行与「Total: a/b」行，
   当且仅当总分满分（a == b 且 b > 0）时退出码 0，否则退出码 1。
"""
import re
import subprocess
import sys

TIMEOUT_S = 900

QUESTION_RE = re.compile(r"Question\s+(q\d+)\s*:\s*(\d+)\s*/\s*(\d+)")
TOTAL_RE = re.compile(r"Total\s*:\s*(\d+)\s*/\s*(\d+)")


def main():
    if len(sys.argv) != 2 or not re.fullmatch(r"q\d+", sys.argv[1]):
        print("usage: hiana_runner.py <题号，如 q1>", file=sys.stderr)
        return 2
    question = sys.argv[1]
    cmd = [sys.executable, "autograder.py", "-q", question, "--no-graphics"]
    try:
        proc = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                              timeout=TIMEOUT_S)
        output = proc.stdout.decode("utf-8", "replace")
    except subprocess.TimeoutExpired as e:
        partial = (e.stdout or b"").decode("utf-8", "replace")
        sys.stdout.write(partial)
        print("\n官方 autograder 超时（超过 %d 秒）" % TIMEOUT_S)
        return 1

    sys.stdout.write(output)
    sys.stdout.flush()

    questions = QUESTION_RE.findall(output)
    totals = TOTAL_RE.findall(output)
    if not questions or not totals:
        print("\n没有解析到判题结果（Question qX: a/b 或 Total: a/b）", file=sys.stderr)
        return 1
    got, full = int(totals[-1][0]), int(totals[-1][1])
    summary = "; ".join("Question %s: %s/%s" % q for q in questions)
    print("\n[hiana] %s | Total: %d/%d" % (summary, got, full))
    if full > 0 and got >= full:
        return 0
    return 1


if __name__ == "__main__":
    sys.exit(main())
