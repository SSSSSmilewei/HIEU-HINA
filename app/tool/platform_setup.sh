#!/usr/bin/env bash
# flutter create 生成平台工程之后运行一次（本机和 CI 都用）：补上联网权限、相机说明、窗口标题和应用名。
# 平台目录不进仓库（见 docs/app.md），所以这些改动必须由脚本重复应用；可重复运行。
# 用法：cd app && flutter create . --org win.shanmoew --project-name hiana_app --platforms=... && bash tool/platform_setup.sh
set -euo pipefail
cd "$(dirname "$0")/.."

NAME="海纳协会"

# 在 plist 的最后一个 </dict> 前插入一段 key/string；已有同名 key 就跳过
plist_add() { # 文件 key 内容(完整的 <string>…</string> 或 <true/>)
  local f=$1 k=$2 v=$3
  grep -q "<key>$k</key>" "$f" && return 0
  python3 - "$f" "$k" "$v" <<'PY'
import sys
f, k, v = sys.argv[1:4]
s = open(f, encoding='utf-8').read()
i = s.rindex('</dict>')
s = s[:i] + f'\t<key>{k}</key>\n\t{v}\n' + s[i:]
open(f, 'w', encoding='utf-8').write(s)
PY
}

# ---------- Android ----------
m=android/app/src/main/AndroidManifest.xml
if [ -f "$m" ]; then
  grep -q 'android.permission.INTERNET' "$m" || sed -i 's|<application|<uses-permission android:name="android.permission.INTERNET"/>\n    <application|' "$m"
  # 本地升级：App 里下好安装包后交给系统安装器（lib/data/updater.dart）
  grep -q 'REQUEST_INSTALL_PACKAGES' "$m" || sed -i 's|<application|<uses-permission android:name="android.permission.REQUEST_INSTALL_PACKAGES"/>\n    <application|' "$m"
  sed -i "s|android:label=\"hiana_app\"|android:label=\"$NAME\"|" "$m"
fi

# ---------- iOS ----------
p=ios/Runner/Info.plist
if [ -f "$p" ]; then
  plist_add "$p" NSCameraUsageDescription '<string>签到时需要用相机拍一张现场照片。</string>'
  plist_add "$p" NSPhotoLibraryUsageDescription '<string>后台发布公告时需要选择图片。</string>'
  # 应用名
  sed -i "/<key>CFBundleDisplayName<\/key>/{n;s|<string>.*</string>|<string>$NAME</string>|}" "$p"
fi

# ---------- macOS（沙盒：联网、选文件） ----------
for e in macos/Runner/DebugProfile.entitlements macos/Runner/Release.entitlements; do
  if [ -f "$e" ]; then
    plist_add "$e" com.apple.security.network.client '<true/>'
    plist_add "$e" com.apple.security.files.user-selected.read-only '<true/>'
  fi
done
[ -f macos/Runner/Configs/AppInfo.xcconfig ] && sed -i "s|^PRODUCT_NAME = .*|PRODUCT_NAME = $NAME|" macos/Runner/Configs/AppInfo.xcconfig

# ---------- Linux ----------
c=linux/runner/my_application.cc
if [ -f "$c" ]; then
  sed -i "s|\"hiana_app\"|\"$NAME\"|g" "$c"
fi

# ---------- Windows ----------
w=windows/runner/main.cpp
if [ -f "$w" ]; then
  # MSVC 默认按本地代码页读源文件，中文字面量会乱码；用 \u 转义写标题（海纳协会）
  sed -i 's|L"hiana_app"|L"\\u6d77\\u7eb3\\u534f\\u4f1a"|' "$w"
  # 窗口默认大小 1180x760，够放下侧边导航
  sed -i 's|Win32Window::Size size(1280, 720)|Win32Window::Size size(1180, 760)|' "$w"
fi
exit 0
