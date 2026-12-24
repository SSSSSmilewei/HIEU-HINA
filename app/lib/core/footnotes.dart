/// 脚注 [^x]：和网页 src/client/footnotes.ts 一致，解析之前换成 HTML（[prepareMarkdown] 再把这几个标签处理掉）。
/// 注释留在原来的位置，引用处是上标编号；编号按引用出现的先后排，没有对应注释的引用原样保留。
library;

// 注释可能写在引用块或列表的缩进里，前缀照原样留着
final _def = RegExp(r'^([ \t>]*)\[\^([^\]\s]+)\]:[ \t]*(.*)$');
final _fence = RegExp(r'^\s*(`{3,}|~{3,})');
final _ref = RegExp(r'(`+)[^`]*\1|\[\^([^\]\s]+)\]');

/// 逐行走，跳过代码块
String _walk(String md, String Function(String line) onText) {
  var fence = '';
  return md
      .split('\n')
      .map((line) {
        final m = _fence.firstMatch(line);
        if (fence.isNotEmpty) {
          if (m != null &&
              m[1]![0] == fence[0] &&
              m[1]!.length >= fence.length &&
              line.trim().substring(m[1]!.length).trim().isEmpty) {
            fence = '';
          }
          return line;
        }
        if (m != null) {
          fence = m[1]!;
          return line;
        }
        return onText(line);
      })
      .join('\n');
}

String footnotes(String md) {
  if (!md.contains('[^')) return md;
  final defs = <String>{};
  _walk(md, (line) {
    final m = _def.firstMatch(line);
    if (m != null) defs.add(m[2]!);
    return line;
  });
  if (defs.isEmpty) return md;

  final numbers = <String, int>{};
  int numberOf(String key) => numbers.putIfAbsent(key, () => numbers.length + 1);
  String refs(String text) => text.replaceAllMapped(_ref, (m) {
    final key = m[2];
    if (key == null || !defs.contains(key)) return m[0]!;
    final n = numberOf(key);
    return '<sup><a href="#fn-$n">[$n]</a></sup>';
  });

  // 先按正文里出现的顺序编号，注释排在引用前面时编号也不会乱
  _walk(md, (line) => _def.hasMatch(line) ? line : refs(line));
  return _walk(md, (line) {
    final m = _def.firstMatch(line);
    if (m == null) return refs(line);
    final n = numberOf(m[2]!);
    return '${m[1]}<span id="fn-$n" class="fn">[$n]</span> ${refs(m[3]!)}';
  });
}
