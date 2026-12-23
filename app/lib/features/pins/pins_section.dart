import 'package:flutter/widgets.dart';
import 'package:flutter_miuix/miuix.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';

import '../../app/hiana_page.dart';
import '../../app/page_transition.dart';
import '../../app/tokens.dart';
import '../../data/api_client.dart';
import '../../data/pins.dart';
import '../../data/providers.dart';
import '../../widgets/ui.dart';
import '../../widgets/kit.dart';
import '../../widgets/markdown_view.dart';
import '../auth/guest.dart';
import '../courses/lesson_page.dart';
import 'anchor.dart';
import 'reader_ui.dart';

export 'reader_ui.dart' show kPinBlue;

/// 这一页里找不到原文的区间钉子 id（讲义排版后由讲义页写入；null = 还没排过版，不提示）
final unresolvedPinsProvider = StateProvider.family<Set<String>?, String>(
  (ref, key) => null,
);

/// 找不到原文时的提示（和网页同一句）
const kPinMissingText = '当前语言的讲义里找不到这段原文';

/// 讲义下面的两张列表：「本页的讨论」（大家的提问）和「划线与想法」（自己的划线、想法和别人公开的想法）。点开看讨论、回复。
class PinsSection extends ConsumerWidget {
  const PinsSection({super.key, required this.course, required this.page});
  final String course;
  final String page;

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final h = Hx.of(context);
    final key = '$course/$page';
    final pins = ref.watch(pinsProvider(key)).valueOrNull ?? const [];
    final missing = ref.watch(unresolvedPinsProvider(key)) ?? const <String>{};
    if (pins.isEmpty) return const SizedBox.shrink();
    final qs = pins.where((p) => !p.isNote).toList()
      ..sort((a, b) {
        final r = (a.resolved ? 1 : 0) - (b.resolved ? 1 : 0);
        return r != 0 ? r : b.votes - a.votes;
      });
    final notes = pins.where((p) => p.isNote).toList()
      ..sort((a, b) => a.createdAt - b.createdAt);
    Widget row(Pin p, {required Widget lead, required String title, required String meta}) =>
        Pressable(
          scale: 0.99,
          onTap: () => context.pushPage(PinThreadPage(pinsKey: key, id: p.id)),
          child: Padding(
            padding: const EdgeInsets.fromLTRB(10, 10, 10, 10),
            child: Row(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                lead,
                const SizedBox(width: 10),
                Expanded(
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      Text(
                        p.anchorLabel ?? '这一页',
                        style: TextStyle(fontSize: 12, color: h.sub),
                      ),
                      Text(
                        title,
                        maxLines: 2,
                        overflow: TextOverflow.ellipsis,
                        style: TextStyle(
                          fontSize: 15,
                          height: 1.45,
                          color: h.ink,
                        ),
                      ),
                      Text(meta, style: TextStyle(fontSize: 12, color: h.sub)),
                      if (missing.contains(p.id))
                        Text(
                          kPinMissingText,
                          style: TextStyle(fontSize: 12, color: h.badInk),
                        ),
                    ],
                  ),
                ),
              ],
            ),
          ),
        );
    return Column(
      crossAxisAlignment: CrossAxisAlignment.stretch,
      children: [
        if (qs.isNotEmpty) ...[
          SectionHead(
            '本页的讨论',
            trailing: Text(
              '${qs.length} 个',
              style: TextStyle(fontSize: 13, color: h.sub),
            ),
          ),
          Padding(
            padding: const EdgeInsets.symmetric(horizontal: 12),
            child: HxCard(
              padding: const EdgeInsets.all(6),
              child: Column(
                children: [
                  for (final p in qs)
                    row(
                      p,
                      lead: PinDot(pin: p),
                      title: p.messages.isEmpty ? '' : p.messages.first.body,
                      meta: [
                        p.resolved
                            ? '已解决'
                            : p.answered
                            ? '${p.messages.length - 1} 条回复'
                            : '等回复',
                        if (p.votes > 0) '${p.votes} 人也想问',
                      ].join(' · '),
                    ),
                ],
              ),
            ),
          ),
        ],
        if (notes.isNotEmpty) ...[
          SectionHead(
            '划线与想法',
            trailing: Text(
              '${notes.length} 个',
              style: TextStyle(fontSize: 13, color: h.sub),
            ),
          ),
          Padding(
            padding: const EdgeInsets.symmetric(horizontal: 12),
            child: HxCard(
              padding: const EdgeInsets.all(6),
              child: Column(
                children: [
                  for (final p in notes)
                    row(
                      p,
                      lead: _NoteDot(pin: p),
                      title: p.messages.isNotEmpty
                          ? p.messages.first.body
                          : (p.quote ?? p.snippet ?? '（没有写备注）'),
                      meta: [
                        p.kindLabel,
                        p.mine ? '我' : p.author,
                        p.isPublic ? '公开' : '只给自己',
                      ].join(' · '),
                    ),
                ],
              ),
            ),
          ),
        ],
        Padding(
          padding: const EdgeInsets.fromLTRB(24, 8, 24, 0),
          child: Text(
            '选中讲义里的文字，就能划线、写想法或发起讨论。蓝色点线是讨论，灰色虚线是别人公开的想法。',
            style: TextStyle(fontSize: 12, color: h.sub),
          ),
        ),
      ],
    );
  }
}

