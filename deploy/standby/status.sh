#!/usr/bin/env bash
# HIANA 预备栈三处健康检查
ok=0
echo -n "平台 8787:  "; curl -sf localhost:8787/api/health && echo "  OK" || { echo "  挂了"; ok=1; }
echo -n "判题 8790:  "; curl -sf 127.0.0.1:8790/v1/health && echo "  OK" || { echo "  挂了"; ok=1; }
echo -n "Forgejo 3310: "; code=$(curl -s -o /dev/null -w "%{http_code}" localhost:3310/ || true); echo "HTTP $code"; [ "$code" = "200" ] || ok=1
exit $ok
