/// 划线的定位（移植自网站 src/client/reader/anchor.ts，纯 Dart，不依赖界面）。
///
/// 存的是「起点块 + 块内偏移 + 原文 + 前后各 32 字」；找回顺序：
/// 起点块偏移处正好是原文 → 全文搜原文（块内优先、前后文最像、离原位置最近的那处）
/// → 压缩空白后再搜 → 找不到返回 null。偏移按 UTF-16 下标（和 JS 字符串、Dart 字符串一致）。
library;

const int kAnchorContext = 32;

/// 存到服务器的定位
class TextAnchor {
  const TextAnchor({
    required this.anchorKey,
    required this.startOff,
    required this.endOff,
    required this.quote,
    this.prefix = '',
    this.suffix = '',
  });
  final String anchorKey;
  final int startOff;
  final int endOff;
  final String quote;
  final String prefix;
  final String suffix;
}

/// 整页的文字：按块拼起来，块与块之间不加分隔（和网页把文字节点直接连起来一致）。
class PageText {
  PageText(List<({String key, String text})> blocks)
    : keys = [for (final b in blocks) b.key],
      starts = [],
      text = blocks.map((b) => b.text).join() {
    var at = 0;
    for (final b in blocks) {
      starts.add(at);
      at += b.text.length;
    }
    for (var i = 0; i < keys.length; i++) {
      firstOf.putIfAbsent(keys[i], () => i);
    }
  }

  final List<String> keys;

  /// 每块在全文里的起点
  final List<int> starts;
  final String text;

  /// 位置标记 → 第一块的下标
  final Map<String, int> firstOf = {};

  int get blockCount => keys.length;
  int blockStart(int i) => starts[i];
  int blockEnd(int i) => i + 1 < starts.length ? starts[i + 1] : text.length;

  /// 全文偏移落在哪一块（二分）；空块跳过，落在块交界时归后一块
  int blockAt(int g) {
    var lo = 0;
    var hi = starts.length - 1;
    while (lo < hi) {
      final mid = (lo + hi + 1) >> 1;
      if (starts[mid] <= g) {
        lo = mid;
      } else {
        hi = mid - 1;
      }
    }
    return lo;
  }

  /// 全文区间 [start, end) 拆成每块一段：(块下标, 块内起点, 块内终点)
  List<({int block, int start, int end})> split(int start, int end) {
    final out = <({int block, int start, int end})>[];
    if (starts.isEmpty || end <= start) return out;
    for (var i = blockAt(start); i < starts.length; i++) {
      final bs = starts[i];
      final be = blockEnd(i);
      if (bs >= end) break;
      final s = start > bs ? start : bs;
      final e = end < be ? end : be;
      if (e > s) out.add((block: i, start: s - bs, end: e - bs));
    }
    return out;
  }
}

final _ws = RegExp(r'\s');

/// 块内的选区 → 存储用的定位。[start]/[end] 是块文字里的下标；两端的空白会去掉，
/// 去完是空就返回 null。前后文只取本块内的字（网页会跨块取，找回时只影响打分）。
TextAnchor? anchorFromBlock({
  required String anchorKey,
  required String blockText,
  required int start,
  required int end,
}) {
  var s = start < end ? start : end;
  var e = start < end ? end : start;
  s = s.clamp(0, blockText.length);
  e = e.clamp(0, blockText.length);
  while (s < e && _ws.hasMatch(blockText[s])) {
    s++;
  }
  while (e > s && _ws.hasMatch(blockText[e - 1])) {
    e--;
  }
  if (e <= s) return null;
  return TextAnchor(
    anchorKey: anchorKey,
    startOff: s,
    endOff: e,
    quote: blockText.substring(s, e),
    prefix: blockText.substring(s - kAnchorContext < 0 ? 0 : s - kAnchorContext, s),
    suffix: blockText.substring(
      e,
      e + kAnchorContext > blockText.length ? blockText.length : e + kAnchorContext,
    ),
  );
}