/// 划线与想法的小圆点：自己的划线用划线的颜色，别人的想法用灰色
class _NoteDot extends StatelessWidget {
  const _NoteDot({required this.pin});
  final Pin pin;

  @override
  Widget build(BuildContext context) {
    final h = Hx.of(context);
    final c = pin.mine && pin.color != null
        ? hlColor(pin.color, dark: h.dark)
        : h.sub;
    return Container(
      width: 22,
      height: 22,
      margin: const EdgeInsets.only(top: 2),
      decoration: BoxDecoration(
        shape: BoxShape.circle,
        color: c.withValues(alpha: 0.32),
        border: Border.all(color: c, width: 2),
      ),
      alignment: Alignment.center,
      child: pin.messages.isEmpty
          ? null
          : Text(
              '想',
              style: TextStyle(fontSize: 10, fontWeight: FontWeight.w700, color: h.ink),
            ),
    );
  }
}

/// 钉子的圆点：空心 = 等回复，实心 = 有人回了，灰色 = 已解决
class PinDot extends StatelessWidget {
  const PinDot({super.key, required this.pin});
  final Pin pin;

  @override
  Widget build(BuildContext context) {
    final grey = const Color(0xFF9CA3AF);
    final solid = pin.answered && !pin.resolved;
    return Container(
      width: 22,
      height: 22,
      margin: const EdgeInsets.only(top: 2),
      decoration: BoxDecoration(
        shape: BoxShape.circle,
        color: solid ? kPinBlue : const Color(0xFFFFFFFF),
        border: Border.all(color: pin.resolved ? grey : kPinBlue, width: 2),
      ),
    );
  }
}

/// 一颗钉子的讨论
class PinThreadPage extends ConsumerStatefulWidget {
  const PinThreadPage({
    super.key,
    required this.pinsKey,
    required this.id,
    this.showSource = false,
  });
  final String pinsKey;
  final String id;

  /// 从管理后台的收件箱打开时显示“打开讲义”
  final bool showSource;

  @override
  ConsumerState<PinThreadPage> createState() => _PinThreadPageState();
}

class _PinThreadPageState extends ConsumerState<PinThreadPage> {
  final _text = TextEditingController();
  bool _busy = false;
  PinMessage? _deletingMsg;
  bool _withdrawing = false;

  @override
  void dispose() {
    _text.dispose();
    super.dispose();
  }

  Future<void> _act(Future<Pin> Function() fn) async {
    final container = ProviderScope.containerOf(context);
    setState(() => _busy = true);
    try {
      await fn();
      container.invalidate(pinsProvider(widget.pinsKey));
    } on ApiException catch (e) {
      if (mounted) showHxToast(context, e.message, error: true);
    } finally {
      if (mounted) setState(() => _busy = false);
    }
  }

