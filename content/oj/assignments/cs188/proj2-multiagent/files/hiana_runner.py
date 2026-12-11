#!/usr/bin/env python3
"""海纳判题包装脚本：跑官方 autograder.py 的单题，把官方总分映射成进程退出码。

用法：python3 hiana_runner.py <题号>   （如 python3 hiana_runner.py q1）

官方 autograder.py 无论得分多少都退出 0，判题服务要求「退出码 0 = 通过」，
所以由本脚本代为转译：解析输出里的 `Question qX: a/b` 与最后的 `Total: a/b`，
当且仅当 Total 达到满分（a >= b 且 b > 0）时退出 0；q7 的官方附加分（5/4）会让
满分解得到 a > b，同样算过。其余（含崩溃、超时、缺 Total 行）退出 1。
官方 autograder 的完整输出（含 FAIL 详情）原样带给学员。
"""
import re
import subprocess
import sys

TIMEOUT_SECONDS = 900


def main() -> int:
    if len(sys.argv) != 2 or not re.fullmatch(r"q\d+", sys.argv[1]):
        print("用法：python3 hiana_runner.py <题号>，题号形如 q1、q2 …", file=sys.stderr)
        return 1
    question = sys.argv[1]
    cmd = [sys.executable, "autograder.py", "-q", question, "--no-graphics"]
    try:
        proc = subprocess.run(
            cmd, cwd=".", timeout=TIMEOUT_SECONDS,
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
        )
    except subprocess.TimeoutExpired as e:
        print("官方 autograder 超过 %d 秒仍未跑完，判为超时。" % TIMEOUT_SECONDS)
        partial = e.stdout or b""
        if isinstance(partial, bytes):
            partial = partial.decode("utf-8", errors="replace")
        sys.stdout.write(partial)
        return 1
    except Exception as e:  # autograder.py 缺失等异常
        print("官方 autograder 无法运行：%s" % e)
        return 1

    output = proc.stdout.decode("utf-8", errors="replace")
    sys.stdout.write(output)
    sys.stdout.flush()

    per_question = re.findall(r"^Question (q\d+): (\d+)/(\d+)\s*$", output, re.M)
    if per_question:
        summary = ", ".join("%s:%s/%s" % (q, a, b) for q, a, b in per_question)
        print("\n[HIANA] 各题得分：%s" % summary)
    else:
        print("\n[HIANA] 输出里没有可解析的得分行（autograder 可能崩溃了）。")
        return 1

    total = re.findall(r"^Total: (\d+)/(\d+)\s*$", output, re.M)
    if not total:
        print("[HIANA] 没有找到 Total 行，判为未通过。")
        return 1
    got, full = int(total[-1][0]), int(total[-1][1])
    ok = got >= full and full > 0
    print("[HIANA] 总分：%d/%d，%s" % (got, full, "通过" if ok else "未通过"))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
