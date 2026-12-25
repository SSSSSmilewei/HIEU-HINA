part of 'markdown_view.dart';

/// 选项、短提示这类行内的 Markdown（公式、行内代码、加粗），不成段
class InlineMarkdown extends StatelessWidget {
  const InlineMarkdown(this.source, {super.key, required this.style});
  final String source;
  final TextStyle style;

  @override
  Widget build(BuildContext context) {
    final r = _Renderer(Hx.of(context), (_) {});
    return Text.rich(TextSpan(children: r.inline(parseInlineMarkdown(source), style)));
  }
}

/// 块内的一小段划线
class _Seg {
  const _Seg(this.start, this.end, this.pin);
  final int start;
  final int end;
  final Pin pin;
}

class _Renderer {
  _Renderer(this.h, this.onLink, {this.onMark, this.en = false, this.tight = false});
  final Hx h;

  /// 对照里的英文栏：字小一点、颜色浅一点，左边一条细线
  final bool en;

  /// 紧跟在英文标题下面的中文标题：上面不再留空
  final bool tight;
  double get gap => en ? 6 : 12;

  /// 英文栏的外框
  Widget lane(Widget w) => !en
      ? w
      : Container(
          padding: const EdgeInsets.only(left: 10),
          decoration: BoxDecoration(border: Border(left: BorderSide(color: h.lineStrong, width: 2))),
          child: w,
        );
  final void Function(String) onLink;
  final void Function(List<Pin>)? onMark;

  // ---- 一块内容的文字记录（给划线用）----
  // 每画一段文字就记下它的纯文字，按画的先后连起来就是整块的文字，划线按这个下标切。
  final _plain = StringBuffer();
  final List<TextSpanRange> _maths = [];
  List<_Seg> _segs = const [];

  /// 刚画完的那一块的文字（和选区偏移用同一套下标），以及里面每条公式占的位置
  String lastText = '';
  List<TextSpanRange> lastMath = const [];

  /// 画一块，顺便记下它的文字；[segs] 是要画上去的划线
  Widget? measure(Widget? Function() make, {List<_Seg> segs = const []}) {
    _plain.clear();
    _maths.clear();
    _segs = segs;
    final w = make();
    _segs = const [];
    lastText = _plain.toString();
    lastMath = List.of(_maths);
    return w;
  }

  /// 一段富文本：记下纯文字和公式的位置；有划线时切进去
  Widget rich(List<InlineSpan> spans) {
    final from = _plain.length;
    var at = from;
    for (final sp in spans) {
      if (sp is MathSpan) {
        final end = at + sp.plain.length;
        // 一条长公式切成了几段：后面几段没有原文，并进前一段
        if (sp.box.raw.isEmpty && _maths.isNotEmpty && _maths.last.end == at) {
          _maths.last = (start: _maths.last.start, end: end);
        } else {
          _maths.add((start: at, end: end));
        }
        at = end;
      } else {
        at += sp.toPlainText(includePlaceholders: false).length;
      }
    }
    _plain.write(TextSpan(children: spans).toPlainText(includePlaceholders: false));
    return Text.rich(TextSpan(children: _segs.isEmpty ? spans : _applySegs(spans, _segs, from)));
  }

  /// 独占一行的公式
  Widget displayMath(md.Element e) {
    final f = parseTex(e.attributes['tex'] ?? '', display: true);
    if (!f.ok) {
      return Container(
        decoration: BoxDecoration(color: h.well, borderRadius: BorderRadius.circular(10)),
        child: SingleChildScrollView(
          scrollDirection: Axis.horizontal,
          padding: const EdgeInsets.all(12),
          child: rich([_rawTex(f, _body)]),
        ),
      );
    }
    final from = _plain.length;
    final to = from + f.text.length;
    _plain.write(f.text);
    _maths.add((start: from, end: to));
    final over = [for (final g in _segs) if (g.start < to && g.end > from) g.pin];
    return DisplayMath(
      formula: f,
      style: _body,
      mark: over.isEmpty ? null : _markStyle(over),
      onMark: over.isEmpty ? null : () => onMark?.call(_ranked(over)),
    );
  }

  /// 解析不了的公式：原样显示 LaTeX
  TextSpan _rawTex(TexFormula f, TextStyle style) => TextSpan(
    text: f.raw,
    style: style.copyWith(fontFamily: h.mono, fontFamilyFallback: _mono, fontSize: (style.fontSize ?? 15) * 0.9),
  );

