#!/usr/bin/env bash
# flutter create 生成平台工程之后运行一次（本机和 CI 都用）：补上联网权限、相机说明、窗口标题和应用名。
# 平台目录不进仓库（见 docs/app.md），所以这些改动必须由脚本重复应用；可重复运行。
# 用法：cd app && flutter create . --org win.shanmoew --project-name hiana_app --platforms=... && bash tool/platform_setup.sh
# 文本替换都用 python3（macOS 的 BSD sed 和 GNU sed 的 -i、\n 写法不兼容，CI 在 macOS 上跑过一次就挂了）。
set -euo pipefail
cd "$(dirname "$0")/.."

NAME="海纳协会"

# sub 文件 正则 替换 [没有这段文字时才替换的检查串]
sub() {
  [ -f "$1" ] || return 0
  python3 - "$@" <<'PY'
import re, sys
f, pat, rep = sys.argv[1:4]
guard = sys.argv[4] if len(sys.argv) > 4 else None
s = open(f, encoding='utf-8').read()
if guard and guard in s:
    sys.exit(0)
open(f, 'w', encoding='utf-8').write(re.sub(pat, lambda m: m.expand(rep), s, count=1 if guard else 0))
PY
}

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
sub "$m" '<application' '<uses-permission android:name="android.permission.INTERNET"/>\n    <application' 'android.permission.INTERNET'
# 本地升级：App 里下好安装包后交给系统安装器（lib/data/updater.dart）
sub "$m" '<application' '<uses-permission android:name="android.permission.REQUEST_INSTALL_PACKAGES"/>\n    <application' 'REQUEST_INSTALL_PACKAGES'
sub "$m" 'android:label="hiana_app"' "android:label=\"$NAME\""
# 发布构建的 lint 检查会在 image_picker_android 上崩（AGP 的 lint 自身的错误），关掉发布构建的 lint
sub android/app/build.gradle.kts '\nandroid \{' '\nandroid {\n    lint {\n        checkReleaseBuilds = false\n        abortOnError = false\n    }' 'checkReleaseBuilds'

# 打开网页、B 站链接：安卓 11 起要在清单里声明会用到 https 链接，否则有的手机上打不开
sub "$m" '<queries>' '<queries>\n        <intent>\n            <action android:name="android.intent.action.VIEW"/>\n            <data android:scheme="https"/>\n        </intent>' 'android:scheme="https"'
# 签名：安卓只允许用同一个证书签的新版覆盖旧版。flutter create 默认用调试证书，而 CI 每台机器的调试证书都不同，
# 所以发布构建改用环境变量指定的固定证书（ANDROID_KEYSTORE_PATH、ANDROID_KEYSTORE_PASSWORD、ANDROID_KEY_ALIAS，
# 见 docs/app.md「签名证书」）；没有设置时仍用调试证书，只能自己试用。
g=android/app/build.gradle.kts
sub "$g" '(\n    buildTypes \{)' '\n    signingConfigs {\n        System.getenv("ANDROID_KEYSTORE_PATH")?.takeIf { it.isNotEmpty() }?.let { path ->\n            create("hiana") {\n                storeFile = file(path)\n                storePassword = System.getenv("ANDROID_KEYSTORE_PASSWORD")\n                keyAlias = System.getenv("ANDROID_KEY_ALIAS") ?: "hiana"\n                keyPassword = System.getenv("ANDROID_KEYSTORE_PASSWORD")\n            }\n        }\n    }\n\g<1>' 'create("hiana")'
sub "$g" 'signingConfig = signingConfigs.getByName\("debug"\)' 'signingConfig = signingConfigs.findByName("hiana") ?: signingConfigs.getByName("debug")' 'findByName("hiana")'
# 应用图标（tool/icons/，由 tool/make_icons.mjs 从网站的 favicon.svg 生成）
if [ -d android/app/src/main/res ]; then cp -R tool/icons/android/. android/app/src/main/res/; fi

# ---------- iOS ----------
p=ios/Runner/Info.plist
if [ -f "$p" ]; then
  plist_add "$p" NSCameraUsageDescription '<string>签到时需要用相机拍一张现场照片。</string>'
  plist_add "$p" NSPhotoLibraryUsageDescription '<string>后台发布公告时需要选择图片。</string>'
  # 应用名
  sub "$p" '(<key>CFBundleDisplayName</key>\s*<string>)[^<]*(</string>)' "\\g<1>$NAME\\g<2>"
  # 图标：只覆盖 flutter create 已经生成的那些尺寸
  for f in tool/icons/ios/*.png; do
    t="ios/Runner/Assets.xcassets/AppIcon.appiconset/$(basename "$f")"
    if [ -f "$t" ]; then cp "$f" "$t"; fi
  done
fi
for f in tool/icons/macos/*.png; do
  t="macos/Runner/Assets.xcassets/AppIcon.appiconset/$(basename "$f")"
  if [ -f "$t" ]; then cp "$f" "$t"; fi
done
if [ -f windows/runner/resources/app_icon.ico ]; then cp tool/icons/app_icon.ico windows/runner/resources/app_icon.ico; fi

# ---------- macOS（沙盒：联网、选文件） ----------
for e in macos/Runner/DebugProfile.entitlements macos/Runner/Release.entitlements; do
  if [ -f "$e" ]; then
    plist_add "$e" com.apple.security.network.client '<true/>'
    plist_add "$e" com.apple.security.files.user-selected.read-only '<true/>'
  fi
done
sub macos/Runner/Configs/AppInfo.xcconfig '(?m)^PRODUCT_NAME = .*$' "PRODUCT_NAME = $NAME"

# ---------- Linux ----------
sub linux/runner/my_application.cc '"hiana_app"' "\"$NAME\""
# 新版 clang 对 flutter_secure_storage_linux 自带的 json.hpp 报 deprecated-literal-operator，
# 而插件按 -Wall -Werror 编译；这一类警告不当错误
sub linux/CMakeLists.txt 'target_compile_options\(\$\{TARGET\} PRIVATE -Wall -Werror\)' 'target_compile_options(${TARGET} PRIVATE -Wall -Werror -Wno-unknown-warning-option -Wno-deprecated-literal-operator -Wno-error=deprecated-declarations)' 'Wno-deprecated-literal-operator'

# ---------- Windows ----------
# MSVC 默认按本地代码页读源文件，中文字面量会乱码；用 \u 转义写标题（海纳协会）
sub windows/runner/main.cpp 'L"hiana_app"' 'L"\\u6d77\\u7eb3\\u534f\\u4f1a"'
# 窗口默认大小 1180x760，够放下侧边导航
sub windows/runner/main.cpp 'Win32Window::Size size\(1280, 720\)' 'Win32Window::Size size(1180, 760)'
exit 0
