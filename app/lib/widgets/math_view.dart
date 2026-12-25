/// 讲义里的数学公式（原生排版，不用网页组件）。
///
/// 选字时一条公式当一个整体：选中就是整条，算进划线文字的字是 [TexFormula.text]，
/// 和网页上 KaTeX 画出来的可见文字一致，划线两端才能互相找回。
library;

import 'dart:math' as math;

import 'package:flutter/foundation.dart';
import 'package:flutter/rendering.dart';
import 'package:flutter/widgets.dart';
import 'package:flutter_math_fork/flutter_math.dart';

import '../core/tex.dart';

/// 段落里的一个整体（公式的一段、上标）。[plain] 是它算进划线文字的字；画划线时用 [marked] 换上底色或下划线。
class MathSpan extends WidgetSpan {
  MathSpan(this.box, {super.style})
    : super(alignment: PlaceholderAlignment.baseline, baseline: TextBaseline.alphabetic, child: box);

  final MathBox box;
  String get plain => box.plain;

  MathSpan marked(TextStyle mark, VoidCallback onTap) =>
      MathSpan(MathBox(plain: plain, raw: box.raw, mark: mark, onTap: box.onTap ?? onTap, child: box.child), style: style);

  MathSpan tappable(VoidCallback onTap) =>
      MathSpan(MathBox(plain: plain, raw: box.raw, mark: box.mark, onTap: onTap, child: box.child), style: style);

  @override
  void computeToPlainText(StringBuffer buffer, {bool includeSemanticsLabels = true, bool includePlaceholders = true}) {
    // 排版要用占位符（一个字），只有算划线文字时才给出公式的字
    if (includePlaceholders) {
      super.computeToPlainText(buffer, includeSemanticsLabels: includeSemanticsLabels, includePlaceholders: true);
    } else {
      buffer.write(plain);
    }
  }
}

/// 行内公式切成几段：在等号、加减号后面断开，长公式才能换行（网页的 KaTeX 也是这样断）。
/// 解析失败返回 null。
List<MathSpan>? inlineMath(TexFormula f, TextStyle style) => !f.ok
    ? null
    : [
        for (var i = 0; i < f.pieces.length; i++)
          MathSpan(
            MathBox(
              plain: f.pieces[i],
              raw: i == 0 ? f.raw : '',
              child: _Tex(formula: f, piece: i, style: style, scaled: false),
            ),
            style: style,
          ),
      ];

/// 上标、下标里的字（脚注编号之类）：小一号，抬高或放低
MathSpan scriptSpan(String text, TextStyle style, {required bool up}) {
  final size = style.fontSize ?? 15.5;
  return MathSpan(
    MathBox(
      plain: text,
      raw: text,
      child: Padding(
        padding: EdgeInsets.only(bottom: up ? size * 0.32 : 0),
        child: Transform.translate(
          offset: Offset(0, up ? -size * 0.32 : size * 0.14),
          child: Text(text, textScaler: TextScaler.noScaling, style: style.copyWith(fontSize: size * 0.74, height: 1.1)),
        ),
      ),
    ),
    style: style,
  );
}

/// 独占一行的公式：居中；比屏幕宽时可以横向滑动
class DisplayMath extends StatelessWidget {
  const DisplayMath({super.key, required this.formula, required this.style, this.mark, this.onMark});
  final TexFormula formula;
  final TextStyle style;
  final TextStyle? mark;
  final VoidCallback? onMark;

  @override
  Widget build(BuildContext context) => Center(
    child: SingleChildScrollView(
      scrollDirection: Axis.horizontal,
      child: Padding(
        padding: const EdgeInsets.symmetric(vertical: 4),
        child: MathBox(
          plain: formula.text,
          raw: formula.raw,
          mark: mark,
          onTap: onMark,
          child: _Tex(formula: formula, piece: 0, style: style, scaled: true),
        ),
      ),
    ),
  );
}

/// 把公式的一段画出来；画的时候才解析（长讲义里看不到的部分不花这个时间）
class _Tex extends StatefulWidget {
  const _Tex({required this.formula, required this.piece, required this.style, required this.scaled});
  final TexFormula formula;
  final int piece;
  final TextStyle style;