/// 拿不到选区偏移时（只知道选中了哪些字）：在块文字里搜 [selected]，多处命中取离 [hint] 最近的那处。
TextAnchor? anchorFromQuote({
  required String anchorKey,
  required String blockText,
  required String selected,
  int hint = 0,
}) {
  if (selected.trim().isEmpty) return null;
  var at = -1;
  var bestDist = 1 << 30;
  for (
    var i = blockText.indexOf(selected);
    i >= 0;
    i = blockText.indexOf(selected, i + 1)
  ) {
    final d = (i - hint).abs();
    if (d < bestDist) {
      bestDist = d;
      at = i;
    }
  }
  if (at < 0) return null;
  return anchorFromBlock(
    anchorKey: anchorKey,
    blockText: blockText,
    start: at,
    end: at + selected.length,
  );
}

/// 两段文字从某一端开始有多少字相同
int _common(String a, String b, {required bool fromEnd}) {
  var n = 0;
  final la = a.length;
  final lb = b.length;
  while (n < la && n < lb) {
    final same = fromEnd ? a[la - 1 - n] == b[lb - 1 - n] : a[n] == b[n];
    if (!same) break;
    n++;
  }
  return n;
}

String _squash(String s) => s.replaceAll(RegExp(r'\s+'), ' ');

/// 存储的定位 → 现在页面上的全文区间 [start, end)；找不到返回 null。
({int start, int end})? resolveAnchor(
  PageText ix, {
  required String anchorKey,
  int? startOff,
  String? quote,
  String? prefix,
  String? suffix,
}) {
  final q = quote ?? '';
  if (q.isEmpty) return null;
  final bi = ix.firstOf[anchorKey];
  final bs = bi == null ? null : ix.blockStart(bi);
  final text = ix.text;
  // 1. 偏移处正好是原文
  if (bs != null && startOff != null) {
    final s = bs + startOff;
    if (s >= 0 && s + q.length <= text.length && text.substring(s, s + q.length) == q) {
      return (start: s, end: s + q.length);
    }
  }
  // 2/3. 搜原文：块里优先，再全文
  final expected = bs != null && startOff != null ? bs + startOff : -1;
  final hits = <int>[];
  for (
    var i = text.indexOf(q);
    i >= 0 && hits.length < 200;
    i = text.indexOf(q, i + 1)
  ) {
    hits.add(i);
  }
  if (hits.isNotEmpty) {
    final be = bi == null ? -1 : ix.blockEnd(bi);
    var best = hits.first;
    var bestScore = double.negativeInfinity;
    for (final h in hits) {
      final inBlock = bs != null && h >= bs && h < be ? 1000 : 0;
      final pre = _common(
        text.substring(h - kAnchorContext < 0 ? 0 : h - kAnchorContext, h),
        prefix ?? '',
        fromEnd: true,
      );
      final after = h + q.length;
      final suf = _common(
        text.substring(
          after,
          after + kAnchorContext > text.length ? text.length : after + kAnchorContext,
        ),
        suffix ?? '',
        fromEnd: false,
      );
      final double near = expected >= 0
          ? -((h - expected).abs() > 500 ? 500 : (h - expected).abs()) / 50
          : 0.0;
      final double score = (inBlock + (pre + suf) * 10 + near).toDouble();
      if (score > bestScore) {
        bestScore = score;
        best = h;
      }
    }
    return (start: best, end: best + q.length);
  }
  // 空白不同（讲义重排版）：按压缩空白后的文字找，再映射回去
  final flatQ = _squash(q).trim();
  if (flatQ.length >= 4) {
    final map = <int>[];
    final flat = StringBuffer();
    var last = '';
    for (var i = 0; i < text.length; i++) {
      final ch = _ws.hasMatch(text[i]) ? ' ' : text[i];
      if (ch == ' ' && last == ' ') continue;
      map.add(i);
      flat.write(ch);
      last = ch;
    }
    final at = flat.toString().indexOf(flatQ);
    if (at >= 0) {
      return (start: map[at], end: map[at + flatQ.length - 1] + 1);
    }
  }
  return null;
}
