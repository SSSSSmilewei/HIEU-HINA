#!/usr/bin/env bash
# 安装 HIANA 预备栈的 systemd 用户级单元（蛟龙/学校服务器通用，无需 sudo）。
# 用法：bash deploy/standby/install.sh
set -euo pipefail
DIR="$(cd "$(dirname "$0")" && pwd)"
REPO="$(cd "$DIR/../.." && pwd)"
BUN="$(command -v bun || true)"
if [ -z "$BUN" ]; then
  echo "找不到 bun，先安装：npm i -g --prefix ~/.local bun" >&2
  exit 1
fi
DEST="$HOME/.config/systemd/user"
mkdir -p "$DEST"
chmod +x "$DIR/backup.sh" 2>/dev/null || true
for f in hiana-sandbox.service hiana-judge.service hiana-forgejo.service hiana-platform.service hiana-backup.service hiana-backup.timer hiana-standby.target; do
  sed -e "s|__REPO__|$REPO|g" -e "s|__BUN__|$BUN|g" "$DIR/$f" > "$DEST/$f"
done
systemctl --user daemon-reload
echo "已装到 $DEST。点火：systemctl --user start hiana-standby.target"
