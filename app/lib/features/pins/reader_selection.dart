/// 讲义阅读器的选区：整篇讲义共用一个选择区（`SelectableRegion` 套在页面的列表外面），
/// 所以可以从一段拖到另一段（跨段、跨列表条）。每个内容块自己挂一个 `SelectionListener`，
/// 这里把各块报告的块内偏移合成「起点块 + 偏移 + 结束偏移（可超出起点块）」，和网页的跨段划线同一套定位。
library;

import 'dart:math' as math;

import 'package:flutter/foundation.dart'
    show TargetPlatform, defaultTargetPlatform, kIsWeb;
import 'package:flutter/gestures.dart';
import 'package:flutter/rendering.dart';
import 'package:flutter/widgets.dart';

import '../../app/tokens.dart';
import '../../data/dict.dart';
import '../../widgets/ui.dart';
import 'anchor.dart';
import 'reader_ui.dart';

/// 讲义里一个能钉问题的内容块（和网页 components/Pins.tsx 的 tagAnchors 用同一套规则）：
/// 小标题用它的锚点 id，正文段落是“小标题/第几段”，列表按每一条算。
class PinAnchor {
  const PinAnchor({
    required this.key,
    required this.label,
    required this.snippet,
  });
  final String key;
  final String label;

  /// 这一段开头的文字（讲义改版后网页按它重新找位置）
  final String snippet;
}

/// 选中文字后能做的事
enum ReaderAct { highlight, thought, discuss, lookup, copy }

/// 一次选区：从哪一块开始、选了什么（可以跨好几块）
class ReaderSelection {
  const ReaderSelection({
    required this.anchor,
    required this.label,
    required this.snippet,
    required this.text,
    required this.sentence,
  });
  final TextAnchor anchor;

  /// 起点块的名字（“小标题 第 2 段”）
  final String label;

  /// 起点块开头的文字
  final String snippet;

  /// 选中的文字
  final String text;

  /// 选中文字所在的句子（加生词时当语境）
  final String sentence;
}

typedef ReaderSelectHandler =
    void Function(
      ReaderSelection sel,
      ReaderAct act, {
      String? color,
      String? style,
    });

/// 后端对一条划线原文的长度上限（src/worker/api/pins.ts 的 quote.max）
const kMaxQuote = 1000;

String _strip(String s) => s.replaceAll(RegExp(r'\s'), '');

/// 管着整页的选区：页面每次排版后把整页文字和各块的位置标记交给它（[attach]），
/// 每个内容块把自己的 `SelectionListenerNotifier` 登记进来（[register]）。
class ReaderSelectionController {
  final regionKey = GlobalKey<SelectableRegionState>();
  final _blocks = <int, SelectionListenerNotifier>{};
  PageText? _page;
  List<PinAnchor> _anchors = const [];
  ReaderSelectHandler? onSelect;

  /// 选区选中的文字（SelectableRegion 报告的）和它变过几次
  String picked = '';
  int serial = 0;

  void attach(PageText page, List<PinAnchor> anchors, ReaderSelectHandler? on) {
    _page = page;
    _anchors = anchors;
    onSelect = on ?? onSelect;
  }

  void register(int index, SelectionListenerNotifier n) => _blocks[index] = n;

  void unregister(int index, SelectionListenerNotifier n) {
    if (_blocks[index] == n) _blocks.remove(index);
  }

  /// 取消选区、收起菜单
  void clear() {
    final s = regionKey.currentState;
    s?.hideToolbar();
    s?.clearSelection();
  }

  /// 现在的选区 → 定位。偏移对不上屏幕上选中的字（夹了公式占位、表格单元格之间）时，
  /// 退回在整页文字里按选中的字找；还找不到才把选中的字原样当原文。没有选中返回 null。
  ReaderSelection? current() {
    final page = _page;
    if (page == null || page.blockCount == 0) return null;
    final text = picked.trim();
    final hits = <({int idx, int s, int e})>[];
    for (final en in _blocks.entries) {
      final n = en.value;
      if (en.key >= page.blockCount || !n.registered) continue;
      final sel = n.selection;
      final r = sel.range;
      if (sel.status != SelectionStatus.uncollapsed || r == null) continue;
      hits.add((
        idx: en.key,
        s: math.min(r.startOffset, r.endOffset),
        e: math.max(r.startOffset, r.endOffset),
      ));
    }
    hits.sort((a, b) => a.idx - b.idx);
    TextAnchor? a;
    var hint = 0;
    if (hits.isNotEmpty) {
      final f = hits.first;
      final l = hits.last;
      // 起点块里选区从 f.s 起，终点块里到 l.e 止；中间的块整块都在选区里
      hint = page.blockStart(f.idx) + f.s;
      final to = page.blockStart(l.idx) + l.e;
      final raw = anchorFromPageRange(page, hint, to, snap: false);
      if (raw != null && (text.isEmpty || _strip(raw.quote) == _strip(text))) {
        a = anchorFromPageRange(page, hint, to);
      }
    }
    if (a == null && text.isNotEmpty) {
      a = anchorFromPageQuote(page, text, hint: hint);
      if (a == null && hits.isNotEmpty) {
        a = TextAnchor(
          anchorKey: page.keys[hits.first.idx],
          startOff: 0,
          endOff: text.length,
          quote: text,
        );
      }
    }
    if (a == null) return null;
    final bi = page.firstOf[a.anchorKey] ?? 0;
    final pa = bi < _anchors.length ? _anchors[bi] : null;
    final base = page.blockStart(bi);
    return ReaderSelection(
      anchor: a,
      label: pa?.label ?? '这一页',
      snippet: pa?.snippet ?? '',
      text: a.quote,
      sentence: sentenceAround(page.text, base + a.startOff, base + a.endOff),
    );
  }
}

