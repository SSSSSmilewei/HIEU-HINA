import 'dart:ui' show PlatformDispatcher;

import 'package:flutter/foundation.dart';
import 'package:flutter/widgets.dart';

/// 全局错误兜底：
///  - 界面里没接住的错误只写进调试日志，不让程序退出；
///  - 某一块构建失败时，在原位置显示一张提示卡片，代替 Flutter 默认的红屏（调试）或灰块（正式版）。
void installErrorGuard() {
  final previous = FlutterError.onError;
  FlutterError.onError = (details) {
    (previous ?? FlutterError.presentError)(details);
  };
  PlatformDispatcher.instance.onError = (error, stack) {
    debugPrint('没有接住的错误：$error\n$stack');
    return true;
  };
  ErrorWidget.builder = (details) => BuildErrorCard(message: kDebugMode ? details.exceptionAsString() : null);
}

/// 出错位置上的提示卡片。这时上层的主题、文字方向都可能拿不到，所以颜色按系统深浅色自己取，不依赖任何祖先组件。
class BuildErrorCard extends StatelessWidget {
  const BuildErrorCard({super.key, this.message});

  /// 调试时附上错误原文；正式版不显示
  final String? message;

  @override
  Widget build(BuildContext context) {
    final dark = PlatformDispatcher.instance.platformBrightness == Brightness.dark;
    final ink = dark ? const Color(0xFFF1EEE9) : const Color(0xFF23201C);
    final sub = dark ? const Color(0xFFA8A29A) : const Color(0xFF6B655D);
    TextStyle style(double size, Color color, [FontWeight weight = FontWeight.w400]) =>
        TextStyle(fontSize: size, height: 1.5, color: color, fontWeight: weight, decoration: TextDecoration.none);
    return Directionality(
      textDirection: TextDirection.ltr,
      child: Container(
        color: dark ? const Color(0xFF24211E) : const Color(0xFFF6F3EE),
        padding: const EdgeInsets.all(18),
        alignment: Alignment.center,
        child: SingleChildScrollView(
          child: Column(
            mainAxisSize: MainAxisSize.min,
            children: [
              Text('这部分内容暂时无法显示', textAlign: TextAlign.center, style: style(16, ink, FontWeight.w600)),
              const SizedBox(height: 4),
              Text(
                '请返回上一页后重试。如果问题一直存在，请联系管理员。',
                textAlign: TextAlign.center,
                style: style(13, sub),
              ),
              if (message != null) ...[
                const SizedBox(height: 8),
                Text(message!, maxLines: 6, overflow: TextOverflow.ellipsis, style: style(11, sub)),
              ],
            ],
          ),
        ),
      ),
    );
  }
}
