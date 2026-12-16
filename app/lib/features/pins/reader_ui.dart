/// 讲义阅读器的划线界面：颜色、选中文字后的浮动工具条、触屏的选择手柄。
/// 颜色和网页 src/client/styles/reader.css 一致。
library;

import 'dart:convert';

import 'package:flutter/widgets.dart';

import '../../app/tokens.dart';
import '../../data/token_store.dart';
import '../../widgets/ui.dart';

const kPinBlue = Color(0xFF2563EB);

const kHlColors = ['yellow', 'green', 'blue', 'pink', 'purple'];
const kHlStyles = ['marker', 'wavy', 'line'];
const kHlColorName = {
  'yellow': '黄色',
  'green': '绿色',
  'blue': '蓝色',
  'pink': '粉色',
  'purple': '紫色',
};
const kHlStyleName = {'marker': '马克笔', 'wavy': '波浪线', 'line': '直线'};

/// 划线颜色（浅色 / 深色各一套，同 reader.css 的 --hl-*）
Color hlColor(String? name, {required bool dark}) {
  const light = {
    'yellow': Color(0xFFF5C518),
    'green': Color(0xFF34B36B),
    'blue': Color(0xFF3D8BFD),
    'pink': Color(0xFFF0609E),
    'purple': Color(0xFF9B6BF2),
  };
  const night = {
    'yellow': Color(0xFFE6C14A),
    'green': Color(0xFF4CC884),
    'blue': Color(0xFF6AA6FF),
    'pink': Color(0xFFFF7FB4),
    'purple': Color(0xFFB592FF),
  };
  return (dark ? night : light)[name] ?? (dark ? night : light)['yellow']!;
}

/// 马克笔底色的透明度（同 --hl-alpha）
double hlAlpha(bool dark) => dark ? 0.26 : 0.32;

/// 上次选的划线颜色和样式（存在本机，下次启动还记得）
final ValueNotifier<({String color, String style})> hlPref = ValueNotifier((
  color: 'yellow',
  style: 'marker',
));

const _hlPrefKey = 'hiana_hl_pref';

/// 把存下来的字符串还原成划线偏好；坏数据、不认识的颜色样式一律退回默认
({String color, String style}) parseHlPref(String? raw) {
  var color = 'yellow';
  var style = 'marker';
  try {
    if (raw != null) {
      final j = jsonDecode(raw);
      if (j is Map) {
        if (kHlColors.contains(j['color'])) color = j['color'] as String;
        if (kHlStyles.contains(j['style'])) style = j['style'] as String;
      }
    }
  } catch (_) {}
  return (color: color, style: style);
}

/// 启动时读出上次的划线颜色和样式，并从此每次改动都存起来。出错不挡启动。
Future<void> loadHlPref([TokenStore? store]) async {
  final s = store ?? TokenStore();
  try {
    hlPref.value = parseHlPref(await s.readKey(_hlPrefKey));
  } catch (_) {}
  hlPref.addListener(() {
    final v = hlPref.value;
    s
        .writeKey(_hlPrefKey, jsonEncode({'color': v.color, 'style': v.style}))
        .catchError((_) {});
  });
}

/// 触屏上拖动选区用的手柄：一个主色小圆点。菜单由 SelectableRegion 的 contextMenuBuilder 管，
/// 所以混入 [TextSelectionHandleControls]（工具条交给 builder，不走 buildToolbar）。
class HxSelectionControls extends TextSelectionControls
    with TextSelectionHandleControls {
  static const double _size = 22;

  @override
  Size getHandleSize(double textLineHeight) => const Size(_size, _size);

  @override
  Offset getHandleAnchor(TextSelectionHandleType type, double textLineHeight) =>
      switch (type) {
        TextSelectionHandleType.left => const Offset(_size, 0),
        TextSelectionHandleType.right => const Offset(0, 0),
        TextSelectionHandleType.collapsed => const Offset(_size / 2, 0),
      };

  @override
  Widget buildHandle(
    BuildContext context,
    TextSelectionHandleType type,
    double textLineHeight, [
    VoidCallback? onTap,
  ]) {
    final h = Hx.of(context);
    return GestureDetector(
      behavior: HitTestBehavior.translucent,
      onTap: onTap,
      child: SizedBox(
        width: _size,
        height: _size,
        child: CustomPaint(painter: _HandlePainter(h.accent, type)),
      ),
    );
  }
}

