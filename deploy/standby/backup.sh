#!/usr/bin/env bash
# HIANA 预备：在线快照备份 standby.sqlite（sqlite3 backup API，不锁库），保留最近 7 份。
# 由 hiana-backup.timer 每日 04:30 调用；也可手动：bash deploy/standby/backup.sh
set -euo pipefail
REPO="$(cd "$(dirname "$0")/../.." && pwd)"
python3 - "$REPO/.local/standby.sqlite" "$REPO/.local/backups" <<'EOF'
import glob, os, sqlite3, sys, time

src, dstdir = sys.argv[1], sys.argv[2]
os.makedirs(dstdir, exist_ok=True)
dst = os.path.join(dstdir, "standby-%s.sqlite" % time.strftime("%Y%m%d"))
s = sqlite3.connect(src)
d = sqlite3.connect(dst)
s.backup(d)
d.close()
s.close()
for f in sorted(glob.glob(os.path.join(dstdir, "standby-*.sqlite")))[:-7]:
    os.remove(f)
    print("清理旧备份:", f)
print("备份完成:", dst, os.path.getsize(dst), "字节")
EOF
