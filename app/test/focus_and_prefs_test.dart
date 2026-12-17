// 笔记跳转定位（focusPin 所在块挂 key）、找不到原文的钉子上报、划线偏好的存取。
import 'package:flutter/widgets.dart';
import 'package:flutter_miuix/miuix.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:hiana_app/data/pins.dart';
import 'package:hiana_app/data/token_store.dart';
import 'package:hiana_app/features/pins/reader_ui.dart';
import 'package:hiana_app/widgets/markdown_view.dart';

const _src = '# 标题\n\n函数可以把一段代码起个名字。\n\n第二段：Recursion is when a function calls itself.\n';

Pin _pin(String id, String quote, int start, {String key = 'top/1'}) => Pin(
  id: id,
  anchorLabel: '开头',
  anchorKey: key,
  snippet: '',
  status: 'open',
  createdAt: 0,
  author: '我',
  mine: true,
  answered: false,
  votes: 0,
  voted: false,
  messages: const [],
  kind: 'note',
  startOff: start,
  endOff: start + quote.length,
  quote: quote,
  color: 'yellow',
  style: 'marker',
);

class _MemStore extends TokenStore {
  final map = <String, String>{};
  @override
  Future<String?> readKey(String key) async => map[key];
  @override
  Future<void> writeKey(String key, String value) async => map[key] = value;
}

void main() {
  testWidgets('focusPin 所在的块拿到 focusKey；找不到原文的钉子被上报', (t) async {
    final key = GlobalKey();
    Set<String>? missing;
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
                          pins: [
                            _pin('ok', 'Recursion is when', 5, key: 'top/2'),
                            _pin('gone', '这段原文已经被删掉了', 0),
                          ],
                          focusPin: 'ok',
                          focusKey: key,
                          glow: true,
                          onResolved: (ids) => missing = ids,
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
    );
    await t.pump();
    expect(key.currentContext, isNotNull);
    expect(missing, {'gone'});
  });

  test('划线偏好：坏数据退回默认，存了的能读回来', () async {
    expect(parseHlPref(null), (color: 'yellow', style: 'marker'));
    expect(parseHlPref('不是JSON'), (color: 'yellow', style: 'marker'));
    expect(
      parseHlPref('{"color":"pink","style":"nope"}'),
      (color: 'pink', style: 'marker'),
    );
    final store = _MemStore();
    await loadHlPref(store);
    hlPref.value = (color: 'green', style: 'wavy');
    await Future<void>.delayed(Duration.zero);
    expect(parseHlPref(store.map['hiana_hl_pref']), (
      color: 'green',
      style: 'wavy',
    ));
  });
}