  /// 跟随系统字号放大；段落里的组件已经由段落放大过，不再放大
  final bool scaled;

  @override
  State<_Tex> createState() => _TexState();
}

class _TexState extends State<_Tex> {
  late var _tree = texTree(widget.formula, widget.piece);

  @override
  void didUpdateWidget(_Tex old) {
    super.didUpdateWidget(old);
    if (old.formula != widget.formula || old.piece != widget.piece) _tree = texTree(widget.formula, widget.piece);
  }

  Widget _raw(TextStyle style) => Text(widget.formula.raw, style: style);

  @override
  Widget build(BuildContext context) {
    final style = widget.style;
    final tree = _tree;
    if (tree == null) return _raw(style);
    return Math(
      ast: tree,
      mathStyle: widget.formula.display ? MathStyle.display : MathStyle.text,
      textStyle: TextStyle(
        fontSize: (style.fontSize ?? 15.5) * 1.06,
        color: style.color,
        fontWeight: style.fontWeight ?? FontWeight.w400,
      ),
      textScaleFactor: widget.scaled ? null : 1,
      onErrorFallback: (_) => _raw(style),
    );
  }
}

/// 公式的外壳：选字时当一个整体，读屏念 LaTeX 原文，比一行还宽时按比例缩小
class MathBox extends StatelessWidget {
  const MathBox({super.key, required this.plain, required this.raw, required this.child, this.mark, this.onTap});
  final String plain;
  final String raw;
  final Widget child;
  final TextStyle? mark;
  final VoidCallback? onTap;

  @override
  Widget build(BuildContext context) {
    final registrar = SelectionContainer.maybeOf(context);
    Widget w = _Atom(
      plain: plain,
      registrar: registrar,
      color: DefaultSelectionStyle.of(context).selectionColor ?? const Color(0x553B82F6),
      mark: mark,
      // 里面如果退回成文字（排版出错），不要再单独登记进选区
      child: SelectionContainer.disabled(child: ExcludeSemantics(child: child)),
    );
    if (raw.isNotEmpty) w = Semantics(label: raw, child: w);
    if (onTap != null) w = GestureDetector(behavior: HitTestBehavior.opaque, onTap: onTap, child: w);
    return w;
  }
}

class _Atom extends SingleChildRenderObjectWidget {
  const _Atom({required this.plain, required this.registrar, required this.color, required super.child, this.mark});
  final String plain;
  final SelectionRegistrar? registrar;
  final Color color;
  final TextStyle? mark;

  @override
  RenderObject createRenderObject(BuildContext context) => RenderMathAtom(plain: plain, color: color, mark: mark)..registrar = registrar;

  @override
  void updateRenderObject(BuildContext context, RenderMathAtom ro) {
    ro
      ..plain = plain
      ..color = color
      ..mark = mark
      ..registrar = registrar;
  }
}

/// 只能整个选中的一块
class RenderMathAtom extends RenderProxyBox with Selectable, SelectionRegistrant {
  RenderMathAtom({required String plain, required Color color, TextStyle? mark})
    : _plain = plain,
      _color = color,
      _mark = mark,
      _geometry = ValueNotifier(_none);

  static const _none = SelectionGeometry(status: SelectionStatus.none, hasContent: true);
  final ValueNotifier<SelectionGeometry> _geometry;

  String _plain;
  set plain(String v) => _plain = v;

  Color _color;
  set color(Color v) {
    if (v == _color) return;
    _color = v;
    markNeedsPaint();
  }

  TextStyle? _mark;
  set mark(TextStyle? v) {
    if (v == _mark) return;
    _mark = v;
    markNeedsPaint();
  }

  // ---- 排版：太宽就缩小 ----
  double _scale = 1;

  double _fit(double childWidth, double max) => childWidth > max && max.isFinite && max > 0 ? max / childWidth : 1;

  @override
  void performLayout() {
    final c = child!;
    c.layout(const BoxConstraints(), parentUsesSize: true);
    _scale = _fit(c.size.width, constraints.maxWidth);
    size = constraints.constrain(c.size * _scale);
  }

