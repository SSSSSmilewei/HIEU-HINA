import 'package:flutter/gestures.dart';
import 'package:flutter/widgets.dart';
import 'package:markdown/markdown.dart' as md;

import '../app/tokens.dart';
import '../core/bilingual.dart';
import '../core/footnotes.dart';
import '../core/md_math.dart';
import '../core/md_prepare.dart';
import '../core/tex.dart';
import '../data/api_client.dart' show kBaseUrl;
import '../data/pins.dart';
import '../features/pins/anchor.dart';
import '../features/pins/reader_selection.dart';
import '../features/pins/reader_ui.dart';
import 'math_view.dart';

export '../features/pins/reader_selection.dart'
    show PinAnchor, ReaderAct, ReaderSelection, ReaderSelectionController, ReaderRegion;

part 'md_renderer.dart';

/// 讲义上的划线与讨论：选中文字弹工具条，已有的划线画在文字上，点一下弹菜单；
/// 旧的点状钉子仍在段落右侧显示蓝点。
class PinLayer {
  const PinLayer({
    required this.pins,
    required this.onOpen,
    required this.onSelect,
    required this.onMark,
    this.focusPin,
    this.focusKey,
    this.glow = false,
    this.onResolved,
    this.selection,
  });
  final List<Pin> pins;

  /// 整页共用的选区（跨段选择）：页面把它用 [ReaderRegion] 包在列表外面；不传就不能选字
  final ReaderSelectionController? selection;

  /// 从「我的笔记」跳来时要定位的钉子 id：包含它的那一块挂上 [focusKey]（页面据此滚过去），
  /// [glow] 为真时这一块短暂高亮
  final String? focusPin;
  final GlobalKey? focusKey;
  final bool glow;

  /// 排版后报告：当前讲义里找不到原文的区间钉子 id（页面底部的列表据此提示）
  final void Function(Set<String> unresolved)? onResolved;

  /// 点旧的点状钉子的蓝点
  final void Function(Pin pin) onOpen;

  /// 工具条上的动作；划线时带颜色和样式
  final void Function(
    ReaderSelection sel,
    ReaderAct act, {
    String? color,
    String? style,
  })
  onSelect;

  /// 点在已有的划线（或讨论、别人的想法）上：这一处的钉子，按先后排好
  final void Function(List<Pin> pins) onMark;
}

/// 标题锚点：保留中文，去掉标点（与 src/client/markdown.ts 的 headingId 一致）
String headingId(String text) {
  final id = text
      .toLowerCase()
      .replaceAll(RegExp(r'<[^>]+>'), '')
      .replaceAll(RegExp(r'&[a-z]+;'), '')
      .replaceAll(RegExp(r'[^\p{L}\p{N}\s_-]', unicode: true), '')
      .trim()
      .replaceAll(RegExp(r'\s+'), '-');
  return id.isEmpty ? 'section' : id;
}

/// 公告正文（与网页 components/NoticeBody.tsx 一致）：单独占一行的 `![说明](https://…)` 显示成图片，
/// 其余按纯文本原样显示（保留换行，不解析 Markdown）。
final _imgLine = RegExp(r'^!\[([^\]]*)\]\((https://[^)\s]+)\)$');

/// 不含图片的纯文字（折叠预览用，对应网页的 plainBody）
String plainText(String text) => text
    .split('\n')
    .where((l) => !_imgLine.hasMatch(l.trim()))
    .join('\n')
    .trim();

class NoticeBody extends StatelessWidget {
  const NoticeBody(this.text, {super.key, this.style});
  final String text;
  final TextStyle? style;

  @override
  Widget build(BuildContext context) {
    final h = Hx.of(context);
    final parts = <Widget>[];
    var buf = <String>[];
    void flush() {
      if (buf.isNotEmpty) {
        parts.add(
          Text(
            buf.join('\n'),
            style: style ?? TextStyle(fontSize: 14, height: 1.6, color: h.ink),
          ),
        );
      }
      buf = [];
    }

    for (final line in text.split('\n')) {
      final m = _imgLine.firstMatch(line.trim());
      if (m != null) {
        flush();
        parts.add(
          Padding(
            padding: const EdgeInsets.symmetric(vertical: 6),
            child: ClipRRect(
              borderRadius: BorderRadius.circular(12),
              child: Image.network(
                m[2]!,
                cacheWidth: _screenPx(),
                fit: BoxFit.contain,
                semanticLabel: m[1],
                errorBuilder: (_, _, _) => Text(
                  '[图片：${m[1]}]',
                  style: TextStyle(fontSize: 13, color: h.sub),
                ),
              ),
            ),
          ),
        );
      } else {
        buf.add(line);
      }
    }
    flush();
    return Column(
      crossAxisAlignment: CrossAxisAlignment.stretch,
      children: parts,
    );
  }
}