  @override
  Widget build(BuildContext context) {
    final h = Hx.of(context);
    final guest = ref.watch(isGuestProvider);
    final all = ref.watch(pinsProvider(widget.pinsKey)).valueOrNull;
    final pin = all?.where((p) => p.id == widget.id).firstOrNull;
    final loadingPins = ref.watch(pinsProvider(widget.pinsKey)).isLoading;
    final api = ref.read(apiProvider);
    final ai = ref.watch(aiEnabledProvider).valueOrNull ?? false;
    final admin = ref.watch(
      sessionProvider.select((s) => s.valueOrNull?.isAdmin ?? false),
    );
    // 提问的人在别人回复之前能撤回；管理员随时能删
    final replied =
        pin != null && pin.messages.skip(1).any((m) => m.agent || !m.mine);
    final note = pin?.isNote ?? false;
    final canWithdraw =
        pin != null && (admin || (pin.mine && (note || !replied)));
    final i = widget.pinsKey.indexOf('/');
    return HianaPage(
      title: pin?.anchorLabel ?? (note ? pin?.kindLabel : null) ?? '讨论',
      showBack: true,
      overlays: [
        ConfirmDialog(
          show: _deletingMsg != null,
          title: '删除这条回复？',
          summary: '删除后其他人也看不到了。',
          okText: '删除',
          onCancel: () => setState(() => _deletingMsg = null),
          onOk: () {
            final m = _deletingMsg!;
            setState(() => _deletingMsg = null);
            _act(() => api.deletePinMessage(widget.id, m.id));
          },
        ),
        ConfirmDialog(
          show: _withdrawing,
          title: note
              ? '删除这条${pin?.kindLabel}？'
              : admin && !(pin?.mine ?? false)
              ? '删除这个讨论？'
              : '撤回这个问题？',
          summary: note ? '划线和写下的想法都会删除。' : '问题和全部回复都会删除。',
          okText: note || (admin && !(pin?.mine ?? false)) ? '删除' : '撤回',
          onCancel: () => setState(() => _withdrawing = false),
          onOk: () async {
            setState(() => _withdrawing = false);
            final container = ProviderScope.containerOf(context);
            try {
              await api.deletePin(widget.id);
              container.invalidate(pinsProvider(widget.pinsKey));
              if (context.mounted) {
                showHxToast(context, '已删除');
                Navigator.of(context).maybePop();
              }
            } on ApiException catch (e) {
              if (context.mounted) showHxToast(context, e.message, error: true);
            }
          },
        ),
      ],
      onRefresh: () => ref
          .refresh(pinsProvider(widget.pinsKey).future)
          .then((_) {}, onError: (_) {}),
      children: pin == null
          ? [
              Padding(
                padding: const EdgeInsets.all(12),
                // 刚发起的讨论，列表还在刷新：先显示占位，别闪一下「不见了」
                child: loadingPins
                    ? const Skeleton(height: 160, radius: 22)
                    : const EmptyCard(title: '这条讨论不见了'),
              ),
            ]
          : [
              if ((pin.quote ?? pin.snippet ?? '').isNotEmpty)
                Padding(
                  padding: const EdgeInsets.fromLTRB(12, 0, 12, 10),
                  child: _QuoteCard(pin: pin),
                ),
              if (note)
                Padding(
                  padding: const EdgeInsets.fromLTRB(24, 0, 24, 8),
                  child: Text(
                    '${pin.mine ? '我的' : '${pin.author} 的'}${pin.kindLabel} · ${pin.isPublic ? '公开' : '只有你自己能看到'}',
                    style: TextStyle(fontSize: 13, color: h.sub),
                  ),
                )
              else
                Padding(
                  padding: const EdgeInsets.fromLTRB(24, 0, 24, 8),
                  child: Text(
                    '讨论 · ${pin.resolved ? '已解决' : pin.answered ? '已有回复' : '等回复'}',
                    style: TextStyle(fontSize: 13, color: h.sub),
                  ),
                ),
              if (note && pin.messages.isEmpty)
                Padding(
                  padding: const EdgeInsets.fromLTRB(24, 0, 24, 10),
                  child: Text(
                    pin.isRange ? '这段文字已经划线，还没有写想法。' : '这一段已经标记，还没有写备注。',
                    style: TextStyle(fontSize: 13, color: h.sub),
                  ),
                ),
              for (final m in pin.messages)
                Padding(
                  padding: const EdgeInsets.fromLTRB(12, 0, 12, 10),
                  child: HxCard(
                    color: m.agent ? h.tint : null,
                    child: Column(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        Row(
                          children: [
                            Expanded(
                              child: Text(
                                m.author,
                                style: TextStyle(fontSize: 13, color: h.sub),
                              ),
                            ),
                            if (m != pin.messages.first && (m.mine || admin))
                              Pressable(
                                onTap: () => setState(() => _deletingMsg = m),
                                semanticLabel: '删除这条回复',
                                child: Text(
                                  '删除',
                                  style: TextStyle(fontSize: 13, color: h.sub),
                                ),
                              ),
                          ],
                        ),
                        const SizedBox(height: 4),
                        Text(
                          m.body,
                          style: TextStyle(
                            fontSize: 15,
                            height: 1.55,
                            color: h.ink,
                          ),
                        ),
                      ],
                    ),
                  ),
                ),
              if (!guest) ...[
                if (note && pin.mine)
                  Padding(
                    padding: const EdgeInsets.fromLTRB(12, 4, 12, 0),
                    child: HxButton(
                      pin.isPublic ? '改为只给自己' : '改为公开',
                      kind: HxButtonKind.ghost,
                      expand: true,
                      enabled: !_busy,
                      onTap: () => _act(
                        () => api.setPinVisibility(pin.id, !pin.isPublic),
                      ),
                    ),
                  ),
                if (!note)
                Padding(
                  padding: const EdgeInsets.fromLTRB(12, 4, 12, 0),
                  child: Row(
                    children: [
                      Expanded(
                        child: HxButton(
                          pin.voted
                              ? '已想问 · ${pin.votes}'
                              : '我也想问${pin.votes > 0 ? ' · ${pin.votes}' : ''}',
                          kind: HxButtonKind.ghost,
                          enabled: !_busy,
                          onTap: () => _act(() => api.votePin(pin.id)),
                        ),
                      ),
                      if (pin.mine || admin) ...[
                        const SizedBox(width: 10),
                        Expanded(
                          child: HxButton(
                            pin.resolved ? '重新打开' : '标成已解决',
                            kind: HxButtonKind.ghost,
                            enabled: !_busy,
                            onTap: () => _act(
                              () => api.resolvePin(pin.id, !pin.resolved),
                            ),
                          ),
                        ),
                      ],
                    ],
                  ),
                ),
                if (ai && !pin.resolved && !note)
                  Padding(
                    padding: const EdgeInsets.fromLTRB(12, 10, 12, 0),
                    child: HxButton(
                      _busy ? 'AI 正在想…' : '请 AI 回答',
                      kind: HxButtonKind.ghost,
                      expand: true,
                      enabled: !_busy,
                      onTap: () => _act(() => api.askAiPin(pin.id)),
                    ),
                  ),
                Padding(
                  padding: const EdgeInsets.fromLTRB(12, 12, 12, 0),
                  child: MiuixTextField(
                    controller: _text,
                    label: note
                        ? (pin.mine ? '写下你的想法' : '写下你的看法')
                        : pin.mine
                        ? '补充一句，或者接着问'
                        : '你知道答案？写下来',
                    useLabelAsPlaceholder: true,
                    maxLines: 4,
                  ),
                ),
                Padding(
                  padding: const EdgeInsets.fromLTRB(12, 10, 12, 10),
                  child: HxButton(
                    note && pin.mine ? '保存想法' : '回复',
                    expand: true,
                    busy: _busy,
                    onTap: () {
                      final t = _text.text.trim();
                      if (t.isEmpty) return;
                      _act(() async {
                        final p = await api.replyPin(pin.id, t);
                        _text.clear();
                        return p;
                      });
                    },
                  ),
                ),
                if (widget.showSource || canWithdraw)
                  Padding(
                    padding: const EdgeInsets.fromLTRB(12, 0, 12, 24),
                    child: Row(
                      children: [
                        if (widget.showSource)
                          Expanded(
                            child: HxButton(
                              '打开讲义',
                              kind: HxButtonKind.quiet,
                              onTap: () => context.pushPage(
                                LessonPage(
                                  slug: widget.pinsKey.substring(0, i),
                                  page: widget.pinsKey.substring(i + 1),
                                ),
                              ),
                            ),
                          ),
                        if (widget.showSource && canWithdraw)
                          const SizedBox(width: 10),
                        if (canWithdraw)
                          Expanded(
                            child: HxButton(
                              note
                                  ? (pin.isRange
                                        ? (pin.messages.isEmpty ? '删除划线' : '删除想法和划线')
                                        : '删除标记')
                                  : pin.mine
                                  ? '撤回问题'
                                  : '删除讨论',
                              kind: HxButtonKind.quiet,
                              onTap: () => setState(() => _withdrawing = true),
                            ),
                          ),
                      ],
                    ),
                  ),
              ] else
                Padding(
                  padding: const EdgeInsets.fromLTRB(12, 4, 12, 24),
                  child: HxButton(
                    '登录后参与讨论',
                    kind: HxButtonKind.ghost,
                    expand: true,
                    onTap: () => requireLogin(context, ref),
                  ),
                ),
            ],
    );
  }
}

