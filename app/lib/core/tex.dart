/// LaTeX 公式的解析：先补齐 flutter_math_fork 不认的写法，再解析，结果缓存。
///
/// [texText] 给出公式算进划线文字的那一串字：网页的划线按 KaTeX 画出来的可见文字算
/// （src/client/reader/anchor.ts），这里照 KaTeX 的排列顺序拼出同样的字，两端才能互相找回。
library;

import 'package:flutter_math_fork/ast.dart';
import 'package:flutter_math_fork/tex.dart';

/// 一条公式。[ok] 为假表示解析失败，界面显示 [raw]
class TexFormula {
  const TexFormula._(this.raw, this.display, this.pieces, {required this.ok});
  final String raw;
  final bool display;
  final bool ok;

  /// 算进划线文字的字，按能换行的地方切成几段；独立公式不切
  final List<String> pieces;

  String get text => pieces.join();
}

final _cache = <String, TexFormula>{};
const _cacheSize = 3000;

TexFormula parseTex(String raw, {required bool display}) {
  final key = '${display ? 1 : 0}$raw';
  final hit = _cache.remove(key);
  if (hit != null) return _cache[key] = hit;
  final f = _read(raw, display: display);
  _cache[key] = f;
  if (_cache.length > _cacheSize) _cache.remove(_cache.keys.first);
  return f;
}

TexFormula _read(String raw, {required bool display}) {
  final ast = _parse(raw, display: display);
  if (ast == null) return TexFormula._(raw, display, [raw], ok: false);
  try {
    final whole = texText(ast.greenRoot, display: display);
    if (whole.isEmpty) return TexFormula._(raw, display, const [_z], ok: true);
    if (!display && raw.length > 12) {
      final parts = [for (final p in ast.texBreak().parts) texText(p.greenRoot, display: false)];
      // 切开后的字连起来要和整条一样，不然划线的偏移会错位
      if (parts.length > 1 && parts.join() == whole && parts.every((t) => t.isNotEmpty)) {
        return TexFormula._(raw, display, parts, ok: true);
      }
    }
    return TexFormula._(raw, display, [whole], ok: true);
  } on Object {
    return TexFormula._(raw, display, [raw], ok: false);
  }
}

/// 给界面用的语法树。每个组件各拿一份：语法树的节点里带 GlobalKey，同一份不能同时画在两处。
SyntaxTree? texTree(TexFormula f, int piece) {
  if (!f.ok) return null;
  final ast = _parse(f.raw, display: f.display);
  if (ast == null || f.pieces.length == 1) return ast;
  final parts = ast.texBreak().parts;
  return piece < parts.length ? parts[piece] : null;
}

SyntaxTree? _parse(String raw, {required bool display}) {
  final base = prepareTex(raw, display: display);
  for (final attempt in [() => base, () => _repair(base)]) {
    try {
      return SyntaxTree(
        greenRoot: TexParser(attempt(), const TexParserSettings(strict: Strict.ignore)).parse(),
      );
    } on Object {
      continue;
    }
  }
  return null;
}

final _displayEnv = RegExp(r'\\(begin|end)\{(align|gather|equation|eqnarray|multline|split|gathered)\*?\}');
final _limitOps = RegExp(r'\\(det|gcd|inf|lim|max|min|Pr|sup)(?![a-zA-Z])(?=\s*[_^])');