  @override
  Size computeDryLayout(BoxConstraints constraints) {
    final s = child!.getDryLayout(const BoxConstraints());
    return constraints.constrain(s * _fit(s.width, constraints.maxWidth));
  }

  @override
  double computeMaxIntrinsicWidth(double height) => child!.getMaxIntrinsicWidth(double.infinity);

  @override
  double computeMinIntrinsicWidth(double height) => math.min(60, computeMaxIntrinsicWidth(height));

  @override
  double? computeDistanceToActualBaseline(TextBaseline baseline) {
    final d = child!.getDistanceToActualBaseline(baseline);
    return d == null ? null : d * _scale;
  }

  @override
  double? computeDryBaseline(BoxConstraints constraints, TextBaseline baseline) {
    final d = child!.getDryBaseline(const BoxConstraints(), baseline);
    if (d == null) return null;
    return d * _fit(child!.getDryLayout(const BoxConstraints()).width, constraints.maxWidth);
  }

  @override
  void applyPaintTransform(RenderBox child, Matrix4 transform) => transform.scaleByDouble(_scale, _scale, 1, 1);

  @override
  bool hitTestChildren(BoxHitTestResult result, {required Offset position}) => false;

  @override
  bool hitTestSelf(Offset position) => true;

  // ---- 画 ----
  LayerLink? _startHandle;
  LayerLink? _endHandle;

  @override
  void paint(PaintingContext context, Offset offset) {
    final box = offset & size;
    final bg = _mark?.backgroundColor;
    if (bg != null) context.canvas.drawRect(box, Paint()..color = bg);
    if (_mark?.decoration == TextDecoration.underline) {
      final paint = Paint()
        ..color = _mark!.decorationColor ?? const Color(0xFF2563EB)
        ..strokeWidth = _mark!.decorationThickness ?? 1.5;
      final y = box.bottom - 0.5;
      final dashed = _mark!.decorationStyle == TextDecorationStyle.dashed || _mark!.decorationStyle == TextDecorationStyle.dotted;
      if (dashed) {
        for (var x = box.left; x < box.right; x += 5) {
          context.canvas.drawLine(Offset(x, y), Offset(math.min(x + 3, box.right), y), paint);
        }
      } else {
        context.canvas.drawLine(Offset(box.left, y), Offset(box.right, y), paint);
      }
    }
    if (_selected) context.canvas.drawRect(box, Paint()..color = _color);
    if (_scale == 1) {
      layer = null;
      super.paint(context, offset);
    } else {
      layer = context.pushTransform(
        needsCompositing,
        offset,
        Matrix4.diagonal3Values(_scale, _scale, 1),
        super.paint,
        oldLayer: layer as TransformLayer?,
      );
    }
    final start = _startHandle;
    final end = _endHandle;
    if (start != null && value.startSelectionPoint != null) {
      context.pushLayer(
        LeaderLayer(link: start, offset: offset + value.startSelectionPoint!.localPosition),
        (_, _) {},
        Offset.zero,
      );
    }
    if (end != null && value.endSelectionPoint != null) {
      context.pushLayer(
        LeaderLayer(link: end, offset: offset + value.endSelectionPoint!.localPosition),
        (_, _) {},
        Offset.zero,
      );
    }
  }

  // ---- 选字 ----
  Offset? _start;
  Offset? _end;
  bool _reversed = false;

  bool get _selected => _geometry.value.hasSelection;

  @override
  void addListener(VoidCallback listener) => _geometry.addListener(listener);

  @override
  void removeListener(VoidCallback listener) => _geometry.removeListener(listener);

  @override
  SelectionGeometry get value => _geometry.value;

  Rect get _rect => Offset.zero & size;

  @override
  List<Rect> get boundingBoxes => [_rect];

  void _update() {
    final s = _start;
    final e = _end;
    if (s == null || e == null) {
      _set(_none);
      return;
    }
    // 两个端点都在公式同一侧就没选中；跨过公式、或落在公式里面都算整条选中
    final empty = (_rect.contains(s) || _rect.contains(e)) ? false : Rect.fromPoints(s, e).intersect(_rect).isEmpty;
    if (empty || s == e) {
      _set(_none);
      return;
    }
    _reversed = s.dy > size.height || (s.dy >= 0 && s.dx > e.dx) || e.dy < 0;
    _set(_whole());
  }

