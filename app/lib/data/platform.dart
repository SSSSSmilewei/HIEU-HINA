import 'dart:io';

import 'package:flutter/foundation.dart';

/// 平台能力判断。App 面向安卓、iOS、Windows、Linux（macOS 顺带）。
/// 不用 dart:io 的 Platform 之外的方式判断，避免在测试里（defaultTargetPlatform 被改写）和真机不一致：
/// 这里统一用 [defaultTargetPlatform]，它在真机上等于实际系统。
bool get isMobilePlatform =>
    defaultTargetPlatform == TargetPlatform.android ||
    defaultTargetPlatform == TargetPlatform.iOS;

bool get isDesktopPlatform => !isMobilePlatform;

/// 内嵌网页（webview_flutter）：安卓、iOS、macOS 有实现；Windows、Linux 没有，改用系统浏览器。
bool get hasEmbeddedWebView =>
    !kIsWeb && (isMobilePlatform || defaultTargetPlatform == TargetPlatform.macOS);

/// 系统相机（image_picker 的 camera 来源）：只有手机有；桌面端改为选图片文件。
bool get hasCamera => isMobilePlatform;

/// 当前是否 Linux（令牌存储要对钥匙串不可用做兜底）。
bool get isLinux => Platform.isLinux;
