#!/usr/bin/env bash
# HIANA 校内门证书：acme.sh 给 hieu.hina.club 签发并安装（DNS-01 验证，不用开放 80 端口）。
# 用法：
#   bash deploy/cf/issue-cert.sh            # 首次签发 + 安装；证书已在就转成续期检查，重复跑无害
#   bash deploy/cf/issue-cert.sh --renew    # 只做续期检查（acme.sh --renew），给 hiana-door-cert.timer 用
# 钥匙（先造好，chmod 600）：~/.config/hiana-door/cf.env 两行：
#   CF_Token=……            # Cloudflare API Token，勾 hina.club 区域的 Zone:Read + DNS:Edit
#   CF_Account_Email=……
# 装到哪：~/.config/hiana-door/cert/（Caddyfile 里 tls 写的就是这两个路径）；私钥别拷出这台机器。
# 续期二选一（acme.sh 首次签发后会自装 cron）：
#   走仓库 timer：systemctl --user enable --now hiana-door-cert.timer，再 ~/.acme.sh/acme.sh --uninstallcron
#   走 acme.sh cron：不 enable 上面的 timer 即可；两个都开只是重复空跑，无害
# 注意：
#   - hina.club 的解析如果实际在阿里云而不是 Cloudflare，把 --dns dns_cf 换成 --dns dns_ali，
#     钥匙沿用 deploy/standby/takeover.py 用的那套阿里云 AccessKey。
#   - 本脚本还没用真实域名联调过；签出来后先 curl -v https://hieu.hina.club:8443/ 验一眼再开门。
set -euo pipefail

DOMAIN=hieu.hina.club
ENV_FILE="$HOME/.config/hiana-door/cf.env"
CERT_DIR="$HOME/.config/hiana-door/cert"

ACME="$(command -v acme.sh || true)"
if [ -z "$ACME" ] && [ -x "$HOME/.acme.sh/acme.sh" ]; then ACME="$HOME/.acme.sh/acme.sh"; fi
if [ -z "$ACME" ]; then
  echo "找不到 acme.sh。标准装法（装到 ~/.acme.sh，无需 sudo）：curl https://get.acme.sh | sh" >&2
  exit 1
fi
if [ ! -f "$ENV_FILE" ]; then
  echo "未找到 $ENV_FILE。先去 Cloudflare 控制台造 API Token（hina.club 区域 Zone:Read + DNS:Edit），" >&2
  echo "按本文件头注释的格式写两行进去，chmod 600。" >&2
  exit 1
fi
set -a
. "$ENV_FILE"
set +a
: "${CF_Token:?cf.env 里缺 CF_Token}"
: "${CF_Account_Email:?cf.env 里缺 CF_Account_Email}"

# 已有证书（或显式 --renew）：只做续期检查，到没到期 acme.sh 自己判断
if [ "${1:-}" = "--renew" ] || [ -f "$CERT_DIR/$DOMAIN.key" ]; then
  exec "$ACME" --renew -d "$DOMAIN"
fi

mkdir -p "$CERT_DIR"
chmod 700 "$CERT_DIR"
# --server letsencrypt：写死默认 CA，免得 acme.sh 哪天改默认值；--dns dns_cf 走 Cloudflare DNS API
"$ACME" --issue --dns dns_cf --server letsencrypt -d "$DOMAIN"
# 装到固定路径并让 acme.sh 记住：以后每次续期自动按这套路径重装，再触发 reloadcmd 拉起 Caddy
"$ACME" --install-cert -d "$DOMAIN" \
  --key-file "$CERT_DIR/$DOMAIN.key" \
  --fullchain-file "$CERT_DIR/$DOMAIN.fullchain.cer" \
  --reloadcmd "systemctl --user try-restart hiana-door-caddy || true"

echo "证书已装到 $CERT_DIR。点火校内门：systemctl --user start hiana-door-caddy"