/// 解析器不支持、但有等价写法的命令，先换掉
String prepareTex(String raw, {required bool display}) {
  var s = raw
      // 独立环境：里面的排版和 aligned 一样
      .replaceAllMapped(_displayEnv, (m) => '\\${m[1]}{aligned}')
      .replaceAllMapped(RegExp(r'\\(begin|end)\{alignat\*?\}'), (m) => '\\${m[1]}{alignedat}')
      // 反斜杠后面直接换行：就是一个空格
      .replaceAllMapped(RegExp(r'(?<!\\)((?:\\\\)*)\\\n'), (m) => '${m[1]}\\ ')
      .replaceAll(RegExp(r'\\hspace\*'), r'\hspace')
      .replaceAllMapped(
        RegExp(r'(-?[\d.]+)\s*in\}'),
        (m) => '${((double.tryParse(m[1]!) ?? 0) * 2.54).toStringAsFixed(2)}cm}',
      )
      .replaceAll(RegExp(r'\\(?:notag|nonumber)(?![a-zA-Z])'), '')
      .replaceAll(RegExp(r'\\label\{[^}]*\}'), '')
      .replaceAllMapped(RegExp(r'\\tag\*\{([^}]*)\}'), (m) => '\\qquad \\text{${m[1]}}')
      .replaceAllMapped(RegExp(r'\\tag\{([^}]*)\}'), (m) => '\\qquad \\text{(${m[1]})}')
      .replaceAll(RegExp(r'\\bigsqcap(?![a-zA-Z])'), r'\sqcap')
      .replaceAllMapped(
        RegExp(r'\\text(?:tt|rm|bf|it)?\{[^{}$]*\}'),
        (m) => m[0]!.replaceAllMapped(RegExp(r'(?<!\\)_'), (_) => r'\_'),
      );
  // 行内公式里 lim、max 的下标写在旁边，不把行撑高（和网页一样）
  if (!display && !s.contains(r'\displaystyle')) {
    s = s.replaceAllMapped(_limitOps, (m) => '${m[0]}\\nolimits');
  }
  return _breakLines(s);
}

/// 不在环境、花括号、\left…\right 里的 \\ 是换行：解析器不支持，改成左对齐的多行
String _breakLines(String s) {
  if (!s.contains(r'\\')) return s;
  final lines = <String>[];
  var depth = 0;
  var from = 0;
  for (final m in RegExp(r'\\\\(?:\[[^\]]*\])?|\\(?:begin|end|left|right)(?![a-zA-Z])|\\.|[{}]', dotAll: true).allMatches(s)) {
    final t = m[0]!;
    if (t == '{' || t == r'\begin' || t == r'\left') {
      depth++;
    } else if (t == '}' || t == r'\end' || t == r'\right') {
      depth--;
    } else if (t.startsWith(r'\\') && depth == 0) {
      lines.add(s.substring(from, m.start));
      from = m.end;
    }
  }
  if (lines.isEmpty) return s;
  lines.add(s.substring(from));
  final kept = lines.where((l) => l.trim().isNotEmpty).toList();
  if (kept.isEmpty) return s;
  if (kept.length == 1) return kept.single;
  return '\\begin{aligned}${kept.map((l) => l.contains(RegExp(r'(?<!\\)&')) ? l : '& $l').join(r'\\ ')}\\end{aligned}';
}

/// 第一遍没解析出来时再试：没有写环境的 & 和 \\，以及 \operatorname 后面直接跟着命令
String _repair(String s) {
  var t = _closeOperators(s);
  if (!t.contains(r'\begin{') && (t.contains('&') || t.contains(r'\\'))) {
    t = '\\begin{aligned}$t\\end{aligned}';
  }
  return t;
}

/// \operatorname{rank}\begin{…}：解析器把后面的东西当参数，遇到命令就报错；补一个空的 {}
String _closeOperators(String s) {
  final out = StringBuffer();
  final re = RegExp(r'\\operatorname\*?\s*(?=\{)');
  var at = 0;
  for (final m in re.allMatches(s)) {
    if (m.start < at) continue;
    var i = _group(s, m.end);
    while (true) {
      final sc = RegExp(r'\s*(?:\\(?:no)?limits\s*)?[_^]\s*').matchAsPrefix(s, i);
      if (sc == null) break;
      i = _group(s, sc.end);
    }
    out
      ..write(s.substring(at, m.start))
      ..write(m[0])
      ..write(_closeOperators(s.substring(m.end, i)))
      ..write('{}');
    at = i;
  }
  out.write(s.substring(at));
  return out.toString();
}

/// 从 [i] 开始的一个参数（{…}、一条命令或一个字）结束在哪
int _group(String s, int i) {
  if (i >= s.length) return s.length;
  if (s[i] == r'\') {
    return RegExp(r'\\(?:[a-zA-Z]+|.)', dotAll: true).matchAsPrefix(s, i)?.end ?? s.length;
  }
  if (s[i] != '{') return i + 1;
  var depth = 0;
  for (; i < s.length; i++) {
    if (s[i] == r'\') {
      i++;
    } else if (s[i] == '{') {
      depth++;
    } else if (s[i] == '}' && --depth == 0) {
      return i + 1;
    }
  }
  return s.length;
}