/// 把整页的列表包进一个选择区：选中后弹划线工具条（触屏长按、桌面鼠标松手）。
class ReaderRegion extends StatefulWidget {
  const ReaderRegion({super.key, required this.controller, required this.child});
  final ReaderSelectionController controller;
  final Widget child;

  @override
  State<ReaderRegion> createState() => _ReaderRegionState();
}

class _ReaderRegionState extends State<ReaderRegion> {
  OverlayEntry? _bar;
  int _downSerial = 0;

  ReaderSelectionController get _c => widget.controller;

  static bool get _desktop =>
      !kIsWeb &&
      (defaultTargetPlatform == TargetPlatform.linux ||
          defaultTargetPlatform == TargetPlatform.windows ||
          defaultTargetPlatform == TargetPlatform.macOS);

  @override
  void dispose() {
    _removeBar();
    super.dispose();
  }

  void _removeBar() {
    _bar?.remove();
    _bar = null;
  }

  void _act(ReaderSelection sel, ReaderAct act, {String? color, String? style}) {
    if (act != ReaderAct.copy &&
        act != ReaderAct.lookup &&
        sel.text.length > kMaxQuote) {
      showHxToast(context, '一次最多划 $kMaxQuote 个字，缩短一点再试', error: true);
      return;
    }
    _removeBar();
    _c.clear();
    _c.onSelect?.call(sel, act, color: color, style: style);
  }

  Widget _barFor(ReaderSelection sel) {
    final lookup = isLookupable(sel.text) ? sel.text.trim() : null;
    return ReaderBar(
      h: Hx.of(context),
      lookup: lookup,
      onHighlight: (c, s) => _act(sel, ReaderAct.highlight, color: c, style: s),
      onThought: () => _act(sel, ReaderAct.thought),
      onDiscuss: () => _act(sel, ReaderAct.discuss),
      onLookup: () => _act(sel, ReaderAct.lookup),
      onCopy: () => _act(sel, ReaderAct.copy),
    );
  }

  /// 桌面：鼠标拖选（或双击选词）松手后直接弹工具条（SelectableRegion 自己只在右键时弹菜单）。
  /// 这一次按下到松开之间选区没变过（比如只是点了个按钮）就不弹。
  void _afterMouse(PointerUpEvent e) {
    if (!_desktop || e.kind != PointerDeviceKind.mouse) return;
    if (_c.serial == _downSerial) return;
    Future<void>.delayed(const Duration(milliseconds: 60), () {
      if (!mounted) return;
      final region = _c.regionKey.currentState;
      if (region == null) return;
      final sel = _c.current();
      if (sel == null || sel.text.trim().isEmpty) return;
      final overlay = Overlay.maybeOf(context);
      if (overlay == null) return;
      _removeBar();
      late OverlayEntry entry;
      entry = OverlayEntry(
        builder: (context) => Stack(
          children: [
            Positioned.fill(
              child: Listener(
                behavior: HitTestBehavior.translucent,
                onPointerDown: (_) {
                  if (_bar == entry) _removeBar();
                },
                onPointerSignal: (_) {
                  if (_bar == entry) _removeBar();
                },
              ),
            ),
            ReaderMenuHost(
              anchors: () => region.contextMenuAnchors,
              child: _barFor(sel),
            ),
          ],
        ),
      );
      _bar = entry;
      overlay.insert(entry);
    });
  }

  @override
  Widget build(BuildContext context) {
    final h = Hx.of(context);
    return DefaultSelectionStyle(
      selectionColor: h.accent.withValues(alpha: h.dark ? 0.4 : 0.28),
      cursorColor: h.accent,
      child: Listener(
        onPointerDown: (_) => _downSerial = _c.serial,
        onPointerUp: _afterMouse,
        child: SelectableRegion(
          key: _c.regionKey,
          selectionControls: _controls,
          onSelectionChanged: (content) {
            _c.picked = content?.plainText ?? '';
            _c.serial++;
            if (_c.picked.isEmpty) _removeBar();
          },
          contextMenuBuilder: (ctx, region) {
            _removeBar();
            final sel = _c.current();
            if (sel == null) return const SizedBox.shrink();
            return ReaderMenuHost(
              anchors: () => region.contextMenuAnchors,
              child: _barFor(sel),
            );
          },
          child: widget.child,
        ),
      ),
    );
  }
}

final _controls = HxSelectionControls();