  /// 把划线切进文字：每个交界处断开，覆盖到的小段换上划线样式、点一下弹菜单。
  /// [from] 是这段文字在整块里的起点。
  List<InlineSpan> _applySegs(List<InlineSpan> spans, List<_Seg> segs, int from) {
    final cuts = <int>{for (final g in segs) ...[g.start, g.end]}.toList()..sort();
    final out = <InlineSpan>[];
    var at = from;
    for (final sp in spans) {
      if (sp is MathSpan) {
        final a = at;
        final b = at + sp.plain.length;
        at = b;
        final over = [for (final g in segs) if (g.start < b && g.end > a) g.pin];
        out.add(over.isEmpty ? sp : sp.marked(_markStyle(over), () => onMark?.call(_ranked(over))));
        continue;
      }
      if (sp is! TextSpan || sp.text == null || sp.text!.isEmpty) {
        out.add(sp);
        continue;
      }
      final text = sp.text!;
      final start = at;
      final to = at + text.length;
      at = to;
      final points = [start, ...cuts.where((c) => c > start && c < to), to];
      for (var i = 0; i + 1 < points.length; i++) {
        final a = points[i];
        final b = points[i + 1];
        final over = segs.where((g) => g.start <= a && g.end >= b).map((g) => g.pin).toList();
        final piece = text.substring(a - start, b - start);
        if (over.isEmpty) {
          out.add(TextSpan(text: piece, style: sp.style, recognizer: sp.recognizer));
          continue;
        }
        out.add(
          TextSpan(
            text: piece,
            style: (sp.style ?? const TextStyle()).merge(_markStyle(over)),
            recognizer: sp.recognizer ?? (TapGestureRecognizer()..onTap = () => onMark?.call(_ranked(over))),
          ),
        );
      }
    }
    return out;
  }

  /// 同一处有好几颗钉子时的先后：自己的划线和想法、讨论、别人的想法
  static List<Pin> _ranked(List<Pin> pins) {
    int rank(Pin p) => p.mine && p.isNote ? 0 : (!p.isNote ? 1 : 2);
    return [...pins]..sort((a, b) => rank(a) - rank(b));
  }

  /// 划线的样子：自己的划线按颜色和样式；讨论是蓝色点线；别人公开的想法是灰色虚线
  TextStyle _markStyle(List<Pin> over) {
    final mine = over.where((p) => p.mine && p.color != null).firstOrNull;
    final talk = over.where((p) => !p.isNote).firstOrNull;
    final other = over.where((p) => p.isNote && !(p.mine && p.color != null)).firstOrNull;
    Color? bg;
    TextDecoration? deco;
    TextDecorationStyle? decoStyle;
    Color? decoColor;
    double? thick;
    final style = mine?.style ?? 'marker';
    if (mine != null) {
      final c = hlColor(mine.color, dark: h.dark);
      if (style == 'marker') {
        bg = c.withValues(alpha: hlAlpha(h.dark));
      } else {
        deco = TextDecoration.underline;
        decoStyle = style == 'wavy' ? TextDecorationStyle.wavy : TextDecorationStyle.solid;
        decoColor = c;
        thick = 1.8;
      }
    }
    if (deco == null && talk != null) {
      deco = TextDecoration.underline;
      decoStyle = TextDecorationStyle.dotted;
      decoColor = kPinBlue;
      thick = 2;
    } else if (deco == null && other != null) {
      deco = TextDecoration.underline;
      decoStyle = TextDecorationStyle.dashed;
      decoColor = h.sub;
      thick = 1.4;
    }
    return TextStyle(
      backgroundColor: bg,
      decoration: deco,
      decorationStyle: decoStyle,
      decorationColor: decoColor,
      decorationThickness: thick,
    );
  }

  TextStyle get _body => en
      ? TextStyle(fontSize: 14.5, height: 1.65, color: h.sub)
      : TextStyle(fontSize: 15.5, height: 1.75, color: h.ink);
  static const _mono = ['Sarasa Mono SC', 'monospace']; // 导入的代码字体缺字时的后备

  List<Widget> blocks(List<md.Node> nodes, {int depth = 0}) {
    final out = <Widget>[];
    for (final n in nodes) {
      final w = block(n, depth: depth);
      if (w != null) out.add(w);
    }
    return out;
  }

