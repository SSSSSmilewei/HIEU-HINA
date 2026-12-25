/// 中英对照：把英文和中文讲义拆成块、对齐成「上英下中」。逐行移植自网页 src/client/bilingual.ts，
/// 规则和常数要一起改（test/bilingual_test.dart 拿网页版的输出对拍）。
library;

import 'dart:math' as math;

import 'footnotes.dart';

enum MdBlockKind { heading, code, math, table, list, quote, hr, details, paragraph }

class MdBlock {
  const MdBlock(this.kind, this.text, [this.depth]);
  final MdBlockKind kind;
  final String text;
  final int? depth;
}

final _fenceRe = RegExp(r'^ {0,3}(`{3,}|~{3,})');
final _headingRe = RegExp(r'^ {0,3}(#{1,6})\s+');
final _hrRe = RegExp(r'^ {0,3}(?:[-*_]\s*){3,}$');
final _listRe = RegExp(r'^ {0,3}(?:[-*+]|\d+[.)])\s+');
final _tableRe = RegExp(r'^ {0,3}\|.*\|');
final _tableSep = RegExp(r'^ {0,3}\|?[\s:-]+\|');
final _comment = RegExp(r'^ {0,3}<!--(?!\s*video:)');
final _dollars = RegExp(r'^ {0,3}\$\$');
final _dollarsLine = RegExp(r'^ {0,3}\$\$[\s\S]+\$\$[ \t]*$');
final _dollarsEnd = RegExp(r'\$\$[ \t]*$');
final _bracket = RegExp(r'^ {0,3}\\\[\s*$');
final _bracketEnd = RegExp(r'\\\][ \t]*$');
final _details = RegExp(r'^ {0,3}<details\b', caseSensitive: false);
final _detailsEnd = RegExp(r'</details>', caseSensitive: false);
final _quote = RegExp(r'^ {0,3}>');
// 网页版就是这个写法：行首至少两个空格，或行里任何地方有制表符
final _indented = RegExp(r'^ {2,}|\t');

