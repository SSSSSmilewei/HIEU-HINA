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

/// 段落里的一段公式。[plain] 是它算进划线文字的字；画划线时用 [marked] 换上底色或下划线。
class MathSpan extends WidgetSpan {
  MathSpan._({required this.plain, required this.box, super.style})
    : super(alignment: PlaceholderAlignment.baseline, baseline: TextBaseline.alphabetic, child: box);

  factory MathSpan({required String plain, required Math math, required String raw, TextStyle? style, VoidCallback? onTap}) =>
      MathSpan._(
        plain: plain,
        style: style,
        box: MathBox(plain: plain, raw: raw, onTap: onTap, child: math),
      );

  final String plain;
  final MathBox box;

  MathSpan marked(TextStyle mark, VoidCallback onTap) => MathSpan._(
    plain: plain,
    style: style,
    box: MathBox(plain: plain, raw: box.raw, mark: mark, onTap: box.onTap ?? onTap, child: box.child),
  );

  MathSpan tappable(VoidCallback onTap) => MathSpan._(
    plain: plain,
    style: style,
    box: MathBox(plain: plain, raw: box.raw, mark: box.mark, onTap: onTap, child: box.child),
  );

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
List<MathSpan>? inlineMath(String tex, TextStyle style, {bool display = false}) {
  final f = parseTex(tex, display: display);
  final ast = f.ast;
  if (ast == null) return null;
  final whole = Math(
    ast: ast,
    mathStyle: display ? MathStyle.display : MathStyle.text,
    textStyle: _mathStyle(style),
    textScaleFactor: 1, // 段落里的组件已经由段落按系统字号放大过
    onErrorFallback: (_) => Text(tex, style: style),
  );
  var parts = [whole];
  if (tex.length > 12) {
    try {
      parts = whole.texBreak().parts;
    } on Object {
      parts = [whole];
    }
  }
  if (parts.length > 1) {
    final texts = [for (final p in parts) texText(p.ast!.greenRoot, display: display)];
    // 切开后的字连起来要和整条一样，不然划线的偏移会错位
    if (texts.join() == f.text && texts.every((t) => t.isNotEmpty)) {
      return [
        for (var i = 0; i < parts.length; i++)
          MathSpan(plain: texts[i], math: parts[i], raw: i == 0 ? tex : '', style: style),
      ];
    }
  }
  return [MathSpan(plain: f.text, math: whole, raw: tex, style: style)];
}

// 公式字体自带粗细和字形；中文等不在公式字体里的字用正文字体
TextStyle _mathStyle(TextStyle style) => TextStyle(
  fontSize: (style.fontSize ?? 15.5) * 1.06,
  color: style.color,
  fontWeight: style.fontWeight,
  fontFamily: style.fontFamily,
);

/// 独占一行的公式：居中；比屏幕宽时可以横向滑动。解析失败时原样显示 LaTeX 原文。
class DisplayMath extends StatelessWidget {
  const DisplayMath({super.key, required this.formula, required this.style, this.mark, this.onMark});
  final TexFormula formula;
  final TextStyle style;
  final TextStyle? mark;
  final VoidCallback? onMark;

  @override
  Widget build(BuildContext context) {
    final ast = formula.ast;
    if (ast == null) return const SizedBox.shrink();
    return Center(
      child: SingleChildScrollView(
        scrollDirection: Axis.horizontal,
        child: Padding(
          padding: const EdgeInsets.symmetric(vertical: 4),
          child: MathBox(
            plain: formula.text,
            raw: formula.raw,
            mark: mark,
            onTap: onMark,
            child: Math(
              ast: ast,
              mathStyle: MathStyle.display,
              textStyle: _mathStyle(style),
              onErrorFallback: (_) => Text(formula.raw, style: style),
            ),
          ),
        ),
      ),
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
    markNeedsPaint();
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
    markNeedsPaint();
  }

  @override
  void debugFillProperties(DiagnosticPropertiesBuilder properties) {
    super.debugFillProperties(properties);
    properties.add(StringProperty('plain', _plain));
  }

  @override
  void dispose() {
    _geometry.dispose();
    super.dispose();
  }
}
