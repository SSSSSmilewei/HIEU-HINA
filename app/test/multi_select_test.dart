// 讲义跨段选择：整页一个选择区，从一段拖到另一段，定位从起点块开始、结束偏移超出起点块；
// 跨段的划线在每一块里各画一段。
import 'package:flutter/gestures.dart';
import 'package:flutter/widgets.dart';
import 'package:flutter_miuix/miuix.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:hiana_app/data/pins.dart';
import 'package:hiana_app/features/pins/anchor.dart';
import 'package:hiana_app/widgets/markdown_view.dart';

const _src = '''# 标题

Alpha first paragraph here.

Beta second paragraph goes on.

Gamma third paragraph ends it.
''';

Future<ReaderSelectionController> _show(
  WidgetTester t, {
  List<Pin> pins = const [],
}) async {
  final c = ReaderSelectionController();
  await t.binding.setSurfaceSize(const Size(400, 700));
  addTearDown(() => t.binding.setSurfaceSize(null));
  await t.pumpWidget(
    MiuixSystemTheme(
      child: Directionality(
        textDirection: TextDirection.ltr,
        child: MediaQuery(
          data: const MediaQueryData(size: Size(400, 700)),
          child: Overlay(
            initialEntries: [
              OverlayEntry(
                builder: (_) => Builder(
                  builder: (context) => ReaderRegion(
                    controller: c,
                    child: ListView(
                      children: MarkdownView(
                        source: _src,
                        onLink: (_) {},
                        pins: PinLayer(
                          pins: pins,
                          selection: c,
                          onOpen: (_) {},
                          onSelect: (sel, act, {color, style}) {},
                          onMark: (_) {},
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
    ),
  );
  return c;
}

Future<void> _drag(WidgetTester t, Offset from, Offset to) async {
  final g = await t.startGesture(from, kind: PointerDeviceKind.mouse);
  await t.pump(const Duration(milliseconds: 50));
  for (var k = 1; k <= 10; k++) {
    await g.moveTo(Offset.lerp(from, to, k / 10)!);
    await t.pump(const Duration(milliseconds: 20));
  }
  await g.up();
  await t.pump(const Duration(milliseconds: 100));
}

void main() {
  testWidgets('从一段拖到另一段：起点块 + 超出本块的结束偏移', (t) async {
    final c = await _show(t);
    final a = t.getTopLeft(find.textContaining('Alpha', findRichText: true));
    final b = t.getTopLeft(find.textContaining('Beta', findRichText: true));
    await _drag(t, a + const Offset(60, 10), b + const Offset(80, 10));
    final sel = c.current();
    expect(sel, isNotNull);
    expect(sel!.anchor.anchorKey, '标题/1');
    expect(sel.anchor.quote, contains('first'));
    expect(sel.anchor.quote, contains('here.Beta'));
    expect(sel.anchor.quote, isNot(contains('Gamma')));
    // 结束偏移超出起点块（Alpha 那一段 27 个字）
    expect(sel.anchor.endOff, greaterThan('Alpha first paragraph here.'.length));
    expect(sel.label, contains('第 1 段'));
    // 再按这个定位找回来：和选中的位置一致
    final page = PageText([
      (key: '标题', text: '标题'),
      (key: '标题/1', text: 'Alpha first paragraph here.'),
      (key: '标题/2', text: 'Beta second paragraph goes on.'),
      (key: '标题/3', text: 'Gamma third paragraph ends it.'),
    ]);
    final hit = resolveAnchor(
      page,
      anchorKey: sel.anchor.anchorKey,
      startOff: sel.anchor.startOff,
      quote: sel.anchor.quote,
    );
    expect(hit, isNotNull);
    expect(page.split(hit!.start, hit.end).map((x) => x.block).toList(), [1, 2]);
  });

  testWidgets('块内选择仍然是单块定位', (t) async {
    final c = await _show(t);
    final b = t.getTopLeft(find.textContaining('Beta', findRichText: true));
    await _drag(t, b + const Offset(5, 10), b + const Offset(60, 10));
    final sel = c.current();
    expect(sel, isNotNull);
    expect(sel!.anchor.anchorKey, '标题/2');
    expect(sel.anchor.startOff, lessThan(5));
    expect(sel.anchor.endOff, lessThan('Beta second paragraph goes on.'.length));
  });

  testWidgets('跨段的划线在每一块里各画一段', (t) async {
    final c = await _show(
      t,
      pins: [
        const Pin(
          id: 'x',
          anchorLabel: '标题 第 1 段',
          anchorKey: '标题/1',
          status: 'open',
          createdAt: 0,
          author: '我',
          mine: true,
          answered: false,
          votes: 0,
          voted: false,
          messages: [],
          kind: 'note',
          startOff: 6,
          endOff: 27 + 12,
          quote: 'first paragraph here.Beta second',
          color: 'green',
          style: 'marker',
        ),
      ],
    );
    expect(c, isNotNull);
    final marked = <String>[];
    for (final r in t.widgetList<RichText>(find.byType(RichText))) {
      r.text.visitChildren((s) {
        if (s is TextSpan && s.text != null && s.style?.backgroundColor != null) {
          marked.add(s.text!);
        }
        return true;
      });
    }
    expect(marked, contains('first paragraph here.'));
    expect(marked, contains('Beta second'));
  });
}
