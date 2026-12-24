/// Markdown 里的数学公式：哪些字算公式，规则和网页 src/client/markdown.ts 的 mathExtensions 一致。
///
/// - 行内 `\(…\)`、`$…$`；独立 `\[…\]`、`$$…$$`（独占成段，或夹在一行里）；
/// - `$…$` 用 Pandoc 的规则：开头的 `$` 后面不是空白，结尾的 `$` 前面不是空白、后面不是数字，
///   所以「$15」「$ ls」不算公式；代码里的不算。
library;

import 'package:markdown/markdown.dart' as md;

/// 公式节点的标签：没有子节点，所以不进标题锚点（网页的占位 span 也不进）
const kMathTag = 'math';

md.Element _math(String tex, {required bool display}) => md.Element.empty(kMathTag)
  ..attributes['tex'] = tex.trim()
  ..attributes['display'] = display ? '1' : '';

final _blockRe = RegExp(r'^ {0,3}(?:\$\$([\s\S]+?)\$\$|\\\[([\s\S]+?)\\\])[ \t]*(?:\n|$)');
final _blockStart = RegExp(r'^ {0,3}(?:\$\$|\\\[)');

/// 独占成段的公式（可以跨行）
class BlockMathSyntax extends md.BlockSyntax {
  const BlockMathSyntax();

  @override
  RegExp get pattern => _blockStart;

  static Match? _match(md.BlockParser parser) {
    if (!_blockStart.hasMatch(parser.current.content)) return null;
    final buf = StringBuffer(parser.current.content);
    for (var i = 1; ; i++) {
      final next = parser.peek(i);
      if (next == null) break;
      buf
        ..write('\n')
        ..write(next.content);
    }
    return _blockRe.firstMatch(buf.toString());
  }

  @override
  bool canParse(md.BlockParser parser) => _match(parser) != null;

  @override
  md.Node? parse(md.BlockParser parser) {
    final m = _match(parser)!;
    final raw = m[0]!;
    var lines = '\n'.allMatches(raw).length;
    if (!raw.endsWith('\n')) lines++;
    for (var i = 0; i < lines && !parser.isDone; i++) {
      parser.advance();
    }
    return _math(m[1] ?? m[2]!, display: true);
  }
}

class _InlineMath extends md.InlineSyntax {
  _InlineMath(super.pattern, {required int start, required this.display}) : super(startCharacter: start);
  final bool display;

  @override
  bool onMatch(md.InlineParser parser, Match match) {
    parser.addNode(_math(match[1]!, display: display));
    return true;
  }
}

final _cjk = RegExp(r'[\u3000-\u303f\u3400-\u9fff\uff00-\uffef“”‘’]');

/// 中文里的 **加粗**：CommonMark 规定 ** 两边是标点、外侧紧挨汉字时不算强调，中文资料里很常见。
/// 成对的 ** 里面或紧挨着有中文时一律当加粗（同 markdown.ts 的 cjkStrong）；代码由别的规则先认走。
class _CjkStrong extends md.InlineSyntax {
  _CjkStrong() : super(r'\*\*(?![\s*])((?:\$(?=\S)[^$\n]*?\S\$(?!\d)|[^*\n])+?)(?<!\s)\*\*(?!\*)', startCharacter: 0x2A);

  @override
  bool tryMatch(md.InlineParser parser, [int? startMatchPos]) {
    final at = startMatchPos ?? parser.pos;
    final src = parser.source;
    final m = pattern.matchAsPrefix(src, at);
    if (m == null) return false;
    final before = at > 0 ? src[at - 1] : '';
    if (before == '*' || before == r'\') return false;
    final after = m.end < src.length ? src[m.end] : '';
    if (!_cjk.hasMatch('$before${m[0]}$after')) return false;
    return super.tryMatch(parser, startMatchPos);
  }

  @override
  bool onMatch(md.InlineParser parser, Match match) {
    parser.addNode(md.Element('strong', parser.document.parseInline(match[1]!)));
    return true;
  }
}

/// 行内 HTML 标签的节点：没有文字，画的时候按它换样式，不会露出标签
const kHtmlTag = 'html-tag';

class _HtmlTag extends md.InlineSyntax {
  _HtmlTag()
    : super(
        r'<(/?)(i|em|b|strong|sub|sup|del|s|strike|u|ins|code|kbd|span|small|mark|big|cite|q|abbr)(?:\s[^>]*)?>',
        startCharacter: 0x3C,
        caseSensitive: false,
      );