/// 把 Markdown 拆成顶层内容块（标题、代码块、独立公式、表格、列表、引用、折叠块、段落）
List<MdBlock> splitMdBlocks(String md) {
  final lines = md.replaceAll(RegExp(r'\r\n?'), '\n').split('\n');
  final blocks = <MdBlock>[];
  var i = 0;
  final n = lines.length;
  bool tableAt(int x) => _tableRe.hasMatch(lines[x]) && x + 1 < n && _tableSep.hasMatch(lines[x + 1]);

  while (i < n) {
    final line = lines[i];
    if (line.trim().isEmpty) {
      i++;
      continue;
    }

    // 0. HTML 注释：不显示，整段跳过；视频标记留给渲染时处理
    if (_comment.hasMatch(line)) {
      final end = lines.indexWhere((l) => l.contains('-->'), i);
      if (end < 0) break;
      final rest = lines[end].substring(lines[end].indexOf('-->') + 3);
      if (rest.trim().isNotEmpty) {
        lines[end] = rest;
        i = end;
      } else {
        i = end + 1;
      }
      continue;
    }

    /// 收下当前行，再一直收到满足 [last] 的那一行（含）
    List<String> until(bool Function(String) last) {
      final buf = [line];
      i++;
      while (i < n) {
        buf.add(lines[i]);
        if (last(lines[i++])) break;
      }
      return buf;
    }

    // 1. 围栏代码块
    final fence = _fenceRe.firstMatch(line);
    if (fence != null) {
      final close = RegExp('^ {0,3}${fence[1]![0]}{${fence[1]!.length},}[ \\t]*\$');
      blocks.add(MdBlock(MdBlockKind.code, until(close.hasMatch).join('\n')));
      continue;
    }

    // 2. 独立数学公式
    if (_dollars.hasMatch(line)) {
      if (_dollarsLine.hasMatch(line) && line.trim().length > 2) {
        i++;
        blocks.add(MdBlock(MdBlockKind.math, line));
      } else {
        blocks.add(MdBlock(MdBlockKind.math, until(_dollarsEnd.hasMatch).join('\n')));
      }
      continue;
    }
    if (_bracket.hasMatch(line)) {
      blocks.add(MdBlock(MdBlockKind.math, until(_bracketEnd.hasMatch).join('\n')));
      continue;
    }

    // 3. <details>…</details>
    if (_details.hasMatch(line)) {
      if (_detailsEnd.hasMatch(line)) {
        i++;
        blocks.add(MdBlock(MdBlockKind.details, line));
      } else {
        blocks.add(MdBlock(MdBlockKind.details, until(_detailsEnd.hasMatch).join('\n')));
      }
      continue;
    }

    // 4. 标题
    final h = _headingRe.firstMatch(line);
    if (h != null) {
      blocks.add(MdBlock(MdBlockKind.heading, line, h[1]!.length));
      i++;
      continue;
    }

    // 5. 分割线
    if (_hrRe.hasMatch(line)) {
      blocks.add(MdBlock(MdBlockKind.hr, line));
      i++;
      continue;
    }

    // 6. 引用块
    if (_quote.hasMatch(line)) {
      final buf = [line];
      i++;
      while (i < n && lines[i].trim().isNotEmpty) {
        final quoted = _quote.hasMatch(lines[i]);
        if (!quoted && (_headingRe.hasMatch(lines[i]) || _fenceRe.hasMatch(lines[i]) || _hrRe.hasMatch(lines[i]))) break;
        buf.add(lines[i]);
        i++;
      }
      blocks.add(MdBlock(MdBlockKind.quote, buf.join('\n')));
      continue;
    }

    // 7. 表格
    if (tableAt(i)) {
      final buf = [line];
      i++;
      while (i < n && lines[i].trim().isNotEmpty && lines[i].contains('|')) {
        buf.add(lines[i]);
        i++;
      }
      blocks.add(MdBlock(MdBlockKind.table, buf.join('\n')));
      continue;
    }

    // 8. 列表（包含缩进续行及松散列表）
    if (_listRe.hasMatch(line)) {
      final buf = [line];
      i++;
      while (i < n) {
        final cur = lines[i];
        if (cur.trim().isEmpty) {
          // 空行后面如果还是列表项或缩进块，继续算同一个列表
          if (i + 1 < n && (_listRe.hasMatch(lines[i + 1]) || _indented.hasMatch(lines[i + 1]))) {
            buf.add(cur);
            i++;
            continue;
          }
          break;
        }
        if (_fenceRe.hasMatch(cur) || _headingRe.hasMatch(cur) || _hrRe.hasMatch(cur)) break;
        buf.add(cur);
        i++;
      }
      blocks.add(MdBlock(MdBlockKind.list, buf.join('\n')));
      continue;
    }

    // 9. 普通段落
    final buf = [line];
    i++;
    while (i < n) {
      final cur = lines[i];
      if (cur.trim().isEmpty ||
          _fenceRe.hasMatch(cur) ||
          _headingRe.hasMatch(cur) ||
          _hrRe.hasMatch(cur) ||
          _quote.hasMatch(cur) ||
          _dollars.hasMatch(cur) ||
          _bracket.hasMatch(cur) ||
          _details.hasMatch(cur) ||
          _listRe.hasMatch(cur) ||
          tableAt(i)) {
        break;
      }
      buf.add(cur);
      i++;
    }
    blocks.add(MdBlock(MdBlockKind.paragraph, buf.join('\n')));
  }
  return blocks;
}

enum BiKind { shared, heading, pair }

/// 对照的一行：shared 只显示一次（代码、公式相同），heading 是一对标题，pair 是一对段落（一边可以为空）
class BiRow {
  const BiRow(this.kind, {this.en = '', this.zh = ''});
  final BiKind kind;
  final String en;
  final String zh;
}

final _space = RegExp(r'\s+');

String _normCode(String s) => s.replaceAll(RegExp(r'\r\n?'), '\n').trim();

final _skelFence = RegExp(r'^ {0,3}(?:`{3,}|~{3,}).*$', multiLine: true);
final _skelBlock = RegExp(r'/\*[\s\S]*?\*/');
final _skelDoc = RegExp(r'^\s*"""[\s\S]*?"""', multiLine: true);
final _skelLine = RegExp(r'(^|\s)(?://|#(?!include|define|if|endif|else|pragma)|;;|--\s).*$', multiLine: true);
final _skelQuote = RegExp('["\'`“”‘’]');

/// 去掉围栏语言、注释、空白和引号差异后的代码骨架：只有注释被翻译过的两份代码骨架相同
String _codeSkeleton(String s) => s
    .replaceAll(_skelFence, '')
    .replaceAll(_skelBlock, '')
    .replaceAll(_skelDoc, '')
    .replaceAllMapped(_skelLine, (m) => m[1]!)
    .replaceAll(_skelQuote, '"')
    .replaceAll(_space, '');

final _picRe = RegExp(r'^!\[[^\]]*\]\((\S+?)\)$');
final _foldRe = RegExp(r'^<details><summary>([^<]*)</summary>\s*(```[\s\S]*?\n```)\s*</details>$');
final _twoFences = RegExp(r'\n```[\s\S]*\n```');