/// 图片按屏幕宽度解码：原图常有两三千像素宽，整张解码既占内存又让滑动卡顿
int _screenPx() {
  final views = WidgetsBinding.instance.platformDispatcher.views;
  return views.isEmpty ? 1080 : views.first.physicalSize.width.round();
}

String _norm(String s) => s.replaceAll(RegExp(r'\s+'), ' ').trim();

/// 讲义正文：把 Markdown 画成 widgets（不用 Material）。支持标题、段落、列表、代码块、引用、表格、图片、链接。
/// 原文里的 HTML 只认 `<details>` / `<summary>`（变成加粗的小标题）和视频注释，其余标签去掉、保留文字。
class MarkdownView extends StatelessWidget {
  const MarkdownView({
    super.key,
    required this.source,
    required this.onLink,
    this.pins,
    this.rows,
  });
  final String source;

  /// 中英对照的行（[bilingual] 算出来的）；传了就按「上英下中」画，不看 [source]
  final List<BiRow>? rows;

  /// 传了就能在段落上长按钉问题，并显示已有的钉子
  final PinLayer? pins;

  /// 点链接：站内地址（/courses/…）和外部网址都交给页面处理
  final void Function(String href) onLink;

  /// 解析结果按原文缓存：讲义页每次重建（钉子加载完、标记完成）都不用重新解析整篇
  static final _parsed = <String, List<md.Node>>{};

  static List<md.Node> _parse(String source) {
    final hit = _parsed.remove(source);
    if (hit != null) return _parsed[source] = hit; // 移到最近使用
    final nodes = parseMarkdown(footnotes(source), prepare: prepareMarkdown);
    _parsed[source] = nodes;
    if (_parsed.length > 12) _parsed.remove(_parsed.keys.first);
    return nodes;
  }

  static final _aligned = <(String, String), List<BiRow>>{};
  static final _biSections = Expando<List<_Section>>();

  /// 两篇讲义对齐成对照的行（去掉各自开头的大标题）；算一次要一会儿，所以留着最近几页的结果
  static List<BiRow> bilingual(String en, String zh) {
    final hit = _aligned.remove((en, zh));
    final rows = hit ?? bilingualRows(en, zh, dropTitle: true);
    _aligned[(en, zh)] = rows;
    if (_aligned.length > 3) _aligned.remove(_aligned.keys.first);
    return rows;
  }

  /// 要画的几段：平时整篇是一段；对照时每一行的英文、中文各是一段
  List<_Section> _sections() {
    final rows = this.rows;
    if (rows == null) return [_Section(_parse(source))];
    return _biSections[rows] ??= [
      for (final r in rows) ...[
        if (r.en.isNotEmpty)
          _Section(parseMarkdown(r.en, prepare: prepareMarkdown), en: true),
        if (r.zh.isNotEmpty)
          _Section(parseMarkdown(r.zh, prepare: prepareMarkdown), tight: r.kind == BiKind.heading),
      ],
    ];
  }

  /// 一块一块的内容，给长讲义直接放进页面的列表里：列表只构建屏幕上看得到的几块，
  /// 打开长讲义和滑动都不用一次排版整篇（整篇放进一个 Column 是讲义页掉帧的主要原因）。
  /// [padding] 包在每一块外面。
  List<Widget> blocks(
    BuildContext context, {
    EdgeInsets padding = EdgeInsets.zero,
  }) {
    final layer = pins;
    final h = Hx.of(context);
    final main = _Renderer(h, onLink, onMark: layer?.onMark);
    final tight = _Renderer(h, onLink, onMark: layer?.onMark, tight: true);
    final en = _Renderer(h, onLink, onMark: layer?.onMark, en: true);
    _Renderer of(_Section x) => x.en ? en : (x.tight ? tight : main);
    final sections = _sections();
    final list = layer == null
        ? [
            for (final x in sections)
              for (final w in of(x).blocks(x.nodes)) of(x).lane(w),
          ]
        : _pinnable(of, sections, layer);
    return [for (final w in list) Padding(padding: padding, child: w)];
  }

  @override
  Widget build(BuildContext context) => Column(
    crossAxisAlignment: CrossAxisAlignment.stretch,
    children: blocks(context),
  );

