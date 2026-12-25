// 讲义里的公式：哪些字算公式、解析失败率、划线的偏移和选中、原始 HTML 不露标签。
import 'dart:io';

import 'package:flutter/gestures.dart';
import 'package:flutter/widgets.dart';
import 'package:flutter_miuix/miuix.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:hiana_app/core/footnotes.dart';
import 'package:hiana_app/core/md_math.dart';
import 'package:hiana_app/core/md_prepare.dart';
import 'package:hiana_app/core/tex.dart';
import 'package:hiana_app/data/pins.dart';
import 'package:hiana_app/features/pins/anchor.dart';
import 'package:hiana_app/widgets/markdown_view.dart';
import 'package:hiana_app/widgets/math_view.dart';
import 'package:markdown/markdown.dart' as md;

List<(String, bool)> _formulas(String src) {
  final out = <(String, bool)>[];
  void walk(md.Node n) {
    if (n is! md.Element) return;
    if (n.tag == kMathTag) out.add((n.attributes['tex']!, n.attributes['display'] == '1'));
    n.children?.forEach(walk);
  }

  parseMarkdown(footnotes(src), prepare: prepareMarkdown).forEach(walk);
  return out;
}

Future<ReaderSelectionController> _show(WidgetTester t, String src, {List<Pin> pins = const [], String? en}) async {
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
                        source: src,
                        rows: en == null ? null : MarkdownView.bilingual(en, src),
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
  await t.pump(const Duration(milliseconds: 400));
}

Finder _atom(String plain) => find.byWidgetPredicate((w) => w is MathBox && w.plain == plain);

void main() {
  test('哪些字算公式', () {
    expect(_formulas(r'行内 $x^2$ 和 \(y\)，独立 $$a+b$$。'), [('x^2', false), ('y', false), ('a+b', true)]);
    expect(_formulas('一共 \$15 和 \$20，命令 \$ ls'), isEmpty);
    expect(_formulas('`\$x\$` 和\n\n```\n\$\$y\$\$\n```'), isEmpty);
    expect(_formulas('上文\n\$\$\na = b\n\$\$\n下文\n\n\\[\nc\n\\]'), [('a = b', true), ('c', true)]);
    expect(_formulas(r'**已知 $x^*$ 的值**和 $y^*$'), [('x^*', false), ('y^*', false)]);
    expect(_formulas('<details><summary>解 \$x\$ 与 `y`</summary>\n\n正文\n\n</details>'), [('x', false)]);
  });

  test('四门数学课的公式：解析失败不超过千分之一', () {
    final seen = <(String, bool)>{};
    for (final c in ['mitla', 'mit-1801', 'cs70', 'ml']) {
      for (final f in Directory('../content/courses/$c').listSync().whereType<File>()) {
        if (f.path.endsWith('.md')) seen.addAll(_formulas(f.readAsStringSync()));
      }
    }
    final bad = [for (final (tex, d) in seen) if (!parseTex(tex, display: d).ok) tex];
    printOnFailure(bad.join('\n---\n'));
    expect(seen.length, greaterThan(9000));
    expect(bad.length, lessThan(seen.length / 1000));
  }, timeout: const Timeout(Duration(minutes: 3)));

  test('公式算进划线的字与 KaTeX 的可见文字一致', () {
    String text(String tex, {bool display = false}) => parseTex(tex, display: display).text;
    expect(text(r'\frac12'), '21\u200b');
    expect(text(r'z_n^k'), 'znk\u200b');
    expect(text(r'x \to -1'), 'x→−1');
    expect(text(r'\begin{bmatrix} A & B \end{bmatrix}'), '[A\u200bB\u200b]');
    expect(text(r'\lim_{x \to 0} f', display: true), 'x→0lim\u200bf');
    expect(text(r'\lim_{x \to 0} f'), 'limx→0\u200bf');
  });

  test('网页划的公式找得回来，零宽字符不同也行', () {
    final page = PageText([(key: 'a', text: '设 xn\u200b≤1，则收敛')]);
    final hit = resolveAnchor(page, anchorKey: 'a', startOff: 0, quote: 'xn≤1，则')!;
    expect(page.text.substring(hit.start, hit.end), 'xn\u200b≤1，则');
  });

  testWidgets('选到公式就是整条，划线能画上去', (t) async {
    final c = await _show(t, r'Alpha $a^2 + b^2 = c^2$ omega end.');
    final a = t.getTopLeft(find.textContaining('Alpha', findRichText: true));
    final last = _atom('c2');
    expect(last, findsOneWidget);
    await _drag(t, a + const Offset(2, 12), t.getCenter(last) + const Offset(3, 0));
    final sel = c.current()!;
    expect(sel.anchor.quote, 'Alpha a2+b2=c2');
    expect(sel.anchor.startOff, 0);
    expect(sel.anchor.endOff, 14);
  });

  testWidgets('只划住公式一部分时扩到整条', (t) async {
    final c = await _show(t, r'Alpha $a^2 + b^2 = c^2$ omega end.');
    final from = t.getCenter(_atom('c2'));
    await _drag(t, from, from + const Offset(90, 0));
    expect(c.current()!.anchor.quote, startsWith('a2+b2=c2'));
  });

  testWidgets('解析不了的公式显示原文，不出错', (t) async {
    await _show(t, r'坏的 $\frac{a$ 和' '\n\n' r'$$\begin{oops} x$$');
    expect(t.takeException(), isNull);
    expect(find.textContaining(r'\frac{a', findRichText: true), findsOneWidget);
    expect(find.textContaining(r'\begin{oops}', findRichText: true), findsOneWidget);
  });

  testWidgets('原始 HTML 不露标签', (t) async {
    await _show(
      t,
      '水是 H<sub>2</sub>O，<del>旧</del><u>新</u>，<span id="fn-1" class="fn">[1]</span> 注。\n\n'
      '<table><tr><th>甲</th></tr><tr><td>乙<br>丙</td></tr></table>',
    );
    expect(find.textContaining('<', findRichText: true), findsNothing);
    expect(_atom('2'), findsOneWidget);
    expect(find.textContaining('乙', findRichText: true), findsWidgets);
  });

  testWidgets('对照：英文栏的位置带 en: 前缀，中文栏和纯中文时一样', (t) async {
    final c = await _show(t, '# 大标题\n\n## 函数\n\n中文段落在这里。', en: '# Big\n\n## Functions\n\nEnglish paragraph here.');
    final en = t.getTopLeft(find.textContaining('English', findRichText: true));
    await _drag(t, en + const Offset(1, 10), en + const Offset(100, 10));
    expect(c.current()!.anchor.anchorKey, 'en:top/2');
    expect(c.current()!.label, '开头 第 2 段（英文）');
    final zh = t.getTopLeft(find.textContaining('中文段落', findRichText: true));
    await _drag(t, zh + const Offset(1, 10), zh + const Offset(60, 10));
    expect(c.current()!.anchor.anchorKey, '函数/1');
  });
}