/// 单独成段的配图的地址；英文页用 img/en/ 下的同名图，换成中文那张的地址再比
String? _pic(String t) => _picRe.firstMatch(t.trim())?[1]?.replaceFirst('/img/en/', '/img/');

final _hanzi = RegExp(r'[\u3400-\u9fff]');
final _word = RegExp(r'[a-z0-9_]+');

/// 行数相同、不同的几行在中文版里都带汉字，并且至少三分之一的行原样相同：看中文版那份就够（规则同网页 onlyTextTranslated）
bool _onlyTextTranslated(String en, String zh) {
  final a = _normCode(en).split('\n');
  final b = _normCode(zh).split('\n');
  if (a.length != b.length) return false;
  var same = 0;
  var total = 0;
  for (var i = 1; i < a.length - 1; i++) {
    final x = a[i].trim();
    final y = b[i].trim();
    if (x.isEmpty && y.isEmpty) continue;
    total++;
    if (x == y) {
      same++;
    } else if (!_hanzi.hasMatch(y)) {
      return false;
    }
  }
  return same > 0 && same * 3 >= total;
}

/// 四分之三以上的词相同：重复显示没有意义（规则同网页 mostlySameWords）
bool _mostlySameWords(String en, String zh) {
  List<String> words(String s) => [for (final m in _word.allMatches(s.toLowerCase())) m[0]!];
  final a = words(en);
  final b = words(zh);
  if (a.length < 6 || b.length < 6) return false;
  final left = <String, int>{};
  for (final w in a) {
    left[w] = (left[w] ?? 0) + 1;
  }
  var same = 0;
  for (final w in b) {
    final n = left[w] ?? 0;
    if (n > 0) {
      same++;
      left[w] = n - 1;
    }
  }
  return same * 8 >= (a.length + b.length) * 3;
}

/// 两个块是否几乎相同（代码、公式、分割线、配图、只装一段代码的折叠块），对照时只显示一次
bool _isShared(MdBlock a, MdBlock b) {
  if (a.kind != b.kind) return false;
  if (a.kind == MdBlockKind.hr) return true;
  if (a.kind == MdBlockKind.paragraph) {
    if (_normCode(a.text) == _normCode(b.text)) return true;
    final url = _pic(a.text);
    return url != null && url == _pic(b.text);
  }
  if (a.kind == MdBlockKind.details) {
    final x = _foldRe.firstMatch(a.text.trim());
    final y = _foldRe.firstMatch(b.text.trim());
    return x != null &&
        y != null &&
        x[1] == y[1] &&
        !_twoFences.hasMatch(x[2]!.substring(3)) &&
        _codeSkeleton(x[2]!) == _codeSkeleton(y[2]!);
  }
  if (!_verbatim(a)) return false;
  if (_normCode(a.text) == _normCode(b.text)) return true;
  if (a.kind == MdBlockKind.math) return a.text.replaceAll(_space, '') == b.text.replaceAll(_space, '');
  final sk = _codeSkeleton(a.text);
  return (sk.length >= 8 && sk == _codeSkeleton(b.text)) ||
      _onlyTextTranslated(a.text, b.text) ||
      _mostlySameWords(a.text, b.text);
}

class _Feature {
  _Feature(this.block, this.size, this.tokens, {required this.image});
  final MdBlock block;

  /// 折算长度：一个汉字约等于 2.2 个英文字符
  final double size;

  /// 译文里照样会出现的记号：行内代码、数字、拉丁词、链接地址
  final Set<String> tokens;
  final bool image;
}

final _cjk = RegExp(r'[\u3400-\u9fff\uff00-\uffef]');
final _token = RegExp(r'https?://[^\s)>"]+|[A-Za-z_][\w.-]*|\d+(?:\.\d+)?');
final _digit = RegExp(r'\d');
final _image = RegExp(r'^\s*(?:!\[|<img\b|<figure\b)');

_Feature _featureOf(MdBlock block) {
  final text = block.text;
  final prose = text.replaceAll(RegExp(r'\]\([^)]*\)'), ']').replaceAll(RegExp(r'<[^>]+>'), '');
  final cjk = _cjk.allMatches(prose).length;
  final tokens = <String>{};
  for (final m in _token.allMatches(text)) {
    final t = m[0]!.toLowerCase().replaceFirst(RegExp(r'[.\-/]+$'), '');
    if (t.length >= 2 || _digit.hasMatch(t)) tokens.add(t);
  }
  return _Feature(block, math.max(1, prose.length - cjk + cjk * 2.2), tokens, image: _image.hasMatch(text));
}