  /// 按网页的规则给顶层内容块编位置，每块包一层选择区和钉子标记
  List<Widget> _pinnable(_Renderer Function(_Section) of, List<_Section> sections, PinLayer layer) {
    final specs = <_Spec>[];
    // 对照时中文栏的编号和纯中文时一样（两种模式划的线能互相对上）；英文栏另算，位置前面加 en:
    final zhLane = _Lane('', '');
    final enLane = _Lane('en:', '（英文）');

    for (final sec in sections) {
      final r = of(sec);
      final lane = sec.en ? enLane : zhLane;
      final ids = <String, int>{};

      void add(PinAnchor Function(String text) anchor, Widget? Function() make) {
        Widget? wrapped() {
          final w = make();
          return w == null ? null : r.lane(w);
        }

        final w = r.measure(wrapped);
        if (w == null) return;
        specs.add(_Spec(anchor(_norm(r.lastText)), w, r.lastText, r.lastMath, r, wrapped));
      }

      PinAnchor Function(String) para() {
        lane.n++;
        final key = '${lane.prefix}${lane.heading}/${lane.n}';
        final label = '${lane.headingText} 第 ${lane.n} 段${lane.suffix}';
        return (t) => PinAnchor(key: key, label: label, snippet: t.length > 80 ? t.substring(0, 80) : t);
      }

      for (final node in sec.nodes) {
        if (node is md.Element && RegExp(r'^h[1-6]$').hasMatch(node.tag)) {
          var id = headingId(node.textContent);
          final k = ids[id] ?? 0;
          ids[id] = k + 1;
          if (k > 0) id = '$id-$k';
          // 对照时英文标题不带 id（网页去掉了，免得和中文标题重复），按普通一段算
          if (!sec.en && int.parse(node.tag.substring(1)) <= 4) {
            add((t) {
              lane
                ..heading = id
                ..headingText = t.isEmpty ? '小标题' : (t.length > 20 ? t.substring(0, 20) : t)
                ..n = 0;
              return PinAnchor(key: id, label: lane.headingText, snippet: t);
            }, () => r.block(node));
          } else {
            add(para(), () => r.block(node));
          }
          continue;
        }
        if (node is md.Element && (node.tag == 'ul' || node.tag == 'ol')) {
          // 列表按每一条算：拆成一条一条的小列表，编号接着原来的
          final items = (node.children ?? const <md.Node>[])
              .whereType<md.Element>()
              .where((x) => x.tag == 'li')
              .toList();
          final start = int.tryParse(node.attributes['start'] ?? '') ?? 1;
          for (var i = 0; i < items.length; i++) {
            final one = md.Element(node.tag, [items[i]]);
            if (node.tag == 'ol') one.attributes['start'] = '${start + i}';
            final last = i == items.length - 1;
            add(
              para(),
              () => Padding(
                padding: EdgeInsets.only(bottom: last ? r.gap : 0),
                child: r.list(one, ordered: node.tag == 'ol', depth: 0),
              ),
            );
          }
          continue;
        }
        add(para(), () => r.block(node));
      }
    }

    // 整页文字：划线按它重新找位置（和网页一样，块与块直接连起来）
    final page = PageText(
      [for (final s in specs) (key: s.anchor.key, text: s.text)],
      maths: [for (final s in specs) s.maths],
    );

    // 区间划线 → 每块里的小段；找不到原文的不画（还在页面底部的列表里）
    final segsByBlock = <int, List<_Seg>>{};
    final unresolved = <String>{};
    var focusBlock = -1;
    for (final p in layer.pins) {
      if (!p.isRange) continue;
      final hit = resolveAnchor(
        page,
        anchorKey: p.anchorKey,
        startOff: p.startOff,
        quote: p.quote,
        prefix: p.prefix,
        suffix: p.suffix,
      );
      if (hit == null) {
        unresolved.add(p.id);
        continue;
      }
      for (final part in page.split(hit.start, hit.end)) {
        if (p.id == layer.focusPin && focusBlock < 0) focusBlock = part.block;
        (segsByBlock[part.block] ??= []).add(_Seg(part.start, part.end, p));
      }
    }
    for (final e in segsByBlock.entries) {
      final spec = specs[e.key];
      spec.widget = spec.renderer.measure(spec.make, segs: e.value) ?? spec.widget;
    }

    // 旧的点状钉子归到块上：先按位置标记，开头文字对不上时按文字重新找
    final byBlock = <int, List<Pin>>{};
    for (final p in layer.pins) {
      if (p.isRange) continue;
      var at = specs.indexWhere((b) => b.anchor.key == p.anchorKey);
      final head = _norm(p.snippet ?? '');
      final h24 = head.length > 24 ? head.substring(0, 24) : head;
      if (at >= 0 && h24.isNotEmpty) {
        final t = specs[at].anchor.snippet;
        if (!t.startsWith(h24.length > 16 ? h24.substring(0, 16) : h24)) {
          at = -1;
        }
      }
      if (at < 0 && h24.isNotEmpty) {
        at = specs.indexWhere((b) => b.anchor.snippet.contains(h24));
      }
      if (at < 0) continue; // 原文已变：只在页面底部的列表里
      (byBlock[at] ??= []).add(p);
      if (p.id == layer.focusPin) focusBlock = at;
    }
    layer.selection?.attach(page, [for (final x in specs) x.anchor], layer.onSelect);
    final report = layer.onResolved;
    if (report != null) {
      WidgetsBinding.instance.addPostFrameCallback((_) => report(unresolved));
    }

    return [
      for (var i = 0; i < specs.length; i++)
        _PinBlock(
          key: i == focusBlock ? layer.focusKey : null,
          index: i,
          focus: i == focusBlock,
          anchor: specs[i].anchor,
          text: specs[i].text,
          pins: byBlock[i] ?? const [],
          layer: layer,
          child: specs[i].widget,
        ),
    ];
  }
}