/// 被划的那段原文（引用在讨论串上方）
class _QuoteCard extends StatelessWidget {
  const _QuoteCard({required this.pin});
  final Pin pin;

  @override
  Widget build(BuildContext context) {
    final h = Hx.of(context);
    final c = pin.isNote && pin.mine && pin.color != null
        ? hlColor(pin.color, dark: h.dark)
        : kPinBlue;
    return HxCard(
      padding: const EdgeInsets.fromLTRB(14, 10, 14, 10),
      child: Container(
        padding: const EdgeInsets.only(left: 10),
        decoration: BoxDecoration(
          border: Border(left: BorderSide(color: c, width: 3)),
        ),
        child: Text(
          pin.quote ?? pin.snippet ?? '',
          maxLines: 6,
          overflow: TextOverflow.ellipsis,
          style: TextStyle(fontSize: 14, height: 1.55, color: h.ink),
        ),
      ),
    );
  }
}

enum NewPinMode { thought, discuss }

/// 写想法 / 发起讨论：选中讲义里的文字后打开（练手题长按也走这里，只能发起讨论）。
/// 引用被选中的原文；想法可以不写字（只划线），可以只给自己或公开；讨论所有人都能看到。
class NewPinPage extends ConsumerStatefulWidget {
  const NewPinPage({
    super.key,
    required this.course,
    required this.page,
    required this.anchor,
    this.range,
    this.mode = NewPinMode.discuss,
  });
  final String course;
  final String page;
  final PinAnchor anchor;