class _HandlePainter extends CustomPainter {
  _HandlePainter(this.color, this.type);
  final Color color;
  final TextSelectionHandleType type;

  @override
  void paint(Canvas canvas, Size size) {
    final p = Paint()..color = color;
    final r = size.width / 2 - 1;
    final c = Offset(size.width / 2, size.height / 2 + 1);
    canvas.drawCircle(c, r, p);
    // 圆点贴着文字那一侧的角做成直角，指向选区边缘
    final corner = switch (type) {
      TextSelectionHandleType.left => Rect.fromLTWH(c.dx, 0, r + 1, c.dy),
      TextSelectionHandleType.right => Rect.fromLTWH(0, 0, c.dx, c.dy),
      TextSelectionHandleType.collapsed => Rect.zero,
    };
    if (corner != Rect.zero) canvas.drawRect(corner, p);
  }

  @override
  bool shouldRepaint(_HandlePainter old) =>
      old.color != color || old.type != type;
}

/// 工具条的动作（选中文字时）
typedef BarHighlight = void Function(String color, String style);

/// 选中文字后的浮动工具条：划线五色三样式 / 写想法 / 讨论 / 查词 / 复制。
/// 位置跟着选区（桌面右键或鼠标拖选后、手机长按后），不够放就翻到选区下面。
class ReaderMenuHost extends StatefulWidget {
  const ReaderMenuHost({
    super.key,
    required this.anchors,
    required this.child,
  });
  /// 工具条的位置；只在第一次显示时取一次（右键位置读过一次就清掉了，不能重复取）
  final TextSelectionToolbarAnchors Function() anchors;
  final Widget child;

  @override
  State<ReaderMenuHost> createState() => _ReaderMenuHostState();
}

class _ReaderMenuHostState extends State<ReaderMenuHost> {
  late final TextSelectionToolbarAnchors _anchors = widget.anchors();

  @override
  Widget build(BuildContext context) {
    final pad = MediaQuery.paddingOf(context);
    return CustomSingleChildLayout(
      delegate: _BarLayout(
        primary: _anchors.primaryAnchor,
        secondary: _anchors.secondaryAnchor,
        padding: pad,
      ),
      child: DefaultTextStyle(
        style: const TextStyle(
          decoration: TextDecoration.none,
          fontWeight: FontWeight.w400,
        ),
        child: widget.child,
      ),
    );
  }
}

class _BarLayout extends SingleChildLayoutDelegate {
  _BarLayout({
    required this.primary,
    required this.secondary,
    required this.padding,
  });
  final Offset primary;
  final Offset? secondary;
  final EdgeInsets padding;

  @override
  BoxConstraints getConstraintsForChild(BoxConstraints c) => BoxConstraints(
    maxWidth: c.maxWidth - 16 - padding.horizontal,
    maxHeight: c.maxHeight,
  );

  @override
  Offset getPositionForChild(Size size, Size child) {
    final left = (primary.dx - child.width / 2).clamp(
      8.0 + padding.left,
      (size.width - child.width - 8 - padding.right).clamp(8.0, size.width),
    );
    var top = primary.dy - child.height - 10;
    if (top < padding.top + 56) {
      top = (secondary ?? primary).dy + 14;
    }
    top = top.clamp(
      padding.top + 8,
      (size.height - child.height - 8 - padding.bottom).clamp(8.0, size.height),
    );
    return Offset(left, top);
  }

  @override
  bool shouldRelayout(_BarLayout old) =>
      old.primary != primary ||
      old.secondary != secondary ||
      old.padding != padding;
}

/// 工具条本体。[current] 不为 null 时是点已有划线（改颜色样式、删除）。
class ReaderBar extends StatelessWidget {
  const ReaderBar({
    super.key,
    required this.h,
    this.lookup,
    this.onHighlight,
    this.onThought,
    this.onDiscuss,
    this.onLookup,
    this.onCopy,
  });
  final Hx h;

  /// 选中的是能查的英文就给它，工具条上多一个“查词”
  final String? lookup;
  final BarHighlight? onHighlight;
  final VoidCallback? onThought;
  final VoidCallback? onDiscuss;
  final VoidCallback? onLookup;
  final VoidCallback? onCopy;