bool _verbatim(MdBlock b) => b.kind == MdBlockKind.code || b.kind == MdBlockKind.math;

/// 中文块里的记号有多少能在英文块里找到（0–1）；没有记号时返回 null
double? _overlap(_Feature en, _Feature zh) {
  if (zh.tokens.isEmpty) return null;
  return zh.tokens.where(en.tokens.contains).length / zh.tokens.length;
}

/// 一对一配对的代价，越小越像互为译文
double _pairCost(_Feature en, _Feature zh) {
  final a = en.block;
  final b = zh.block;
  if (_isShared(a, b)) return -2;
  if (_verbatim(a) != _verbatim(b)) return 8;
  if (a.kind == MdBlockKind.hr || b.kind == MdBlockKind.hr) return 8;
  final overlap = _overlap(en, zh);
  if (_verbatim(a)) {
    if (a.kind != b.kind) return 8;
    return 2.5 - 3.5 * (overlap ?? 0);
  }
  var cost = 0.9 * math.min(2.5, math.log(en.size / zh.size).abs());
  if (a.kind != b.kind) cost += 1;
  if (en.image != zh.image) cost += 2.5;
  // 记号越少越不可靠，按数量给权重
  if (overlap != null) cost += (0.5 - overlap) * math.min(1, zh.tokens.length / 3) * 2;
  return cost;
}

_Feature _merge(List<_Feature> list) {
  if (list.length == 1) return list.first;
  var size = 0.0;
  final tokens = <String>{};
  for (final f in list) {
    size += f.size;
    tokens.addAll(f.tokens);
  }
  return _Feature(list.first.block, size, tokens, image: list.every((f) => f.image));
}

/// 单独成行（另一种语言没有对应段落）的代价；多段并成一段的代价
const _skipCost = 2.2;
const _mergeCost = 0.7;
const _maxMerge = 3;

/// 同一小节内的顺序对齐：一对一、一对多、多对一，实在没有对应的块单独成行
List<BiRow> _pairSection(List<MdBlock> enList, List<MdBlock> zhList) {
  final m = enList.length;
  final k = zhList.length;
  if (m == 0) return [for (final z in zhList) BiRow(BiKind.pair, zh: z.text)];
  if (k == 0) return [for (final e in enList) BiRow(BiKind.pair, en: e.text)];

  final en = enList.map(_featureOf).toList();
  final zh = zhList.map(_featureOf).toList();
  final width = k + 1;
  final best = List<double>.filled((m + 1) * width, double.infinity);
  final step = List<int>.filled((m + 1) * width, 0);
  best[0] = 0;
  void relax(int at, double cost, int de, int dz) {
    if (cost < best[at] - 1e-9) {
      best[at] = cost;
      step[at] = de * 8 + dz;
    }
  }

  bool mergeable(List<MdBlock> list, int from, int n) => list
      .getRange(from, from + n)
      .every((b) => !_verbatim(b) && b.kind != MdBlockKind.hr && b.kind != MdBlockKind.heading);

  for (var i = 0; i <= m; i++) {
    for (var j = 0; j <= k; j++) {
      final at = i * width + j;
      final base = best[at];
      if (base == double.infinity) continue;
      if (i < m && j < k) relax(at + width + 1, base + _pairCost(en[i], zh[j]), 1, 1);
      if (i < m) relax(at + width, base + _skipCost, 1, 0);
      if (j < k) relax(at + 1, base + _skipCost, 0, 1);
      if (i < m && j < k) {
        for (var n = 2; n <= _maxMerge; n++) {
          final extra = _mergeCost * (n - 1);
          if (i + n <= m && mergeable(enList, i, n) && mergeable(zhList, j, 1)) {
            relax(at + n * width + 1, base + extra + _pairCost(_merge(en.sublist(i, i + n)), zh[j]), n, 1);
          }
          if (j + n <= k && mergeable(zhList, j, n) && mergeable(enList, i, 1)) {
            relax(at + width + n, base + extra + _pairCost(en[i], _merge(zh.sublist(j, j + n))), 1, n);
          }
        }
      }
    }
  }

  final rows = <BiRow>[];
  var i = m;
  var j = k;
  String join(List<MdBlock> l) => l.map((b) => b.text).join('\n\n');
  while (i > 0 || j > 0) {
    final move = step[i * width + j];
    final de = move >> 3;
    final dz = move & 7;
    final es = enList.sublist(i - de, i);
    final zs = zhList.sublist(j - dz, j);
    rows.add(
      de == 1 && dz == 1 && _isShared(es.first, zs.first)
          ? BiRow(BiKind.shared, zh: zs.first.text)
          : BiRow(BiKind.pair, en: join(es), zh: join(zs)),
    );
    i -= de;
    j -= dz;
  }
  return rows.reversed.toList();
}