  /// 选中文字的定位；练手题（整题）没有
  final TextAnchor? range;
  final NewPinMode mode;

  @override
  ConsumerState<NewPinPage> createState() => _NewPinPageState();
}

class _NewPinPageState extends ConsumerState<NewPinPage> {
  final _text = TextEditingController();
  late NewPinMode _mode = widget.range == null ? NewPinMode.discuss : widget.mode;
  bool _public = false;
  bool _busy = false;
  String? _error;

  @override
  void dispose() {
    _text.dispose();
    super.dispose();
  }

  Future<void> _submit() async {
    final body = _text.text.trim();
    final discuss = _mode == NewPinMode.discuss;
    if (discuss && body.isEmpty) {
      setState(() => _error = '请写下你想讨论的问题');
      return;
    }
    setState(() {
      _busy = true;
      _error = null;
    });
    final key = '${widget.course}/${widget.page}';
    final r = widget.range;
    final pref = hlPref.value;
    final container = ProviderScope.containerOf(context);
    try {
      final pin = await container.read(apiProvider).createPin(
        course: widget.course,
        page: widget.page,
        anchorKey: r?.anchorKey ?? widget.anchor.key,
        anchorLabel: widget.anchor.label,
        snippet: widget.anchor.snippet.isEmpty ? null : widget.anchor.snippet,
        body: body,
        kind: discuss ? 'question' : 'note',
        isPublic: !discuss && _public,
        startOff: r?.startOff,
        endOff: r?.endOff,
        quote: r?.quote,
        prefix: r?.prefix,
        suffix: r?.suffix,
        // 想法垫一条划线（颜色样式用上次选的）；讨论不带颜色，画蓝色点线
        color: r != null && !discuss ? pref.color : null,
        style: r != null && !discuss ? pref.style : null,
      );
      container.invalidate(pinsProvider(key));
      if (!mounted) return;
      if (discuss) {
        showHxToast(context, '讨论已发起，管理员会收到通知');
        Navigator.of(context).pushReplacement(
          MiuixPageRoute<void>(
            builder: (_) => PinThreadPage(pinsKey: key, id: pin.id),
          ),
        );
      } else {
        showHxToast(
          context,
          _public ? '想法已保存，所有人都能看到' : '想法已保存，只有你自己能看到',
        );
        Navigator.of(context).maybePop();
      }
    } on ApiException catch (e) {
      if (mounted) setState(() => _error = e.message);
    } finally {
      if (mounted) setState(() => _busy = false);
    }
  }