  Widget? block(md.Node n, {int depth = 0}) {
    if (n is md.Text) {
      final t = n.text.trim();
      if (t.isEmpty) return null;
      return _gap(rich([TextSpan(text: t, style: _body)]));
    }
    if (n is! md.Element) return null;
    switch (n.tag) {
      case 'h1':
      case 'h2':
      case 'h3':
      case 'h4':
      case 'h5':
      case 'h6':
        final size = const {
          'h1': 24.0,
          'h2': 20.0,
          'h3': 17.5,
          'h4': 16.0,
          'h5': 15.0,
          'h6': 15.0,
        }[n.tag]!;
        return Padding(
          padding: EdgeInsets.only(
            top: tight ? 2 : (n.tag == 'h1' || n.tag == 'h2' ? 22 : 16),
            bottom: en ? 0 : 8,
          ),
          child: rich(
            inline(
              n.children ?? const [],
              TextStyle(
                fontSize: en ? 14 : size,
                height: 1.4,
                fontWeight: en ? FontWeight.w600 : FontWeight.w700,
                color: en ? h.sub : h.ink,
              ),
            ),
          ),
        );
      case 'p':
        return paragraph(n);
      case kMathTag:
        return _gap(displayMath(n));
      case 'ul':
      case 'ol':
        return _gap(list(n, ordered: n.tag == 'ol', depth: depth));
      case 'pre':
        final code =
            n.children?.isNotEmpty == true && n.children!.first is md.Element
            ? (n.children!.first as md.Element).textContent
            : n.textContent;
        return _gap(
          Container(
            decoration: BoxDecoration(
              color: h.well,
              borderRadius: BorderRadius.circular(10),
              border: Border.all(color: h.line),
            ),
            child: SingleChildScrollView(
              scrollDirection: Axis.horizontal,
              padding: const EdgeInsets.all(12),
              child: rich([
                TextSpan(
                  text: code.replaceAll(RegExp(r'\n$'), ''),
                  style: TextStyle(
                    fontSize: 13,
                    height: 1.55,
                    color: h.ink,
                    fontFamily: h.mono,
                    fontFamilyFallback: _mono,
                  ),
                ),
              ]),
            ),
          ),
        );
      case 'blockquote':
        return _gap(
          Container(
            padding: const EdgeInsets.fromLTRB(12, 8, 12, 0),
            decoration: BoxDecoration(
              color: h.well,
              border: Border(left: BorderSide(color: h.accent, width: 3)),
            ),
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.stretch,
              children: blocks(n.children ?? const [], depth: depth),
            ),
          ),
        );
      case 'hr':
        return Padding(
          padding: const EdgeInsets.symmetric(vertical: 16),
          child: Container(height: 1, color: h.line),
        );
      case 'table':
        return _gap(table(n));
      case 'img':
        return _gap(image(n));
      default:
        final kids = blocks(n.children ?? const [], depth: depth);
        if (kids.isEmpty) return null;
        return Column(
          crossAxisAlignment: CrossAxisAlignment.stretch,
          children: kids,
        );
    }
  }

  Widget _gap(Widget w) =>
      Padding(padding: EdgeInsets.only(bottom: gap), child: w);

  static bool _isDisplay(md.Node n) => n is md.Element && n.tag == kMathTag && n.attributes['display'] == '1';

  /// 段落：里面的图片和独立公式单独成块，其余合成一段富文本
  Widget? paragraph(md.Element p) {
    final parts = <Widget>[];
    var run = <md.Node>[];
    void flush() {
      if (run.isEmpty) return;
      final spans = inline(run, _body);
      if (spans.isNotEmpty) parts.add(rich(spans));
      run = [];
    }

    for (final c in p.children ?? const <md.Node>[]) {
      if (c is md.Element && c.tag == 'img') {
        flush();
        parts.add(image(c));
      } else if (_isDisplay(c)) {
        flush();
        parts.add(displayMath(c as md.Element));
      } else {
        run.add(c);
      }
    }
    flush();
    if (parts.isEmpty) return null;
    return _gap(
      parts.length == 1
          ? parts.first
          : Column(
              crossAxisAlignment: CrossAxisAlignment.stretch,
              children: parts,
            ),
    );
  }

  Widget image(md.Element e) {
    // 课程配图用站内路径（/learn/<课>/img/…），补上服务器地址
    final raw = e.attributes['src'] ?? '';
    final src = raw.startsWith('/') && !raw.startsWith('//') ? '$kBaseUrl$raw' : raw;
    return ClipRRect(
      borderRadius: BorderRadius.circular(8),
      child: Image.network(
        src,
        cacheWidth: _screenPx(),
        fit: BoxFit.contain,
        errorBuilder: (_, _, _) => Text(
          '[图片：${e.attributes['alt'] ?? ''}]',
          style: TextStyle(fontSize: 13, color: h.sub),
        ),
      ),
    );
  }

  Widget list(md.Element e, {required bool ordered, required int depth}) {
    final items = (e.children ?? const <md.Node>[])
        .whereType<md.Element>()
        .where((x) => x.tag == 'li')
        .toList();
    final start = int.tryParse(e.attributes['start'] ?? '') ?? 1;
    return Column(
      crossAxisAlignment: CrossAxisAlignment.stretch,
      children: [
        for (var i = 0; i < items.length; i++)
          Padding(
            padding: const EdgeInsets.only(bottom: 4),
            child: Row(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                SizedBox(
                  width: ordered ? 26 : 18,
                  // 项目符号不算正文：选不中，也不进划线的文字
                  child: SelectionContainer.disabled(
                    child: Text(
                      ordered ? '${start + i}.' : (depth.isEven ? '•' : '◦'),
                      style: _body.copyWith(color: h.sub),
                    ),
                  ),
                ),
                Expanded(child: listItem(items[i], depth)),
              ],
            ),
          ),
      ],
    );
  }

  Widget listItem(md.Element li, int depth) {
    final kids = li.children ?? const <md.Node>[];
    final hasBlock = kids.any(
      (k) =>
          k is md.Element &&
          (_isDisplay(k) || const {'p', 'ul', 'ol', 'pre', 'blockquote', 'table', 'img'}.contains(k.tag)),
    );
    if (!hasBlock) return rich(inline(kids, _body));
    final out = <Widget>[];
    var run = <md.Node>[];
    void flush() {
      final spans = inline(run, _body);
      if (spans.isNotEmpty) out.add(rich(spans));
      run = [];
    }

    for (final k in kids) {
      if (k is md.Element &&
          (_isDisplay(k) ||
              const {'p', 'ul', 'ol', 'pre', 'blockquote', 'table', 'img'}.contains(k.tag))) {
        flush();
        final w = k.tag == 'p' ? paragraph(k) : block(k, depth: depth + 1);
        if (w != null) out.add(w);
      } else {
        run.add(k);
      }
    }
    flush();
    return Column(
      crossAxisAlignment: CrossAxisAlignment.stretch,
      children: out,
    );
  }

  Widget table(md.Element t) {
    final rows = <List<md.Element>>[];
    void walk(md.Node n) {
      if (n is! md.Element) return;
      if (n.tag == 'tr') {
        rows.add(
          (n.children ?? const <md.Node>[]).whereType<md.Element>().toList(),
        );
      } else {
        for (final c in n.children ?? const <md.Node>[]) {
          walk(c);
        }
      }
    }

    walk(t);
    if (rows.isEmpty) return const SizedBox.shrink();
    final width = rows.map((r) => r.length).reduce((a, b) => a > b ? a : b);
    return SingleChildScrollView(
      scrollDirection: Axis.horizontal,
      child: Table(
        defaultColumnWidth: const IntrinsicColumnWidth(),
        border: TableBorder.all(color: h.line),
        children: [
          for (var i = 0; i < rows.length; i++)
            TableRow(
              decoration: i == 0 ? BoxDecoration(color: h.well) : null,
              children: [
                for (var j = 0; j < width; j++)
                  Padding(
                    padding: const EdgeInsets.symmetric(
                      horizontal: 10,
                      vertical: 6,
                    ),
                    child: ConstrainedBox(
                      constraints: const BoxConstraints(maxWidth: 260),
                      child: j < rows[i].length
                          ? rich(
                              inline(
                                rows[i][j].children ?? const [],
                                TextStyle(
                                  fontSize: 13.5,
                                  height: 1.5,
                                  color: h.ink,
                                  fontWeight: i == 0
                                      ? FontWeight.w600
                                      : FontWeight.w400,
                                ),
                              ),
                            )
                          : const SizedBox.shrink(),
                    ),
                  ),
              ],
            ),
        ],
      ),
    );
  }

  List<InlineSpan> inline(List<md.Node> nodes, TextStyle style) {
    final base = style;
    final out = <InlineSpan>[];
    final open = <String>[]; // 还没关上的行内 HTML 标签
    for (var i = 0; i < nodes.length; i++) {
      final n = nodes[i];
      if (n is md.Text) {
        if (n.text.isNotEmpty) out.add(TextSpan(text: _unescape(n.text), style: style));
        continue;
      }
      if (n is! md.Element) continue;
      if (n.tag == kHtmlTag) {
        final name = n.attributes['name']!;
        if (n.attributes['close'] == '/') {
          final at = open.lastIndexOf(name);
          if (at >= 0) open.removeAt(at);
        } else if (name == 'sup' || name == 'sub') {
          // 上标、下标整个取出来排
          final end = nodes.indexWhere(
            (x) => x is md.Element && x.tag == kHtmlTag && x.attributes['close'] == '/' && x.attributes['name'] == name,
            i,
          );
          if (end < 0) continue;
          final text = _unescape(nodes.sublist(i + 1, end).map((x) => x.textContent).join());
          if (text.isNotEmpty) out.add(scriptSpan(text, style, up: name == 'sup'));
          i = end;
          continue;
        } else {
          open.add(name);
        }
        style = open.fold(base, _tagStyle);
        continue;
      }
      if (n.tag == kMathTag) {
        final f = parseTex(n.attributes['tex'] ?? '', display: n.attributes['display'] == '1');
        out.addAll(inlineMath(f, style) ?? [_rawTex(f, style)]);
        continue;
      }
      final kids = n.children ?? const <md.Node>[];
      switch (n.tag) {
        case 'strong':
          out.addAll(inline(kids, style.copyWith(fontWeight: FontWeight.w700)));
        case 'em':
          out.addAll(inline(kids, style.copyWith(fontStyle: FontStyle.italic)));
        case 'del':
          out.addAll(
            inline(
              kids,
              style.copyWith(decoration: TextDecoration.lineThrough),
            ),
          );
        case 'code':
          out.add(
            TextSpan(
              text: _unescape(n.textContent),
              style: _codeStyle(style),
            ),
          );
        case 'br':
          out.add(TextSpan(text: '\n', style: style));
        case 'a':
          final href = n.attributes['href'] ?? '';
          out.addAll(
            inline(
              kids,
              style.copyWith(
                color: h.accentText,
                decoration: TextDecoration.underline,
                decorationColor: h.accentText.withValues(alpha: 0.4),
              ),
            ).map((s) {
              if (s is MathSpan) return s.tappable(() => onLink(href));
              if (s is TextSpan) {
                return TextSpan(
                  text: s.text,
                  style: s.style,
                  children: s.children,
                  recognizer: TapGestureRecognizer()
                    ..onTap = () => onLink(href),
                );
              }
              return s;
            }),
          );
        case 'img':
          out.add(
            TextSpan(
              text: '[${n.attributes['alt'] ?? '图片'}]',
              style: style.copyWith(color: h.sub),
            ),
          );
        default:
          out.addAll(inline(kids, style));
      }
    }
    return out;
  }

  TextStyle _tagStyle(TextStyle s, String tag) => switch (tag) {
    'b' || 'strong' => s.copyWith(fontWeight: FontWeight.w700),
    'i' || 'em' || 'cite' => s.copyWith(fontStyle: FontStyle.italic),
    'del' || 's' || 'strike' => s.copyWith(decoration: TextDecoration.lineThrough),
    'u' || 'ins' => s.copyWith(decoration: TextDecoration.underline),
    'code' || 'kbd' => _codeStyle(s),
    'mark' => s.copyWith(backgroundColor: h.tint),
    'small' => s.copyWith(fontSize: (s.fontSize ?? 15) * 0.86),
    _ => s,
  };

  TextStyle _codeStyle(TextStyle s) => s.copyWith(
    fontFamily: h.mono,
    fontFamilyFallback: _mono,
    fontSize: (s.fontSize ?? 15) * 0.9,
    backgroundColor: h.well,
  );

  static String _unescape(String s) => s
      .replaceAll('&nbsp;', '\u00a0')
      .replaceAll('&lt;', '<')
      .replaceAll('&gt;', '>')
      .replaceAll('&quot;', '"')
      .replaceAll('&#39;', "'")
      .replaceAll('&amp;', '&');
}
