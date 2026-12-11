#!/usr/bin/env bash
# HIANA 双门体检：两个用户级单元 + 校内门 8443 + 后端 8787 + 隧道门 study.hina.club。
# 校内门用 --resolve 直连本机 8443，顺带校验证书；路由器 DNAT 那段全链路要在校内网另测。
# 平台 /api/health 返回 {"ok":true,...}（src/worker/index.ts），健康与否就看这个 ok。
ok=0
echo -n "单元 caddy:       "; systemctl --user is-active hiana-door-caddy.service || ok=1
echo -n "单元 cloudflared:  "; systemctl --user is-active hiana-door-cloudflared.service || ok=1

echo -n "校内门 8443:  "
if body="$(curl -sf --noproxy '*' --resolve hieu.hina.club:8443:127.0.0.1 https://hieu.hina.club:8443/api/health)" \
   && printf '%s' "$body" | grep -q '"ok"[[:space:]]*:[[:space:]]*true'; then
  echo "$body"
else
  echo "挂了"; ok=1
fi

echo -n "后端 8787:    "
# 模拟 Caddy 转发过来的样子（带 Host 和 X-Forwarded-Proto），平台才不会 308
if body="$(curl -sf --noproxy '*' -H "Host: hieu.hina.club" -H "X-Forwarded-Proto: https" http://127.0.0.1:8787/api/health)" \
   && printf '%s' "$body" | grep -q '"ok"[[:space:]]*:[[:space:]]*true'; then
  echo "$body"
else
  echo "挂了"; ok=1
fi

echo -n "隧道门:       "
if body="$(curl -sf https://study.hina.club/api/health)" \
   && printf '%s' "$body" | grep -q '"ok"[[:space:]]*:[[:space:]]*true'; then
  echo "$body"
else
  echo "挂了"; ok=1
fi
exit $ok