  @override
  bool onMatch(md.InlineParser parser, Match match) {
    parser.addNode(
      md.Element.empty(kHtmlTag)
        ..attributes['name'] = match[2]!.toLowerCase()
        ..attributes['close'] = match[1]!,
    );
    return true;
  }
}

const _dollar = 0x24;
const _backslash = 0x5C;

List<md.InlineSyntax> _inlineSyntaxes() => [
  _InlineMath(r'\$\$([^$]+?)\$\$', start: _dollar, display: true),
  _InlineMath(r'\\\[([\s\S]+?)\\\]', start: _backslash, display: true),
  _InlineMath(r'\\\(([\s\S]+?)\\\)', start: _backslash, display: false),
  _InlineMath(r'\$(?=\S)([^$\n]*?\S)\$(?!\d)', start: _dollar, display: false),
  _CjkStrong(),
  _HtmlTag(),
];

// 不用默认的 HtmlBlockSyntax：它把整段 HTML 当文字原样留下，标签会露给读者
md.Document _document() => md.Document(
  extensionSet: md.ExtensionSet(
    [
      const BlockMathSyntax(),
      const md.EmptyBlockSyntax(),
      const md.FencedCodeBlockSyntax(),
      const md.TableSyntax(),
      const md.SetextHeaderSyntax(),
      const md.HeaderSyntax(),
      const md.CodeBlockSyntax(),
      const md.BlockquoteSyntax(),
      const md.HorizontalRuleSyntax(),
      const md.UnorderedListWithCheckboxSyntax(),
      const md.OrderedListWithCheckboxSyntax(),
      const md.LinkReferenceDefinitionSyntax(),
      const md.ParagraphSyntax(),
    ],
    [..._inlineSyntaxes(), ...md.ExtensionSet.gitHubFlavored.inlineSyntaxes.where((s) => s is! md.InlineHtmlSyntax)],
  ),
  encodeHtml: false,
  withDefaultBlockSyntaxes: false,
);

/// 解析一篇 Markdown（带公式）。[prepare] 在解析前处理原文（去掉 HTML 标签之类），
/// 代码和公式先换成占位符，不会被它改到。
List<md.Node> parseMarkdown(String source, {String Function(String)? prepare}) {
  final src = source.replaceAll('\r\n', '\n');
  final text = prepare == null ? src : _protect(src, prepare);
  return _document().parseLines(text.split('\n'));
}

/// 行内的一小段（选项、短提示），不成段
List<md.Node> parseInlineMarkdown(String source) => _document().parseInline(source);

// 围栏代码、行内代码、各种公式：这些片段里的 < > 不是 HTML
final _verbatim = RegExp(
  r'^( {0,3})(`{3,}|~{3,})[^\n]*\n[\s\S]*?(?:^ {0,3}\2[`~]*[ \t]*$|(?![\s\S]))'
  r'|(?<!`)(`+)(?!`)[\s\S]*?(?<!`)\3(?!`)'
  r'|\$\$[^$]+?\$\$|\\\[[\s\S]+?\\\]|\\\([\s\S]+?\\\)|\$(?=\S)[^$\n]*?\S\$(?!\d)',
  multiLine: true,
);
final _holder = RegExp('\uE000(\\d+)\uE001');

String _protect(String src, String Function(String) prepare) {
  final kept = <String>[];
  final held = src.replaceAllMapped(_verbatim, (m) {
    kept.add(m[0]!);
    return '\uE000${kept.length - 1}\uE001';
  });
  return prepare(held).replaceAllMapped(_holder, (m) => kept[int.parse(m[1]!)]);
}
