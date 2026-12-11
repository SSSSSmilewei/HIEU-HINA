#!/usr/bin/env bash
# 安装 HIANA 双门门面的 systemd 用户级单元和 Caddyfile（蛟龙/学校服务器通用，无需 sudo）。
# 双门：校内门 hieu.hina.club（Caddy 8443 终结 TLS）+ 隧道门 study.hina.club（cloudflared）。
# 两个二进制要提前装好，本脚本不自动下载：cloudflared 是 GitHub Releases 的静态二进制；caddy 官网下载。
# 用法：bash deploy/cf/install.sh
set -euo pipefail
DIR="$(cd "$(dirname "$0")" && pwd)"
REPO="$(cd "$DIR/../.." && pwd)"

CLOUDFLARED="$(command -v cloudflared || true)"
if [ -z "$CLOUDFLARED" ] && [ -x "$HOME/.local/bin/cloudflared" ]; then CLOUDFLARED="$HOME/.local/bin/cloudflared"; fi
if [ -z "$CLOUDFLARED" ]; then
  echo "找不到 cloudflared。去 GitHub Releases 下载静态二进制（linux-amd64），" >&2
  echo "放到 ~/.local/bin/ 并 chmod +x：https://github.com/cloudflare/cloudflared/releases" >&2
  exit 1
fi
CADDY="$(command -v caddy || true)"
if [ -z "$CADDY" ] && [ -x "$HOME/.local/bin/caddy" ]; then CADDY="$HOME/.local/bin/caddy"; fi
if [ -z "$CADDY" ]; then
  echo "找不到 caddy。去官网下载（linux-amd64 的 tar 里有可执行文件），" >&2
  echo "放到 ~/.local/bin/：https://caddyserver.com/docs/install" >&2
  exit 1
fi

DEST="$HOME/.config/systemd/user"
CONF="$HOME/.config/hiana-door"
mkdir -p "$DEST" "$CONF"
# timer 单元要直接执行仓库里的 issue-cert.sh，保险起见补一下可执行位
chmod +x "$DIR/issue-cert.sh" "$DIR/status.sh" 2>/dev/null || true
for f in hiana-door-cloudflared.service hiana-door-caddy.service hiana-door-cert.service hiana-door-cert.timer; do
  sed -e "s|__REPO__|$REPO|g" -e "s|__CLOUDFLARED__|$CLOUDFLARED|g" -e "s|__CADDY__|$CADDY|g" "$DIR/$f" > "$DEST/$f"
done
sed -e "s|__HOME__|$HOME|g" "$DIR/Caddyfile" > "$CONF/Caddyfile"
systemctl --user daemon-reload

echo "已装到 $DEST（Caddyfile 在 $CONF/Caddyfile）。"
echo "先放两把钥匙（chmod 600，一行 KEY=值）："
echo "  $CONF/tunnel.env -> TUNNEL_TOKEN=……    # Cloudflare Zero Trust 控制台建隧道时给的"
echo "  $CONF/cf.env     -> CF_Token=…… 和 CF_Account_Email=……    # Cloudflare DNS API，签证书用"
echo "点火顺序："
echo "  1. bash deploy/cf/issue-cert.sh                                      # 签证书（没签之前校内门起不来）"
echo "  2. systemctl --user start hiana-door-caddy hiana-door-cloudflared  # 两扇门点火"
echo "  3. systemctl --user enable --now hiana-door-cert.timer              # 每日续期（与 acme.sh 自装 cron 二选一，见 issue-cert.sh 头注释）"
echo "体检：bash deploy/cf/status.sh"