// ---- KaTeX 的可见文字 ----

/// KaTeX 在有下伸部分的竖排后面放一个零宽空格
const _z = '\u200b';

/// 有下伸部分的字（数学斜体里 f、y 之类，括号，逗号）
final _deep = RegExp(r'[fgjpqyQJβγζημξρςφχψϕϱϵ,;()\[\]{}|∣∥/⟨⟩⌊⌋⌈⌉∑∏∫∮⋃⋂⨁⨂⨆⊔∪∩±∓≤≥⊆⊇⋅]');

String texText(GreenNode node, {required bool display}) => _Text(display).of(node);

class _Text {
  _Text(this.display);
  bool display;

  String inStyle(GreenNode? n, {bool display = false}) => n == null ? '' : _Text(display).of(n);

  static const _accents = {
    '\u005e': '^',
    '\u0302': '^',
    '\u00af': 'ˉ',
    '\u0304': 'ˉ',
    '\u02c9': 'ˉ',
    '\u007e': '~',
    '\u0303': '~',
    '\u02d9': '˙',
    '\u0307': '˙',
    '\u00a8': '¨',
    '\u0308': '¨',
  };

  static const _quotes = {' ': '\u00a0', "'": '’', '`': '‘'};

  /// 放大的竖线 KaTeX 用图形画，没有文字
  static const _bars = {'|', '∣', '∥', '\u2016'};

  static const _split = {
    '-': '−',
    '*': '∗',
    '|': '∣',
    '\u2260': '\ue020=',
    '\u2209': '∈/',
  };

  String row(Iterable<GreenNode> nodes) {
    final out = StringBuffer();
    for (final n in nodes) {
      out.write(of(n));
    }
    return out.toString();
  }

  /// 一列里的几格：竖排，后面一个零宽空格
  String column(Iterable<GreenNode?> cells) => '${cells.map((c) => c == null ? '' : inStyle(c, display: display)).join()}$_z';

  String limits(GreenNode? below, String base, GreenNode? above) {
    final b = inStyle(below);
    return '$b$base${inStyle(above)}${below != null || _deep.hasMatch(base) ? _z : ''}';
  }

  String scripts(String base, GreenNode? sub, GreenNode? sup) =>
      '$base${inStyle(sub)}${inStyle(sup)}${sub != null ? _z : ''}';

