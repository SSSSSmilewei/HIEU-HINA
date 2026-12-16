// 划线定位（features/pins/anchor.dart，移植自网页 reader/anchor.ts）。
import 'package:flutter_test/flutter_test.dart';
import 'package:hiana_app/features/pins/anchor.dart';

void main() {
  final page = PageText([
    (key: 'intro', text: '开头'),
    (key: 'intro/1', text: '函数可以把一段代码起个名字。调用函数就是执行它。'),
    (key: 'intro/2', text: '调用函数时先算参数，再进函数体。'),
    (key: 'intro/3', text: '总结：函数就是名字加代码。'),
  ]);

  group('从块内选区生成定位', () {
    test('去掉两端空白，带前后文', () {
      const text = '  hello world, this is a very long sentence for testing.  ';
      final a = anchorFromBlock(
        anchorKey: 'k/1',
        blockText: text,
        start: 0,
        end: 7,
      )!;
      expect(a.quote, 'hello');
      expect(a.startOff, 2);
      expect(a.endOff, 7);
      expect(a.prefix, '  ');
      expect(a.suffix, ' world, this is a very long sent');
      expect(a.suffix.length, kAnchorContext);
    });

    test('反向选区也行，全是空白返回 null', () {
      final a = anchorFromBlock(anchorKey: 'k', blockText: 'abcdef', start: 4, end: 1)!;
      expect(a.quote, 'bcd');
      expect(anchorFromBlock(anchorKey: 'k', blockText: 'a   b', start: 1, end: 4), isNull);
    });

    test('只知道选中的字时按离提示最近的那处找', () {
      final a = anchorFromQuote(
        anchorKey: 'k',
        blockText: '函数 一 函数 二 函数',
        selected: '函数',
        hint: 5,
      )!;
      expect(a.startOff, 5);
      expect(anchorFromQuote(anchorKey: 'k', blockText: 'abc', selected: 'zzz'), isNull);
    });
  });

  group('找回定位', () {
    test('偏移处正好是原文', () {
      final r = resolveAnchor(
        page,
        anchorKey: 'intro/1',
        startOff: 14,
        quote: '调用函数',
        prefix: '起个名字。',
        suffix: '就是执行它。',
      )!;
      expect(page.text.substring(r.start, r.end), '调用函数');
      expect(r.start, page.blockStart(1) + 14);
    });

    test('文字挪了位置：按原文在块里找到', () {
      final r = resolveAnchor(
        page,
        anchorKey: 'intro/1',
        startOff: 2, // 旧版讲义里的位置，现在不对了
        quote: '执行它',
      )!;
      expect(page.text.substring(r.start, r.end), '执行它');
      expect(r.start, greaterThan(page.blockStart(1)));
    });

    test('原文跑到别的块里：全文搜到', () {
      final r = resolveAnchor(
        page,
        anchorKey: 'gone/1',
        startOff: 0,
        quote: '先算参数',
      )!;
      expect(page.text.substring(r.start, r.end), '先算参数');
      expect(page.blockAt(r.start), 2);
    });

    test('原文出现多次：前后文挑最像的', () {
      final r = resolveAnchor(
        page,
        anchorKey: 'nowhere',
        quote: '函数',
        prefix: '总结：',
        suffix: '就是名字',
      )!;
      expect(page.blockAt(r.start), 3);
      expect(page.text.substring(r.start - 3, r.start), '总结：');
    });

    test('块内的命中比别处的优先', () {
      final r = resolveAnchor(
        page,
        anchorKey: 'intro/2',
        startOff: 99,
        quote: '函数',
      )!;
      expect(page.blockAt(r.start), 2);
    });

    test('空白变了：按压缩空白找', () {
      final p = PageText([(key: 'a', text: 'foo   bar\n\nbaz qux')]);
      final r = resolveAnchor(p, anchorKey: 'a', quote: 'bar baz qux')!;
      expect(p.text.substring(r.start, r.end), 'bar\n\nbaz qux');
    });

    test('找不到、没有原文：返回 null', () {
      expect(
        resolveAnchor(page, anchorKey: 'intro/1', startOff: 0, quote: '完全不存在的句子'),
        isNull,
      );
      expect(resolveAnchor(page, anchorKey: 'intro/1', quote: ''), isNull);
      expect(resolveAnchor(page, anchorKey: 'intro/1', quote: null), isNull);
    });
  });

  group('跨块拆分', () {
    test('区间拆成每块一段', () {
      final s = page.blockStart(1) + 10;
      final e = page.blockStart(3) + 2;
      final parts = page.split(s, e);
      expect(parts.map((p) => p.block), [1, 2, 3]);
      expect(parts.first.start, 10);
      expect(parts.last.end, 2);
      expect(parts[1].start, 0);
      expect(parts[1].end, '调用函数时先算参数，再进函数体。'.length);
    });
  });
}