  @override
  Widget build(BuildContext context) {
    return Glass(
      radius: 18,
      strong: true,
      padding: const EdgeInsets.fromLTRB(8, 6, 8, 6),
      child: ValueListenableBuilder(
        valueListenable: hlPref,
        builder: (context, pref, _) => Column(
          mainAxisSize: MainAxisSize.min,
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            if (onHighlight != null)
              Padding(
                padding: const EdgeInsets.symmetric(horizontal: 4, vertical: 4),
                child: HlPicker(
                  h: h,
                  color: pref.color,
                  style: pref.style,
                  onColor: (c) {
                    hlPref.value = (color: c, style: pref.style);
                    onHighlight!(c, pref.style);
                  },
                  onStyle: (s) => hlPref.value = (color: pref.color, style: s),
                ),
              ),
            Row(
              mainAxisSize: MainAxisSize.min,
              children: [
                if (onThought != null) BarButton('写想法', onThought!, h),
                if (onDiscuss != null) BarButton('讨论', onDiscuss!, h),
                if (lookup != null && onLookup != null)
                  BarButton('查词', onLookup!, h),
                if (onCopy != null) BarButton('复制', onCopy!, h),
              ],
            ),
          ],
        ),
      ),
    );
  }
}

class BarButton extends StatelessWidget {
  const BarButton(this.text, this.onTap, this.h, {super.key, this.danger = false});
  final String text;
  final VoidCallback onTap;
  final Hx h;
  final bool danger;

  @override
  Widget build(BuildContext context) => Pressable(
    onTap: onTap,
    semanticLabel: text,
    child: Padding(
      padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 9),
      child: Text(
        text,
        style: TextStyle(
          fontSize: 14.5,
          fontWeight: FontWeight.w600,
          color: danger ? h.badInk : h.ink,
          decoration: TextDecoration.none,
        ),
      ),
    ),
  );
}

/// 五个颜色圆点 + 三个样式小块。点颜色就按当前样式划线（选中文字时）或改成这个颜色（点已有划线时）。
class HlPicker extends StatelessWidget {
  const HlPicker({
    super.key,
    required this.h,
    required this.color,
    required this.style,
    required this.onColor,
    required this.onStyle,
  });
  final Hx h;
  final String? color;
  final String style;
  final ValueChanged<String> onColor;
  final ValueChanged<String> onStyle;

  @override
  Widget build(BuildContext context) {
    return Row(
      mainAxisSize: MainAxisSize.min,
      children: [
        for (final c in kHlColors)
          Pressable(
            onTap: () => onColor(c),
            semanticLabel: '划线：${kHlColorName[c]}',
            child: Padding(
              padding: const EdgeInsets.symmetric(horizontal: 4),
              child: Container(
                width: 28,
                height: 28,
                decoration: BoxDecoration(
                  shape: BoxShape.circle,
                  color: hlColor(c, dark: h.dark),
                  border: Border.all(
                    color: color == c ? h.ink : const Color(0x00000000),
                    width: 2,
                  ),
                ),
              ),
            ),
          ),
        Container(
          width: 1,
          height: 20,
          margin: const EdgeInsets.symmetric(horizontal: 6),
          color: h.line,
        ),
        for (final s in kHlStyles)
          Pressable(
            onTap: () => onStyle(s),
            semanticLabel: kHlStyleName[s]!,
            child: Container(
              width: 34,
              height: 28,
              margin: const EdgeInsets.only(right: 4),
              alignment: Alignment.center,
              decoration: BoxDecoration(
                color: style == s ? h.well : const Color(0x00000000),
                borderRadius: BorderRadius.circular(8),
                border: style == s ? Border.all(color: h.lineStrong) : null,
              ),
              child: Text(
                'Aa',
                style: TextStyle(
                  fontSize: 14,
                  color: h.ink,
                  fontWeight: FontWeight.w600,
                  backgroundColor: s == 'marker'
                      ? hlColor(color ?? 'yellow', dark: h.dark).withValues(
                          alpha: hlAlpha(h.dark) + 0.1,
                        )
                      : null,
                  decoration: s == 'marker'
                      ? TextDecoration.none
                      : TextDecoration.underline,
                  decorationStyle: s == 'wavy'
                      ? TextDecorationStyle.wavy
                      : TextDecorationStyle.solid,
                  decorationColor: hlColor(color ?? 'yellow', dark: h.dark),
                ),
              ),
            ),
          ),
      ],
    );
  }
}