  String of(GreenNode n) {
    switch (n) {
      case SymbolNode():
        if (n.mode == Mode.text) return _quotes[n.symbol] ?? n.symbol;
        if ((n.overrideFont?.fontFamily ?? '').startsWith('Size') && _bars.contains(n.symbol)) return _z;
        return _split[n.symbol] ?? (n.symbol == ' ' ? '\u00a0' : n.symbol);
      case SpaceNode():
        return '';
      case FunctionNode():
        return _function(n.functionName) + of(n.argument);
      case NaryOperatorNode():
        final integral = RegExp('[\u222b-\u2230]').hasMatch(n.operator);
        final lim = n.limits ?? (display && !integral);
        final op = n.lowerLimit == null && n.upperLimit == null
            ? n.operator
            : lim
            ? '${inStyle(n.lowerLimit)}${n.operator}${inStyle(n.upperLimit)}$_z'
            : scripts(n.operator, n.lowerLimit, n.upperLimit);
        return op + of(n.naryand);
      case FracNode():
        return '${inStyle(n.denominator)}${inStyle(n.numerator)}$_z';
      case SqrtNode():
        return '${inStyle(n.index)}${of(n.base)}$_z';
      case AccentNode():
        final base = of(n.base);
        final deep = _deep.hasMatch(base) || base.contains(_z);
        if (n.label == '\u23de') return '$base$_z';
        final mark = n.isStretchy ? '' : _accents[n.label] ?? '';
        return '$base$mark${deep ? _z : ''}';
      case AccentUnderNode():
        return '${of(n.base)}$_z';
      case UnderNode():
        return limits(n.below as GreenNode, of(n.base), null);
      case OverNode():
        final inner = n.base.children;
        final under = inner.length == 1 && inner.first is UnderNode ? inner.first as UnderNode : null;
        if (under != null) return limits(under.below, of(under.base), n.above);
        final base = of(n.base);
        return '$base${inStyle(n.above)}${_deep.hasMatch(base) || base.contains(_z) ? _z : ''}';
      case MultiscriptsNode():
        return scripts(of(n.base), n.sub, n.sup);
      case MatrixNode():
        final cols = [
          for (var c = 0; c < n.cols; c++) column([for (var r = 0; r < n.rows; r++) n.body[r][c]]),
        ].join();
        final lines = n.hLines.any((l) => l != MatrixSeparatorStyle.none);
        return lines ? '$cols$_z' : cols;
      case EquationArrayNode():
        return _aligned(n);
      case LeftRightNode():
        final parts = n.body.map(of).toList();
        final rows = _rows(n);
        final tall = rows > 1 || parts.any((p) => p.contains(_z));
        String delim(String? d) {
          if (d == null) return '';
          if (_bars.contains(d)) return tall ? _z : (d == '|' ? '∣' : '∥');
          if (d == '{' && rows > 2) return '⎩⎨⎧$_z';
          if (d == '}' && rows > 2) return '⎭⎬⎫$_z';
          return rows > 2 ? _z : d;
        }
        final out = StringBuffer(delim(n.leftDelim));
        for (var i = 0; i < parts.length; i++) {
          out.write(parts[i]);
          if (i < n.middle.length) out.write(delim(n.middle[i]));
        }
        out.write(delim(n.rightDelim));
        return out.toString();
      case EnclosureNode():
        final base = of(n.base);
        return n.hasBorder || _deep.hasMatch(base) ? '$base$_z' : base;
      case PhantomNode():
        return of(n.phantomChild);
      case RaiseBoxNode():
        return '${of(n.body)}$_z';
      case StretchyOpNode():
        return '${inStyle(n.below)}${inStyle(n.above)}$_z';
      case StyleNode():
        final style = n.optionsDiff.style;
        if (style == null) return row(n.children);
        return _Text(style == MathStyle.display).row(n.children);
      case EquationRowNode():
        return row(n.children);
      default:
        return row(n.children.whereType<GreenNode>());
    }
  }

  /// 函数名。行内和分数里，lim、max 的下标排在旁边（先名字、后下标），独立公式里排在下面
  String _function(EquationRowNode name) {
    final kid = name.children.length == 1 ? name.children.first : null;
    if (display || (kid is! UnderNode && kid is! OverNode)) return of(name);
    final over = kid is OverNode ? kid : null;
    final base = over?.base ?? name;
    final under = base.children.length == 1 && base.children.first is UnderNode ? base.children.first as UnderNode : null;
    return scripts(of(under?.base ?? base), under?.below, over?.above);
  }

  int _rows(LeftRightNode n) {
    var rows = 1;
    for (final b in n.body) {
      for (final c in b.flattenedChildList) {
        if (c is MatrixNode && c.rows > rows) rows = c.rows;
        if (c is EquationArrayNode && c.body.length > rows) rows = c.body.length;
      }
    }
    return rows;
  }

  /// aligned：和 KaTeX 一样一列一列地读
  String _aligned(EquationArrayNode n) {
    final cols = <List<String>>[];
    for (final line in n.body) {
      var col = 0;
      final buf = StringBuffer();
      void put() {
        while (cols.length <= col) {
          cols.add([]);
        }
        cols[col].add(buf.toString());
        buf.clear();
        col++;
      }

      final kids = line.children;
      for (final c in kids) {
        if (c is SpaceNode && c.alignerOrSpacer) {
          put();
        } else {
          buf.write(inStyle(c, display: true));
        }
      }
      if (buf.isNotEmpty) put();
    }
    return cols.where((c) => c.any((x) => x.isNotEmpty)).map((c) => '${c.join()}$_z').join();
  }
}