class _Head {
  _Head(this.idx, this.depth, this.f, this.size);
  final int idx;
  final int depth;
  final _Feature f;
  final int size;
}

/// 以标题为锚点对齐：标题只在同层级之间配对，优先配记号相同的，再比小节长度
List<BiRow> alignBilingualBlocks(List<MdBlock> enBlocks, List<MdBlock> zhBlocks) {
  List<_Head> heads(List<MdBlock> blocks) {
    final at = [
      for (var i = 0; i < blocks.length; i++)
        if (blocks[i].kind == MdBlockKind.heading) i,
    ];
    return [
      for (var n = 0; n < at.length; n++)
        _Head(
          at[n],
          blocks[at[n]].depth ?? 2,
          _featureOf(blocks[at[n]]),
          (n + 1 < at.length ? at[n + 1] : blocks.length) - at[n],
        ),
    ];
  }

  final enHeads = heads(enBlocks);
  final zhHeads = heads(zhBlocks);
  final m = enHeads.length;
  final k = zhHeads.length;
  double gain(int i, int j) {
    final a = enHeads[i];
    final b = zhHeads[j];
    if (a.depth != b.depth) return 0;
    final overlap = _overlap(a.f, b.f);
    final sizes = math.min(a.size, b.size) / math.max(a.size, b.size);
    return 1 + (overlap == null ? 0 : overlap - 0.5) + 0.3 * sizes;
  }

  final dp = List.generate(m + 1, (_) => List<double>.filled(k + 1, 0));
  for (var i = m - 1; i >= 0; i--) {
    for (var j = k - 1; j >= 0; j--) {
      final g = gain(i, j);
      dp[i][j] = math.max(math.max(dp[i + 1][j], dp[i][j + 1]), g > 0 ? dp[i + 1][j + 1] + g : 0);
    }
  }
  final rows = <BiRow>[];
  var prevE = 0;
  var prevZ = 0;
  var i = 0;
  var j = 0;
  while (i < m && j < k) {
    final g = gain(i, j);
    if (g > 0 && dp[i][j] == dp[i + 1][j + 1] + g) {
      final he = enHeads[i].idx;
      final hz = zhHeads[j].idx;
      rows
        ..addAll(_pairSection(enBlocks.sublist(prevE, he), zhBlocks.sublist(prevZ, hz)))
        ..add(BiRow(BiKind.heading, en: enBlocks[he].text, zh: zhBlocks[hz].text));
      prevE = he + 1;
      prevZ = hz + 1;
      i++;
      j++;
    } else if (dp[i + 1][j] >= dp[i][j + 1]) {
      i++;
    } else {
      j++;
    }
  }
  return rows..addAll(_pairSection(enBlocks.sublist(prevE), zhBlocks.sublist(prevZ)));
}

final _linkDef = RegExp('^ {0,3}\\[([^\\]^]+)\\]:[ \\t]+<?(\\S+?)>?(?:[ \\t]+["\'(].*["\')])?[ \\t]*\$', multiLine: true);
final _linkRef = RegExp(
  r'(^ {0,3}(`{3,})[\s\S]*?^ {0,3}\2[^\n]*$)|(`+)[^`]*\3|\[([^\[\]]+)\]\[([^\]]*)\]',
  multiLine: true,
);

/// [文字][编号] 换成 [文字](网址)：定义在页尾，逐段渲染时会找不到
String inlineRefs(String md) {
  final defs = {for (final m in _linkDef.allMatches(md)) m[1]!.toLowerCase(): m[2]!};
  if (defs.isEmpty) return md;
  return md.replaceAllMapped(_linkRef, (m) {
    final text = m[4];
    if (text == null) return m[0]!;
    final key = m[5] ?? '';
    final href = defs[(key.isEmpty ? text : key).toLowerCase()];
    return href == null ? m[0]! : '[$text]($href)';
  });
}

/// 两篇讲义对齐成一行一行；[dropTitle] 去掉各自开头的一级标题（页面上已经有了）
List<BiRow> bilingualRows(String enMd, String zhMd, {bool dropTitle = false}) {
  List<MdBlock> blocks(String md) {
    final list = splitMdBlocks(inlineRefs(footnotes(md)));
    final drop = dropTitle && list.isNotEmpty && list.first.kind == MdBlockKind.heading && list.first.depth == 1;
    return drop ? list.sublist(1) : list;
  }

  return alignBilingualBlocks(blocks(enMd), blocks(zhMd));
}