  SelectionGeometry _whole() {
    final left = SelectionPoint(
      localPosition: Offset(0, size.height),
      lineHeight: size.height,
      handleType: _reversed ? TextSelectionHandleType.right : TextSelectionHandleType.left,
    );
    final right = SelectionPoint(
      localPosition: Offset(size.width, size.height),
      lineHeight: size.height,
      handleType: _reversed ? TextSelectionHandleType.left : TextSelectionHandleType.right,
    );
    return SelectionGeometry(
      status: SelectionStatus.uncollapsed,
      hasContent: true,
      startSelectionPoint: _reversed ? right : left,
      endSelectionPoint: _reversed ? left : right,
      selectionRects: [_rect],
    );
  }

  void _set(SelectionGeometry g) {
    if (_geometry.value == g) return;
    _geometry.value = g;
    if (attached) markNeedsPaint();
  }

  void _selectAll() {
    _reversed = false;
    _start = Offset.zero;
    _end = size.bottomRight(Offset.zero);
    _set(_whole());
  }

  @override
  SelectionResult dispatchSelectionEvent(SelectionEvent event) {
    switch (event.type) {
      case SelectionEventType.startEdgeUpdate:
      case SelectionEventType.endEdgeUpdate:
        final p = globalToLocal((event as SelectionEdgeUpdateEvent).globalPosition);
        final at = SelectionUtils.adjustDragOffset(_rect, p);
        if (event.type == SelectionEventType.startEdgeUpdate) {
          _start = at;
        } else {
          _end = at;
        }
        _update();
        return SelectionUtils.getResultBasedOnRect(_rect, p);
      case SelectionEventType.clear:
        _start = _end = null;
        _set(_none);
        return SelectionResult.none;
      case SelectionEventType.selectAll:
      case SelectionEventType.selectWord:
      case SelectionEventType.selectParagraph:
        _selectAll();
        return SelectionResult.end;
      case SelectionEventType.granularlyExtendSelection:
        final e = event as GranularlyExtendSelectionEvent;
        return _extend(e.isEnd, e.forward);
      case SelectionEventType.directionallyExtendSelection:
        final e = event as DirectionallyExtendSelectionEvent;
        final forward = e.direction == SelectionExtendDirection.forward || e.direction == SelectionExtendDirection.nextLine;
        return _extend(e.isEnd, forward);
    }
  }

  /// 键盘扩选：一步跨过整条公式
  SelectionResult _extend(bool isEnd, bool forward) {
    final left = Offset.zero;
    final right = size.bottomRight(Offset.zero);
    if (isEnd) {
      _start ??= forward ? left : right;
      _end = forward ? right : left;
    } else {
      _end ??= forward ? left : right;
      _start = forward ? right : left;
    }
    _update();
    return forward ? SelectionResult.next : SelectionResult.previous;
  }

  @override
  SelectedContent? getSelectedContent() => _selected ? SelectedContent(plainText: _plain) : null;

  @override
  SelectedContentRange? getSelection() => _selected
      ? SelectedContentRange(startOffset: _reversed ? _plain.length : 0, endOffset: _reversed ? 0 : _plain.length)
      : null;

  @override
  int get contentLength => _plain.length;

  @override
  void pushHandleLayers(LayerLink? startHandle, LayerLink? endHandle) {
    if (_startHandle == startHandle && _endHandle == endHandle) return;
    _startHandle = startHandle;
    _endHandle = endHandle;
    // 页面拆掉时选区最后还会来清一次手柄，这时已经不在树上
    if (attached) markNeedsPaint();
  }

  @override
  void debugFillProperties(DiagnosticPropertiesBuilder properties) {
    super.debugFillProperties(properties);
    properties.add(StringProperty('plain', _plain));
  }

  @override
  void dispose() {
    super.dispose();
    _geometry.dispose();
  }
}