  @override
  Widget build(BuildContext context) {
    final h = Hx.of(context);
    final discuss = _mode == NewPinMode.discuss;
    final quote = widget.range?.quote ?? widget.anchor.snippet;
    return HianaPage(
      title: discuss ? '发起讨论' : '写想法',
      showBack: true,
      collapsible: false,
      children: [
        Padding(
          padding: const EdgeInsets.symmetric(horizontal: 12),
          child: HxCard(
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.stretch,
              children: [
                Text(
                  widget.anchor.label,
                  style: TextStyle(fontSize: 13, color: h.sub),
                ),
                if (quote.isNotEmpty) ...[
                  const SizedBox(height: 8),
                  Container(
                    padding: const EdgeInsets.fromLTRB(12, 8, 12, 8),
                    decoration: BoxDecoration(
                      color: h.well,
                      border: Border(
                        left: BorderSide(
                          color: discuss
                              ? kPinBlue
                              : hlColor(hlPref.value.color, dark: h.dark),
                          width: 3,
                        ),
                      ),
                    ),
                    child: Text(
                      quote,
                      maxLines: 6,
                      overflow: TextOverflow.ellipsis,
                      style: TextStyle(fontSize: 14, height: 1.5, color: h.ink),
                    ),
                  ),
                ],
                if (widget.range != null) ...[
                  const SizedBox(height: 14),
                  HxSeg<NewPinMode>(
                    flat: true,
                    options: const [
                      (NewPinMode.thought, '想法'),
                      (NewPinMode.discuss, '讨论'),
                    ],
                    value: _mode,
                    onChanged: (m) => setState(() => _mode = m),
                  ),
                ],
                if (!discuss) ...[
                  const SizedBox(height: 10),
                  HxSeg<bool>(
                    flat: true,
                    options: const [(false, '只给自己'), (true, '公开')],
                    value: _public,
                    onChanged: (v) => setState(() => _public = v),
                  ),
                ],
                const SizedBox(height: 14),
                MiuixTextField(
                  controller: _text,
                  label: discuss
                      ? '哪里没看懂？写一句你的问题'
                      : '写下你的想法（可以不写，只划线）',
                  useLabelAsPlaceholder: true,
                  minLines: 4,
                ),
                if (_error != null) ...[
                  const SizedBox(height: 8),
                  Text(_error!, style: TextStyle(fontSize: 13, color: h.badInk)),
                ],
                const SizedBox(height: 14),
                HxButton(
                  discuss ? '发起讨论' : '保存想法',
                  busy: _busy,
                  enabled: !_busy,
                  onTap: _submit,
                ),
              ],
            ),
          ),
        ),
        FootNote(
          discuss
              ? '讨论所有人都能看到；同学和管理员会在下面回复，接入 AI 后也可以请 AI 回答。'
              : _public
              ? '公开的想法所有人都能看到，同学可以在下面回复；之后可以改成只给自己。'
              : '这个想法只有你自己能看到，可以用来记录心得；之后可以改成公开。',
        ),
      ],
    );
  }
}
