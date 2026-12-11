"""fiftyville 判题脚本：与官方 check50 同款校验（官方检查本身在其公开仓库中可查）。
答案以十六进制存放（与官方一致），避免在题面里直接剧透。"""
import re
import sys

try:
    answers = open("answers.txt", encoding="utf-8", errors="replace").read().lower()
    log = open("log.sql", encoding="utf-8", errors="replace").read().lower()
except OSError as e:
    print(f"missing file: {e}")
    sys.exit(1)

thief = bytes.fromhex("6272756365").decode("utf-8")
city = bytes.fromhex("6e657720796f726b").decode("utf-8")
accomplice = bytes.fromhex("726f62696e").decode("utf-8")

problems = []
for q in ["thief is", "escaped to", "accomplice is"]:
    if answers.count(q) > 1:
        problems.append(f"answers.txt 里 {q!r} 出现了不止一次")
if "select" not in log:
    problems.append("log.sql 里没有任何 SELECT 查询")
if not re.search(rf"thief\s*is\s*:?\s*{thief}", answers):
    problems.append("窃贼不对")
if not re.search(rf"escaped\s*to\s*:?\s*{city}", answers):
    problems.append("逃往的城市不对")
if not re.search(rf"accomplice\s*is\s*:?\s*{accomplice}", answers):
    problems.append("同伙不对")

if problems:
    for p in problems:
        print(p)
    sys.exit(1)
print("PASS")
