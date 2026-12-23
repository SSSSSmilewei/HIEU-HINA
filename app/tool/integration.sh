#!/usr/bin/env bash
# 客户端集成测试：起本地后端（临时数据库）→ 注册第一个管理员 → 在 Xvfb 里跑 Linux 桌面的 integration_test → 关后端。
#
#   bash app/tool/integration.sh              # 在仓库任意位置运行
#   PORT=8796 bash app/tool/integration.sh    # 换端口
#   KEEP=1 bash app/tool/integration.sh       # 跑完保留临时目录（看后端日志、数据库）
#
# 需要：flutter（PATH 里，或 /opt/flutter/bin）、Linux 桌面构建依赖（clang cmake ninja libgtk-3-dev）、
# xvfb、node（构建网站）、bun（脚本里用 npx -y bun@1.4.4 取）。没有 DISPLAY 时自动用 xvfb-run。
set -euo pipefail

APP="$(cd "$(dirname "$0")/.." && pwd)"
ROOT="$(cd "$APP/.." && pwd)"
PORT="${PORT:-8796}"
BASE="http://127.0.0.1:$PORT"
ACCOUNT="254030411" # 系统里还没有管理员时，这个学号用 HW_FIRST_ADMIN_CODE 注册就是管理员（src/worker/members.ts）
PASSWORD="Passw0rd!x"
export PATH="/opt/flutter/bin:$PATH"

WORK="$(mktemp -d "${TMPDIR:-/tmp}/hiana-it.XXXXXX")"
BACKEND_PID=""
cleanup() {
  code=$?
  if [ -n "$BACKEND_PID" ]; then
    # npx → sh → bun 是一串子进程：后端单独放在自己的进程组里，整组一起收掉（只收自己起的，不碰别人的）
    kill -TERM -- "-$BACKEND_PID" 2>/dev/null || kill "$BACKEND_PID" 2>/dev/null || true
  fi
  if [ "${KEEP:-0}" = "1" ]; then
    echo "保留临时目录：$WORK"
  else
    rm -rf "$WORK"
  fi
  exit $code
}
trap cleanup EXIT INT TERM

# 1. 网站静态资源（dist/client）：没有就构建一次
cd "$ROOT"
if [ ! -f dist/client/index.html ] || [ ! -f dist/client/learn/cs61a/course.json ]; then
  echo "== 构建网站 =="
  npm run build
fi

# 2. 本地后端（Bun + 临时 sqlite）
echo "== 启动后端 $BASE =="
HW_SESSION_SECRET="dev-secret-0123456789abcdefghij" \
HW_FIRST_ADMIN_CODE="boss-code" \
DEV_DB="$WORK/it.sqlite" \
PORT="$PORT" \
  setsid npx -y bun@1.4.4 scripts/dev.ts >"$WORK/backend.log" 2>&1 &
BACKEND_PID=$!

for _ in $(seq 1 90); do
  if curl -fsS "$BASE/api/app/version" >/dev/null 2>&1; then break; fi
  if ! kill -0 "$BACKEND_PID" 2>/dev/null; then
    echo "后端启动失败："; cat "$WORK/backend.log"; exit 1
  fi
  sleep 1
done
curl -fsS "$BASE/api/app/version" >/dev/null || { echo "后端 90 秒内没起来："; cat "$WORK/backend.log"; exit 1; }

# 3. 注册第一个管理员（测试用这个账号登录）
reg=$(curl -sS -X POST "$BASE/api/auth/register" -H 'content-type: application/json' -H 'X-Hiana-Client: app' \
  -d "{\"kind\":\"campus\",\"studentNo\":\"$ACCOUNT\",\"name\":\"集成测试\",\"className\":\"测试班\",\"password\":\"$PASSWORD\",\"confirm\":\"$PASSWORD\",\"invite\":\"boss-code\"}")
case "$reg" in
  *'"token"'*) echo "== 已注册测试账号 $ACCOUNT ==" ;;
  *) echo "注册测试账号失败：$reg"; exit 1 ;;
esac

# 4. 跑测试：数据目录指到临时目录，令牌、词典缓存都从空白开始，不碰本机的 App 数据
cd "$APP"
export XDG_DATA_HOME="$WORK/xdg-data" XDG_CONFIG_HOME="$WORK/xdg-config" XDG_CACHE_HOME="$WORK/xdg-cache"
mkdir -p "$XDG_DATA_HOME" "$XDG_CONFIG_HOME" "$XDG_CACHE_HOME"
[ -d linux ] || { echo "app/linux 不存在：先 flutter create . --platforms=linux 再 bash tool/platform_setup.sh"; exit 1; }
flutter pub get >/dev/null

echo "== 运行 integration_test =="
RUN=(flutter test integration_test/app_test.dart -d linux
  "--dart-define=HIANA_API=$BASE"
  "--dart-define=IT_ACCOUNT=$ACCOUNT"
  "--dart-define=IT_PASSWORD=$PASSWORD")
# IT_SHOTS=目录：顺带把关键界面存成 PNG（手机宽度）
if [ -n "${IT_SHOTS:-}" ]; then
  mkdir -p "$IT_SHOTS"
  RUN+=("--dart-define=IT_SHOTS=$(cd "$IT_SHOTS" && pwd)")
fi
if [ -n "${DISPLAY:-}" ] && [ "${FORCE_XVFB:-0}" != "1" ]; then
  "${RUN[@]}"
else
  xvfb-run -a -s "-screen 0 1280x900x24" "${RUN[@]}"
fi
