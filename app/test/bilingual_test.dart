// 中英对照的拆块和对齐：与网页 tests/bilingual.test.ts 对应，再拿真实讲义和网页版的输出对拍。
import 'dart:convert';
import 'dart:io';

import 'package:flutter_test/flutter_test.dart';
import 'package:hiana_app/core/bilingual.dart';
import 'package:hiana_app/core/footnotes.dart';

List<BiRow> _align(String en, String zh) => alignBilingualBlocks(splitMdBlocks(en), splitMdBlocks(zh));

void main() {
  test('拆成标题、段落、代码、公式、列表、表格', () {
    const md =
        '# Title\n\nIntro paragraph line 1\nline 2.\n\n```python\ndef f(x):\n    return x + 1\n```\n\n'
        '\$\$\nE = mc^2\n\$\$\n\n- item a\n- item b\n\n| A | B |\n| --- | --- |\n| 1 | 2 |';
    expect(splitMdBlocks(md).map((b) => b.kind.name), ['heading', 'paragraph', 'code', 'math', 'list', 'table']);
  });

  test('上英下中，相同的代码只出现一次', () {
    const code = '```python\ndef square(x):\n    return x * x\n```';
    final rows = _align(
      '## Functions\n\nFunctions map inputs to outputs.\n\n$code\n\nCall `square(3)` to get `9`.',
      '## 函数\n\n函数将输入映射到输出。\n\n$code\n\n调用 `square(3)` 会得到 `9`。',
    );
    expect(rows.map((r) => (r.kind, r.en, r.zh)), [
      (BiKind.heading, '## Functions', '## 函数'),
      (BiKind.pair, 'Functions map inputs to outputs.', '函数将输入映射到输出。'),
      (BiKind.shared, '', code),
      (BiKind.pair, 'Call `square(3)` to get `9`.', '调用 `square(3)` 会得到 `9`。'),
    ]);
  });

  test('一节里多一段时，下一个标题重新对齐', () {
    final rows = _align(
      '## Part 1\n\nPara A.\n\n## Part 2\n\nPara B.',
      '## 第一部分\n\n段落 A。\n\n> 译注：补充说明。\n\n## 第二部分\n\n段落 B。',
    );
    expect(rows.length, 4);
    expect((rows[2].en, rows[2].zh), ('## Part 2', '## 第二部分'));
    expect((rows[3].en, rows[3].zh), ('Para B.', '段落 B。'));
  });

  test('配图、只差注释或文档字符串的代码、只装这种代码的折叠块只显示一次', () {
    String page(String img, String note) {
      final code = '```python\n# $note\ndef square(x):\n    """$note"""\n    return x * x\n```';
      return '![$note](/learn/x/img/${img}a.webp)\n\n$code\n\n<details><summary>Python</summary>\n\n$code\n\n</details>';
    }

    final rows = _align(page('en/', 'square it'), page('', '平方'));
    expect(rows.map((r) => r.kind), [BiKind.shared, BiKind.shared, BiKind.shared]);
    expect(rows.any((r) => '${r.en}${r.zh}'.contains('square it')), isFalse);
  });

  test('只有字符串被翻译、或只差几个词的代码只显示一次，真正不同的代码两份都留', () {
    BiRow one(String en, String zh) => _align('```js\n$en\n```', '```js\n$zh\n```').single;
    final jsx = one('<ul>\n  <li>Ada</li>\n</ul>', '<ul>\n  <li>艾达</li>\n</ul>');
    expect((jsx.kind, jsx.zh.contains('艾达')), (BiKind.shared, true));
    expect(one(r'$ git commit -m "Fast forward to a common child"', r'$ git commit -m "Fast forwarded to a common child"').kind, BiKind.shared);
    expect(one('let total = add(1, 2);\nconsole.log(total);', 'const xs = [3, 4];\nxs.forEach(print);').kind, BiKind.pair);
  });

  test('HTML 注释里有空行也不会漏出来，视频标记留着', () {
    final blocks = splitMdBlocks('甲\n\n<!-- 旧图\n\n:::{figure} a.png\n-->\n\n<!-- video: abc -->\n\n乙');
    expect(blocks.map((b) => b.text), ['甲', '<!-- video: abc -->', '乙']);
  });

  test('脚注换成编号，引用块里的注释也认；链接编号换成网址', () {
    final out = footnotes('甲[^a]乙[^b] `[^a]`\n\n> [^b]: 乙的注\n\n[^a]: 甲的注\n\n[^c]');
    expect(out, contains('甲<sup><a href="#fn-1">[1]</a></sup>乙<sup><a href="#fn-2">[2]</a></sup> `[^a]`'));
    expect(out, contains('> <span id="fn-2" class="fn">[2]</span> 乙的注'));
    expect(out, contains('[^c]'));
    expect(inlineRefs('见[文档][1]。\n\n[1]: https://a.b/c'), startsWith('见[文档](https://a.b/c)。'));
  });

  // fixtures/bilingual.json：三页真实讲义的开头，rendered 是网页版 renderBilingualHtml 依次渲染的每一段
  test('真实讲义的对齐结果与网页版一致', () {
    final pages = jsonDecode(File('test/fixtures/bilingual.json').readAsStringSync()) as List;
    for (final p in pages.cast<Map<String, dynamic>>()) {
      final rows = bilingualRows(p['en'] as String, p['zh'] as String, dropTitle: true);
      expect(
        [for (final r in rows) ...[if (r.en.isNotEmpty) r.en, if (r.zh.isNotEmpty) r.zh]],
        p['rendered'],
        reason: p['page'] as String,
      );
    }
  });
}
