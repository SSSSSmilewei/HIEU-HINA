// 阅读器划线：区间钉子画在对应文字上（样式对、找得到、找不到就不画），旧点状钉子仍显示蓝点。
import 'package:flutter/widgets.dart';
import 'package:flutter_miuix/miuix.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:hiana_app/data/pins.dart';
import 'package:hiana_app/widgets/markdown_view.dart';

const _src = '# 标题\n\n函数可以把一段代码起个名字。调用函数就是执行它。\n\n第二段：Recursion is when a function calls itself.\n';

Pin _pin(
  String id, {
  String key = 'top/1',
  String? quote,
  int? start,
  String kind = 'note',
  bool mine = true,
  String? color,
  String? style,
}) => Pin(
  id: id,
  anchorLabel: '开头 第 1 段',
  anchorKey: key,
  snippet: '函数可以把一段代码',
  status: 'open',
  createdAt: 0,
  author: '我',
  mine: mine,
  answered: false,
  votes: 0,
  voted: false,
  messages: const [],
  kind: kind,
  startOff: start,
  endOff: start == null ? null : start + (quote?.length ?? 0),
  quote: quote,
  color: color,
  style: style,
);

Future<void> _show(WidgetTester t, List<Pin> pins, {void Function(List<Pin>)? onMark}) async {
  await t.pumpWidget(
    MiuixSystemTheme(
      child: Directionality(
        textDirection: TextDirection.ltr,
        child: Overlay(
          initialEntries: [
            OverlayEntry(
              builder: (_) => Builder(
                builder: (context) => SingleChildScrollView(
                  child: Column(
                    children: MarkdownView(
                      source: _src,
                      onLink: (_) {},
                      pins: PinLayer(
                        pins: pins,
                        onOpen: (_) {},
                        onSelect: (sel, act, {color, style}) {},
                        onMark: onMark ?? (_) {},
                      ),
                    ).blocks(context),
                  ),
                ),
              ),
            ),
          ],
        ),
      ),
    ),
  );
}

/// 页面上所有叶子文字段
List<TextSpan> _leaves(WidgetTester t) {
  final out = <TextSpan>[];
  for (final r in t.widgetList<RichText>(find.byType(RichText))) {
    r.text.visitChildren((s) {
      if (s is TextSpan && s.text != null) out.add(s);
      return true;
    });
  }
  return out;
}

TextSpan? _span(WidgetTester t, String text) =>
    _leaves(t).where((s) => s.text == text).firstOrNull;

void main() {
  testWidgets('马克笔、波浪线、直线、讨论各是各的样子', (t) async {
    await _show(t, [
      _pin('a', quote: '函数可以', start: 0, color: 'yellow', style: 'marker'),
      _pin('b', quote: '一段代码', start: 5, color: 'pink', style: 'wavy'),
      _pin('c', quote: '起个名字', start: 10, color: 'green', style: 'line'),
      _pin('d', quote: '调用函数', start: 15, kind: 'question'),
      _pin('e', quote: '执行它', start: 22, mine: false), // 别人公开的想法
    ]);
    expect(_span(t, '函数可以')!.style!.backgroundColor, isNotNull);
    expect(_span(t, '函数可以')!.style!.decoration, isNull);
    final wavy = _span(t, '一段代码')!.style!;
    expect(wavy.decoration, TextDecoration.underline);
    expect(wavy.decorationStyle, TextDecorationStyle.wavy);
    final line = _span(t, '起个名字')!.style!;
    expect(line.decorationStyle, TextDecorationStyle.solid);
    expect(_span(t, '调用函数')!.style!.decorationStyle, TextDecorationStyle.dotted);
    expect(_span(t, '执行它')!.style!.decorationStyle, TextDecorationStyle.dashed);
    // 没划的字保持原样
    expect(_span(t, '把')!.style!.decoration, isNull);
  });

  testWidgets('偏移不对时按原文找到；找不到的不画', (t) async {
    await _show(t, [
      _pin('a', quote: '执行它', start: 3, color: 'blue', style: 'marker'),
      _pin('b', quote: '这句话讲义里没有', start: 0, color: 'blue', style: 'marker'),
    ]);
    expect(_span(t, '执行它')!.style!.backgroundColor, isNotNull);
    expect(_leaves(t).where((s) => s.style?.backgroundColor != null).length, 1);
  });

  testWidgets('点划线的文字回调这一处的钉子', (t) async {
    List<Pin>? got;
    await _show(
      t,
      [_pin('a', quote: '函数可以', start: 0, color: 'yellow', style: 'marker')],
      onMark: (ps) => got = ps,
    );
    final rec = _span(t, '函数可以')!.recognizer! as dynamic;
    rec.onTap();
    expect(got!.single.id, 'a');
  });

  testWidgets('旧的点状钉子在段落右侧显示蓝点计数', (t) async {
    await _show(t, [_pin('old', key: 'top/1')]);
    expect(find.text('1'), findsOneWidget);
  });
}
