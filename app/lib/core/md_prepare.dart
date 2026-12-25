/// 讲义原文里夹的 HTML：解析前换成等价的 Markdown，读者不会看到标签。
/// 行内的 <i>、<b>、<sub>、<sup>、<del>、<u>、<code> 等留给 md_math.dart 里的行内规则。
/// 传进来的文字已经把代码和公式换成占位符，这里不用担心改到代码。
library;

RegExp _re(String s) => RegExp(s, caseSensitive: false);

final _video = RegExp(r'<!-- video: ([\w-]+) -->\s*(?:\[▶ 视频\]\([^)]*\)\s*)?');
final _drop = [
  RegExp(r'<!--[\s\S]*?-->'),
  _re(r'<(video|iframe|svg|style|script)\b[\s\S]*?</\1>'),
  _re(r'<div class="figure">[\s\S]*?</div>'),
];
final _pre = _re(r'<pre\b[^>]*>([\s\S]*?)</pre>');
final _table = _re(r'<table\b[^>]*>([\s\S]*?)</table>');
final _tr = _re(r'<tr\b[^>]*>([\s\S]*?)(?=<tr\b|</tr>|$)');
final _cell = _re(r'<t[dh]\b[^>]*>([\s\S]*?)(?=<t[dh]\b|</t[dh]>|$)');
final _summary = _re(r'<details[^>]*>\s*<summary[^>]*>([\s\S]*?)</summary>');
final _heading = _re(r'<h([1-6])\b[^>]*>([\s\S]*?)</h\1>');
final _img = _re(r'<img\b([^>]*?)/?>');
final _link = _re(r'''<a\b[^>]*?\bhref\s*=\s*["']([^"']*)["'][^>]*>([\s\S]*?)</a>''');
final _noteRef = RegExp(r'<sup><a href="#fn-\d+">\[(\d+)\]</a></sup>');
final _note = RegExp(r'<span id="fn-\d+" class="fn">\[(\d+)\]</span>');
final _anyTag = RegExp(r'</?[a-zA-Z][^>]*>');
final _blockTag = _re(r'</?(?:div|p|center|section|figure|figcaption|article|header|footer|thead|tbody|tr|td|th|table|a|img|summary|dl|dt|dd|font|main|nav)(?:\s[^>]*)?/?>');

String _attr(String attrs, String name) =>
    RegExp('\\b$name\\s*=\\s*(?:"([^"]*)"|\'([^\']*)\'|([^\\s>]+))', caseSensitive: false)
        .firstMatch(attrs)
        .let((m) => m == null ? '' : m[1] ?? m[2] ?? m[3] ?? '');

extension<T> on T {
  R let<R>(R Function(T) f) => f(this);
}

/// 表格的一格：换行和列表压成一行，竖线转义
String _cellText(String s) => _inline(s)
    .replaceAll(_re(r'<br\s*/?>|</li>'), ' ')
    .replaceAll(_re(r'</?(?:ul|ol|li)\b[^>]*>'), '')
    .replaceAll(_blockTag, '')
    .replaceAll(RegExp(r'\s+'), ' ')
    .replaceAll('|', r'\|')
    .trim();

String _tableMd(String body) {
  final rows = [
    for (final r in _tr.allMatches(body)) [for (final c in _cell.allMatches(r[1]!)) _cellText(c[1]!)],
  ].where((r) => r.isNotEmpty).toList();
  if (rows.isEmpty) return '';
  final width = rows.map((r) => r.length).reduce((a, b) => a > b ? a : b);
  String line(List<String> r) => '| ${[...r, for (var i = r.length; i < width; i++) ''].join(' | ')} |';
  return '\n\n${line(rows.first)}\n|${' --- |' * width}\n${rows.skip(1).map(line).join('\n')}\n\n';
}

String _inline(String s) => s
    .replaceAllMapped(_img, (m) {
      final src = _attr(m[1]!, 'src');
      final alt = _attr(m[1]!, 'alt').replaceAll(RegExp(r'[\[\]\n]'), ' ');
      return src.isEmpty ? '' : '![$alt](${src.replaceAll(' ', '%20')})';
    })
    .replaceAllMapped(_link, (m) => m[2]!.trim().isEmpty ? '' : '[${m[2]!.trim()}](${m[1]})');

String prepareMarkdown(String src) {
  var s = src.replaceAllMapped(_video, (m) => '[▶ YouTube 视频](https://www.youtube.com/watch?v=${m[1]})\n\n');
  if (!s.contains('<')) return s;
  s = s
      .replaceAllMapped(_noteRef, (m) => '<sup>[${m[1]}]</sup>')
      .replaceAllMapped(_note, (m) => '<span>[${m[1]}]</span>');
  for (final re in _drop) {
    s = s.replaceAll(re, '');
  }
  return _inline(
        s
            .replaceAllMapped(_pre, (m) => '\n\n```\n${m[1]!.replaceAll(_anyTag, '').trim()}\n```\n\n')
            .replaceAllMapped(_table, (m) => _tableMd(m[1]!))
            .replaceAllMapped(
              _summary,
              (m) => '\n\n**▸ ${m[1]!.replaceAll(_anyTag, '').replaceAll('**', '').replaceAll(RegExp(r'\s+'), ' ').trim()}**\n\n',
            )
            .replaceAll(_re(r'</?details[^>]*>'), '\n')
            .replaceAllMapped(_heading, (m) => '\n\n${'#' * int.parse(m[1]!)} ${m[2]!.replaceAll(RegExp(r'\s+'), ' ').trim()}\n\n'),
      )
      .replaceAllMapped(_re(r'[ \t]*<li\b[^>]*>\s*'), (_) => '\n- ')
      .replaceAll(_re(r'</li>'), '')
      .replaceAll(_re(r'</?(?:ul|ol)\b[^>]*>'), '\n\n')
      .replaceAll(_re(r'<br\s*/?>'), '  \n')
      .replaceAll(_blockTag, '');
}