/// 要画的一段：[en] 是对照里的英文栏；[tight] 是紧跟在英文标题下面的中文标题
class _Section {
  const _Section(this.nodes, {this.en = false, this.tight = false});
  final List<md.Node> nodes;
  final bool en;
  final bool tight;
}

/// 编位置时的一栏（中文、英文各数各的）
class _Lane {
  _Lane(this.prefix, this.suffix);
  final String prefix;
  final String suffix;
  String heading = 'top';
  String headingText = '开头';
  int n = 0;
}

/// 一块内容：位置标记、画出来的 widget、纯文字（和屏幕上看到的一致）、其中的公式各占哪几个字
class _Spec {
  _Spec(this.anchor, this.widget, this.text, this.maths, this.renderer, this.make);
  final PinAnchor anchor;
  Widget widget;
  final String text;
  final List<TextSpanRange> maths;
  final _Renderer renderer;
  final Widget? Function() make;
}

/// 一块内容的外壳：往整页的选择区里登记自己的选区（跨段选择由 [ReaderSelectionController] 合成），
/// 旧的点状钉子在右侧显示蓝点。
class _PinBlock extends StatefulWidget {
  const _PinBlock({
    super.key,
    required this.index,
    required this.focus,
    required this.anchor,
    required this.text,
    required this.pins,
    required this.layer,
    required this.child,
  });

  /// 这一块在整页里是第几块（和 PageText 的块下标一致）
  final int index;

  /// 这一块是要定位的那一块（加一层可淡出的底色）
  final bool focus;
  final PinAnchor anchor;
  final String text;
  final List<Pin> pins;
  final PinLayer layer;
  final Widget child;

  @override
  State<_PinBlock> createState() => _PinBlockState();
}

class _PinBlockState extends State<_PinBlock> {
  static const _blue = Color(0xFF2563EB);
  final _notifier = SelectionListenerNotifier();

  @override
  void initState() {
    super.initState();
    widget.layer.selection?.register(widget.index, _notifier);
  }

  @override
  void didUpdateWidget(_PinBlock old) {
    super.didUpdateWidget(old);
    if (old.index != widget.index || old.layer.selection != widget.layer.selection) {
      old.layer.selection?.unregister(old.index, _notifier);
      widget.layer.selection?.register(widget.index, _notifier);
    }
  }

  @override
  void dispose() {
    widget.layer.selection?.unregister(widget.index, _notifier);
    _notifier.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    final layer = widget.layer;
    final pins = widget.pins;
    Widget body = widget.child;
    if (widget.text.isNotEmpty && layer.selection != null) {
      body = SelectionListener(selectionNotifier: _notifier, child: body);
    }
    if (widget.focus) {
      final h = Hx.of(context);
      body = AnimatedContainer(
        duration: const Duration(milliseconds: 500),
        curve: Curves.easeOut,
        decoration: BoxDecoration(
          color: layer.glow
              ? h.accent.withValues(alpha: h.dark ? 0.22 : 0.14)
              : const Color(0x00000000),
          borderRadius: BorderRadius.circular(8),
        ),
        child: body,
      );
    }
    if (pins.isEmpty) return body;
    final open = pins.where((p) => !p.resolved).length;
    return Stack(
      clipBehavior: Clip.none,
      children: [
        Padding(padding: const EdgeInsets.only(right: 22), child: body),
        Positioned(
          right: -6,
          top: 2,
          child: GestureDetector(
            behavior: HitTestBehavior.opaque,
            onTap: () => layer.onOpen(pins.first),
            child: Semantics(
              button: true,
              label: '这一段有 ${pins.length} 个钉子',
              child: Container(
                width: 26,
                height: 26,
                alignment: Alignment.center,
                decoration: BoxDecoration(
                  shape: BoxShape.circle,
                  color: open > 0 ? _blue : const Color(0xFF9CA3AF),
                  border: Border.all(color: const Color(0xFFFFFFFF), width: 2),
                ),
                child: Text(
                  '${pins.length}',
                  style: const TextStyle(
                    fontSize: 11,
                    fontWeight: FontWeight.w700,
                    color: Color(0xFFFFFFFF),
                  ),
                ),
              ),
            ),
          ),
        ),
      ],
    );
  }
}
