/// 点在讲义里已有的划线（或讨论、别人公开的想法）上弹出的菜单：窄屏是底部抽屉，宽屏（≥900）是居中的对话框。
/// 自己的划线可以换颜色样式、删除；都能写想法、发起讨论、查词、复制；下面列出这一处的所有钉子，点开看讨论。
library;

import 'package:flutter/widgets.dart';
import 'package:flutter_miuix/miuix.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';

import '../../app/page_transition.dart';
import '../../app/tokens.dart';
import '../../data/api_client.dart';
import '../../data/dict.dart';
import '../../data/pins.dart';
import '../../data/providers.dart';
import '../../widgets/markdown_view.dart';
import '../../widgets/ui.dart';
import 'pins_section.dart';
import 'reader_ui.dart';

/// 宽屏断点（同 home_shell 的 wideBreakpoint）：达到就把菜单弹成居中的对话框
const kWideWidth = 900.0;

/// 现在弹着菜单的那一处的钉子 id（空 = 没弹）
final markMenuProvider = StateProvider<List<String>>((ref) => const []);

class MarkSheet extends ConsumerStatefulWidget {
  const MarkSheet({
    super.key,
    required this.course,
    required this.page,
    required this.onAct,
  });
  final String course;
  final String page;

  /// 写想法 / 讨论 / 查词 / 复制：交给讲义页处理（要登录、要跳页）
  final void Function(Pin pin, ReaderAct act) onAct;

  @override
  ConsumerState<MarkSheet> createState() => _MarkSheetState();
}

class _MarkSheetState extends ConsumerState<MarkSheet> {
  List<String> _last = const [];

  void _close() => ref.read(markMenuProvider.notifier).state = const [];

  Future<void> _run(Future<void> Function() fn, {String? done}) async {
    final container = ProviderScope.containerOf(context);
    try {
      await fn();
      container.invalidate(pinsProvider('${widget.course}/${widget.page}'));
      if (mounted && done != null) showHxToast(context, done);
    } on ApiException catch (e) {
      if (mounted) showHxToast(context, e.message, error: true);
    }
  }

  @override
  Widget build(BuildContext context) {
    final h = Hx.of(context);
    final ids = ref.watch(markMenuProvider);
    if (ids.isNotEmpty) _last = ids;
    final key = '${widget.course}/${widget.page}';
    final all = ref.watch(pinsProvider(key)).valueOrNull ?? const <Pin>[];
    final pins = [
      for (final id in _last) ...all.where((p) => p.id == id),
    ];
    final first = pins.firstOrNull;
    final api = ref.read(apiProvider);
    final mineHl = first != null && first.mine && first.isNote && first.color != null;
    Widget content = const SizedBox(height: 1);
    if (first != null) {
      final quote = first.quote ?? first.snippet ?? '';
      content = Padding(
        padding: const EdgeInsets.only(bottom: 16),
        child: Column(
          mainAxisSize: MainAxisSize.min,
          crossAxisAlignment: CrossAxisAlignment.stretch,
          children: [
            if (quote.isNotEmpty)
              Container(
                padding: const EdgeInsets.fromLTRB(12, 8, 12, 8),
                decoration: BoxDecoration(
                  color: h.well,
                  border: Border(
                    left: BorderSide(
                      color: mineHl
                          ? hlColor(first.color, dark: h.dark)
                          : kPinBlue,
                      width: 3,
                    ),
                  ),
                ),
                child: Text(
                  quote,
                  maxLines: 4,
                  overflow: TextOverflow.ellipsis,
                  style: TextStyle(fontSize: 14, height: 1.5, color: h.ink),
                ),
              ),
            if (mineHl) ...[
              const SizedBox(height: 12),
              Align(
                alignment: Alignment.centerLeft,
                child: HlPicker(
                  h: h,
                  color: first.color,
                  style: first.style ?? 'marker',
                  onColor: (c) => _run(() async {
                    await api.setPinStyle(first.id, color: c);
                  }),
                  onStyle: (s) => _run(() async {
                    await api.setPinStyle(first.id, style: s);
                  }),
                ),
              ),
            ],
            const SizedBox(height: 8),
            Wrap(
              children: [
                if (mineHl)
                  BarButton(
                    first.messages.isEmpty ? '删除划线' : '删除想法和划线',
                    () {
                      _close();
                      _run(() => api.deletePin(first.id), done: '已删除');
                    },
                    h,
                    danger: true,
                  ),
                BarButton('写想法', () {
                  _close();
                  widget.onAct(first, ReaderAct.thought);
                }, h),
                BarButton('讨论', () {
                  _close();
                  widget.onAct(first, ReaderAct.discuss);
                }, h),
                if (isLookupable(quote))
                  BarButton('查词', () {
                    _close();
                    widget.onAct(first, ReaderAct.lookup);
                  }, h),
                BarButton('复制', () {
                  _close();
                  widget.onAct(first, ReaderAct.copy);
                }, h),
              ],
            ),
            if (pins.isNotEmpty) ...[
              Padding(
                padding: const EdgeInsets.only(top: 8, bottom: 4),
                child: Text(
                  '这一处的${pins.length > 1 ? ' ${pins.length} 条' : ''}讨论和想法',
                  style: TextStyle(fontSize: 12, color: h.sub),
                ),
              ),
              for (final p in pins)
                Pressable(
                  scale: 0.99,
                  onTap: () {
                    _close();
                    context.pushPage(PinThreadPage(pinsKey: key, id: p.id));
                  },
                  child: Padding(
                    padding: const EdgeInsets.symmetric(vertical: 8),
                    child: Row(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        Expanded(
                          child: Column(
                            crossAxisAlignment: CrossAxisAlignment.start,
                            children: [
                              Text(
                                '${p.kindLabel} · ${p.mine ? '我' : p.author}'
                                '${p.isNote ? (p.isPublic ? ' · 公开' : ' · 只给自己') : ''}',
                                style: TextStyle(fontSize: 12, color: h.sub),
                              ),
                              Text(
                                p.messages.isNotEmpty
                                    ? p.messages.first.body
                                    : (p.isNote ? '（没有写想法）' : ''),
                                maxLines: 2,
                                overflow: TextOverflow.ellipsis,
                                style: TextStyle(
                                  fontSize: 14.5,
                                  height: 1.45,
                                  color: h.ink,
                                ),
                              ),
                            ],
                          ),
                        ),
                        Text('查看', style: TextStyle(fontSize: 13, color: h.accentText)),
                      ],
                    ),
                  ),
                ),
            ],
          ],
        ),
      );
    }
    final title = first == null
        ? ''
        : mineHl
        ? '我的${first.kindLabel}'
        : first.kindLabel;
    // 宽屏（和主界面左侧导航栏同一个断点）：居中的对话框；窄屏：底部抽屉
    if (MediaQuery.sizeOf(context).width >= kWideWidth) {
      return MiuixOverlayDialog(
        show: ids.isNotEmpty,
        title: title,
        onDismissRequest: _close,
        content: ConstrainedBox(
          constraints: BoxConstraints(
            maxHeight: MediaQuery.sizeOf(context).height * 0.6,
          ),
          child: SingleChildScrollView(child: content),
        ),
      );
    }
    return MiuixOverlayBottomSheet(
      show: ids.isNotEmpty,
      title: title,
      onDismissRequest: _close,
      content: content,
    );
  }
}
