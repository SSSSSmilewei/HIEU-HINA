/// 词库：生词本 / 复习 / 词表三个分区，对照网页端 src/client/pages/Vocab.tsx。
library;

import 'dart:math' as math;

import 'package:flutter/services.dart';
import 'package:flutter/widgets.dart';
import 'package:flutter_miuix/miuix.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';

import '../../app/hiana_page.dart';
import '../../app/page_transition.dart';
import '../../app/tokens.dart';
import '../../data/api_client.dart';
import '../../data/dict.dart';
import '../../data/providers.dart';
import '../../data/vocab.dart';
import '../../widgets/kit.dart';
import '../../widgets/ui.dart';
import '../auth/guest.dart';
import '../courses/lesson_page.dart';
import 'word_sheet.dart';

class VocabPage extends ConsumerStatefulWidget {
  const VocabPage({super.key, this.initialTab});

  /// 0 生词本 / 1 复习 / 2 词表；不传：登录了看生词本，游客看词表
  final int? initialTab;

  @override
  ConsumerState<VocabPage> createState() => _VocabPageState();
}

enum _Tab { book, review, lists }

class _VocabPageState extends ConsumerState<VocabPage> {
  late _Tab _tab = widget.initialTab != null
      ? _Tab.values[widget.initialTab!]
      : (ref.read(isGuestProvider) ? _Tab.lists : _Tab.book);

  // 生词本
  final _search = TextEditingController();
  final _noteCtl = TextEditingController();
  VocabStatus? _status;
  int _limit = _pageSize;
  VocabItem? _editing;
  VocabItem? _deleting;
  bool _busy = false;

  static const _pageSize = 50;

  @override
  void initState() {
    super.initState();
    _search.addListener(() => setState(() => _limit = _pageSize));
  }

  @override
  void dispose() {
    _search.dispose();
    _noteCtl.dispose();
    super.dispose();
  }

  Future<void> _guard(Future<void> Function() fn) async {
    final container = ProviderScope.containerOf(context);
    try {
      await fn();
      refreshVocabIn(container);
    } on ApiException catch (e) {
      if (mounted) showHxToast(context, e.message, error: true);
    }
  }

  Future<void> _refresh() async {
    refreshVocab(ref);
    await ref.read(vocabListProvider.future).then((_) {}, onError: (_) {});
  }

  @override
  Widget build(BuildContext context) {
    final guest = ref.watch(isGuestProvider);
    final stats = ref.watch(vocabStatsProvider).valueOrNull;
    final h = Hx.of(context);
    final due = stats?.due ?? 0;
    return HianaPage(
      title: '词库',
      showBack: true,
      onRefresh: _tab == _Tab.lists ? null : _refresh,
      overlays: [
        ConfirmDialog(
          show: _deleting != null,
          title: '删除「${_deleting?.word ?? ''}」？',
          summary: '会同时删掉它的备注和复习进度。',
          okText: '删除',
          onCancel: () => setState(() => _deleting = null),
          onOk: () {
            final w = _deleting!.word;
            setState(() => _deleting = null);
            _guard(() => ref.read(apiProvider).deleteVocab(w));
          },
        ),
        MiuixOverlayBottomSheet(
          show: _editing != null,
          title: _editing == null ? '' : '备注 · ${_editing!.word}',
          onDismissRequest: () => setState(() => _editing = null),
          content: Padding(
            padding: const EdgeInsets.only(bottom: 16),
            child: Column(
              mainAxisSize: MainAxisSize.min,
              crossAxisAlignment: CrossAxisAlignment.stretch,
              children: [
                MiuixTextField(
                  controller: _noteCtl,
                  label: '备注（最多 200 字）',
                  singleLine: true,
                ),
                const SizedBox(height: 14),
                HxButton(
                  '保存',
                  expand: true,
                  busy: _busy,
                  onTap: () async {
                    final w = _editing!.word;
                    setState(() => _busy = true);
                    await _guard(
                      () async => await ref.read(apiProvider).editVocab(w, note: _noteCtl.text.trim()),
                    );
                    if (mounted) {
                      setState(() {
                        _busy = false;
                        _editing = null;
                      });
                    }
                  },
                ),
              ],
            ),
          ),
        ),
      ],
      children: [
        Padding(
          padding: const EdgeInsets.fromLTRB(12, 0, 12, 0),
          child: Text(
            '在讲义里选中英文单词查词，加入生词本后按间隔重复复习；也可以直接从课程和考试词表里批量加词。',
            style: TextStyle(fontSize: 13, height: 1.5, color: h.sub),
          ),
        ),
        Padding(
          padding: const EdgeInsets.fromLTRB(12, 12, 12, 12),
          child: HxSeg<_Tab>(
            flat: true,
            value: _tab,
            onChanged: (t) => setState(() => _tab = t),
            options: [
              (_Tab.book, '生词本'),
              (_Tab.review, due > 0 ? '复习 · $due' : '复习'),
              (_Tab.lists, '词表'),
            ],
          ),
        ),
        ...switch (_tab) {
          _Tab.book => guest ? [_loginPrompt('登录后可以使用生词本，词会跟着账号保存。')] : _book(stats),
          _Tab.review => guest
              ? [_loginPrompt('登录后可以复习生词。')]
              : [ReviewTab(onGoLists: () => setState(() => _tab = _Tab.lists))],
          _Tab.lists => const [ListsTab()],
        },
      ],
    );
  }

  Widget _loginPrompt(String body) => Padding(
    padding: const EdgeInsets.symmetric(horizontal: 12),
    child: EmptyCard(title: '需要登录', body: body, action: const LoginButtons()),
  );

  /* ---------- 生词本 ---------- */

  List<Widget> _book(VocabStats? s) {
    final h = Hx.of(context);
    final list = ref.watch(vocabListProvider);
    final cells = <(String, int?)>[
      ('总数', s?.total),
      ('新词', s?.fresh),
      ('学习中', s?.learning),
      ('已掌握', s?.known),
      ('到期', s?.due),
    ];
    final q = _search.text.trim().toLowerCase();
    final rows = [
      for (final x in list.valueOrNull ?? const <VocabItem>[])
        if ((_status == null || x.status == _status) &&
            (q.isEmpty || x.word.contains(q) || (x.note ?? '').toLowerCase().contains(q)))
          x,
    ];
    return [
      Padding(
        padding: const EdgeInsets.symmetric(horizontal: 12),
        child: Row(
          children: [
            for (var i = 0; i < cells.length; i++) ...[
              if (i > 0) const SizedBox(width: 8),
              Expanded(
                child: HxCard(
                  padding: const EdgeInsets.symmetric(vertical: 10),
                  radius: 16,
                  child: Column(
                    children: [
                      Text(
                        '${cells[i].$2 ?? '–'}',
                        style: TextStyle(
                          fontSize: 20,
                          fontWeight: FontWeight.w700,
                          color: h.ink,
                          fontFeatures: kTabular,
                        ),
                      ),
                      const SizedBox(height: 2),
                      Text(cells[i].$1, style: TextStyle(fontSize: 11, color: h.sub)),
                    ],
                  ),
                ),
              ),
            ],
          ],
        ),
      ),
      Padding(
        padding: const EdgeInsets.fromLTRB(12, 12, 12, 0),
        child: MiuixTextField(
          controller: _search,
          label: '搜索单词或备注',
          singleLine: true,
        ),
      ),
      Padding(
        padding: const EdgeInsets.fromLTRB(12, 10, 12, 12),
        child: HxSeg<VocabStatus?>(
          flat: true,
          value: _status,
          onChanged: (v) => setState(() {
            _status = v;
            _limit = _pageSize;
          }),
          options: const [
            (null, '全部'),
            (VocabStatus.isNew, '新词'),
            (VocabStatus.learning, '学习中'),
            (VocabStatus.known, '已掌握'),
          ],
        ),
      ),
      ...list.when(
        loading: () => [
          const Padding(padding: EdgeInsets.symmetric(horizontal: 12), child: Skeleton(height: 220, radius: 22)),
        ],
        error: (e, _) => [
          Padding(
            padding: const EdgeInsets.symmetric(horizontal: 12),
            child: ErrorCard(error: e, onRetry: () => ref.invalidate(vocabListProvider)),
          ),
        ],
        data: (all) {
          if (all.isEmpty) {
            return [
              const Padding(
                padding: EdgeInsets.symmetric(horizontal: 12),
                child: EmptyCard(
                  title: '生词本还是空的',
                  body: '在讲义里选中英文单词，点「查词」，再点「加入生词本」，词会连同所在的句子一起保存。也可以去「词表」里批量加入。',
                ),
              ),
            ];
          }
          if (rows.isEmpty) {
            return const [
              Padding(padding: EdgeInsets.symmetric(horizontal: 12), child: EmptyCard(title: '没有符合条件的词')),
            ];
          }
          final shown = rows.take(_limit).toList();
          return [
            Padding(
              padding: const EdgeInsets.symmetric(horizontal: 12),
              child: HxCard(
                padding: EdgeInsets.zero,
                child: Column(
                  children: [
                    for (var i = 0; i < shown.length; i++) ...[
                      if (i > 0)
                        Padding(
                          padding: const EdgeInsets.symmetric(horizontal: 16),
                          child: Container(height: 0.5, color: h.line),
                        ),
                      _row(shown[i]),
                    ],
                  ],
                ),
              ),
            ),
            if (rows.length > _limit)
              Padding(
                padding: const EdgeInsets.only(top: 12),
                child: Center(
                  child: HxButton(
                    '显示更多（还有 ${rows.length - _limit} 个）',
                    kind: HxButtonKind.ghost,
                    height: 40,
                    onTap: () => setState(() => _limit += _pageSize),
                  ),
                ),
              ),
          ];
        },
      ),
    ];
  }

  Widget _row(VocabItem it) {
    final h = Hx.of(context);
    final act = TextStyle(fontSize: 13, fontWeight: FontWeight.w600, color: h.accentText);
    Widget link(String t, VoidCallback f, {Color? c}) => Pressable(
      onTap: f,
      scale: 0.95,
      semanticLabel: t,
      child: Padding(
        padding: const EdgeInsets.only(right: 18, top: 6, bottom: 2),
        child: Text(t, style: c == null ? act : act.copyWith(color: c)),
      ),
    );
    final (statusTone) = switch (it.status) {
      VocabStatus.known => 'ok',
      VocabStatus.learning => 'accent',
      _ => 'muted',
    };
    return Dismissible(
      key: ValueKey('vocab-${it.word}'),
      // 右滑：标为已掌握；左滑：删除（弹确认）。都不真的把行移走，列表由刷新后的数据更新
      confirmDismiss: (dir) async {
        if (dir == DismissDirection.startToEnd) {
          if (it.status != VocabStatus.known) {
            HapticFeedback.lightImpact();
            _guard(() async => await ref.read(apiProvider).editVocab(it.word, status: VocabStatus.known));
          }
        } else {
          setState(() => _deleting = it);
        }
        return false;
      },
      background: _swipeBg(h, true),
      secondaryBackground: _swipeBg(h, false),
      child: Container(
        color: h.surface,
        padding: const EdgeInsets.fromLTRB(16, 12, 16, 10),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            LookupBuilder(
              word: it.word,
              builder: (context, r, loading) => Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Wrap(
                    spacing: 8,
                    runSpacing: 4,
                    crossAxisAlignment: WrapCrossAlignment.center,
                    children: [
                      Pressable(
                        onTap: () => showWordSheet(
                          context,
                          word: it.word,
                          sentence: it.context,
                          course: it.course,
                          page: it.page,
                        ),
                        semanticLabel: '查看 ${it.word}',
                        child: Text(
                          it.word,
                          style: TextStyle(fontSize: 17, fontWeight: FontWeight.w700, color: h.ink),
                        ),
                      ),
                      if (r?.entry.p != null && r!.entry.p!.isNotEmpty)
                        Text('/${r.entry.p}/', style: TextStyle(fontSize: 12, color: h.sub, fontFamily: h.mono)),
                      StateTag(it.status.label, tone: statusTone),
                    ],
                  ),
                  const SizedBox(height: 3),
                  Text(
                    loading ? '…' : (r == null ? '词典里没有这个词' : (firstMeaning(r.entry).isEmpty ? '（无释义）' : firstMeaning(r.entry))),
                    maxLines: 2,
                    overflow: TextOverflow.ellipsis,
                    style: TextStyle(fontSize: 14, color: loading || r == null ? h.sub : h.ink),
                  ),
                ],
              ),
            ),
            if (it.context != null && it.context!.isNotEmpty)
              Padding(
                padding: const EdgeInsets.only(top: 4),
                child: BoldedText(text: it.context!, word: it.word, style: TextStyle(fontSize: 13, height: 1.5, color: h.sub)),
              ),
            if (it.note != null && it.note!.isNotEmpty)
              Padding(
                padding: const EdgeInsets.only(top: 4),
                child: Text('备注：${it.note}', style: TextStyle(fontSize: 13, color: h.accentText)),
              ),
            if (it.course != null && it.page != null)
              Padding(
                padding: const EdgeInsets.only(top: 4),
                child: Pressable(
                  onTap: () => context.pushPage(LessonPage(slug: it.course!, page: it.page!)),
                  scale: 0.98,
                  semanticLabel: '回到出处',
                  child: Text('出处：${it.course} · ${it.page}', style: TextStyle(fontSize: 12, color: h.sub)),
                ),
              ),
            Row(
              children: [
                link('备注', () {
                  _noteCtl.text = it.note ?? '';
                  setState(() => _editing = it);
                }),
                if (it.status != VocabStatus.known)
                  link(
                    '标为已掌握',
                    () => _guard(() async => await ref.read(apiProvider).editVocab(it.word, status: VocabStatus.known)),
                  ),
                link('删除', () => setState(() => _deleting = it), c: h.badInk),
              ],
            ),
          ],
        ),
      ),
    );
  }

  Widget _swipeBg(Hx h, bool start) => Container(
    color: start ? h.okBg : h.badBg,
    alignment: start ? Alignment.centerLeft : Alignment.centerRight,
    padding: const EdgeInsets.symmetric(horizontal: 20),
    child: Text(
      start ? '已掌握' : '删除',
      style: TextStyle(fontWeight: FontWeight.w700, color: start ? h.okInk : h.badInk),
    ),
  );
}

/* ---------- 共用小件 ---------- */

/// 取一个词的词典条目，取到前 loading = true。同一个词查过就同步给出结果。
class LookupBuilder extends ConsumerStatefulWidget {
  const LookupBuilder({super.key, required this.word, required this.builder});
  final String word;
  final Widget Function(BuildContext, Lookup?, bool loading) builder;

  @override
  ConsumerState<LookupBuilder> createState() => _LookupBuilderState();
}

class _LookupBuilderState extends ConsumerState<LookupBuilder> {
  Lookup? _res;
  bool _loading = true;

  @override
  void initState() {
    super.initState();
    _load();
  }

  @override
  void didUpdateWidget(LookupBuilder old) {
    super.didUpdateWidget(old);
    if (old.word != widget.word) _load();
  }

  void _load() {
    final dict = ref.read(dictProvider);
    final cached = dict.lookupCached(widget.word);
    if (cached != null) {
      _res = cached;
      _loading = false;
      return;
    }
    _res = null;
    _loading = true;
    final w = widget.word;
    void done(Lookup? r) {
      if (mounted && w == widget.word) {
        setState(() {
          _res = r;
          _loading = false;
        });
      }
    }

    // 断网时词典文件取不到：这一行显示「词典里没有这个词」之外的说明太啰嗦，按没查到处理，点开卡片会有完整提示
    dict.lookupMemo(w).then(done, onError: (Object _) => done(null));
  }

  @override
  Widget build(BuildContext context) => widget.builder(context, _res, _loading);
}

/// 语境句子里把词加粗（也认变形：以词干开头的词）
class BoldedText extends StatelessWidget {
  const BoldedText({super.key, required this.text, required this.word, required this.style});
  final String text;
  final String word;
  final TextStyle style;

  @override
  Widget build(BuildContext context) {
    final stem = word.length > 4 ? word.substring(0, word.length - 1) : word;
    final m = RegExp('\\b(${RegExp.escape(stem)}[a-z]*)', caseSensitive: false).firstMatch(text);
    if (m == null) return Text(text, style: style);
    return Text.rich(
      TextSpan(
        style: style,
        children: [
          TextSpan(text: text.substring(0, m.start)),
          TextSpan(
            text: m.group(1),
            style: TextStyle(fontWeight: FontWeight.w700, color: Hx.of(context).ink),
          ),
          TextSpan(text: text.substring(m.end)),
        ],
      ),
    );
  }
}

/* ---------- 复习 ---------- */

const _grades = [(0, '忘了'), (1, '模糊'), (2, '认识'), (3, '太简单')];

class ReviewTab extends ConsumerStatefulWidget {
  const ReviewTab({super.key, required this.onGoLists});
  final VoidCallback onGoLists;

  @override
  ConsumerState<ReviewTab> createState() => _ReviewTabState();
}

class _ReviewTabState extends ConsumerState<ReviewTab> {
  List<VocabItem>? _queue;
  Object? _error;
  bool _free = false;
  int _i = 0;
  bool _shown = false;
  bool _busy = false;
  List<int> _counts = [0, 0, 0, 0];
  final _focus = FocusNode();

  @override
  void initState() {
    super.initState();
    _start(false);
  }

  @override
  void dispose() {
    _focus.dispose();
    super.dispose();
  }

  Future<void> _start(bool free) async {
    setState(() {
      _error = null;
      _queue = null;
    });
    try {
      final api = ref.read(apiProvider);
      final items = free
          ? (await api.vocabList(status: 'learning'))
          : (await api.vocabList(due: true));
      if (!mounted) return;
      setState(() {
        _queue = free ? (items..shuffle(math.Random())).take(20).toList() : items.take(100).toList();
        _free = free;
        _i = 0;
        _shown = false;
        _counts = [0, 0, 0, 0];
      });
    } on ApiException catch (e) {
      if (mounted) setState(() => _error = e);
    }
  }

  Future<void> _grade(int g) async {
    final q = _queue;
    if (q == null || _i >= q.length || _busy) return;
    final container = ProviderScope.containerOf(context);
    final api = ref.read(apiProvider);
    setState(() => _busy = true);
    try {
      await api.reviewVocab(q[_i].word, g);
      refreshVocabIn(container);
      if (!mounted) return;
      setState(() {
        _counts[g]++;
        _i++;
        _shown = false;
      });
    } on ApiException catch (e) {
      if (mounted) showHxToast(context, e.message, error: true);
    } finally {
      if (mounted) setState(() => _busy = false);
    }
  }

  KeyEventResult _onKey(FocusNode _, KeyEvent e) {
    if (e is! KeyDownEvent) return KeyEventResult.ignored;
    // 正在输入文字时（焦点在输入框里）空格和数字是字，不当快捷键
    final focus = FocusManager.instance.primaryFocus;
    final fc = focus?.context;
    if (fc != null && (fc.widget is EditableText || fc.findAncestorWidgetOfExactType<EditableText>() != null)) {
      return KeyEventResult.ignored;
    }
    final q = _queue;
    if (q == null || _i >= q.length) return KeyEventResult.ignored;
    if (!_shown && e.logicalKey == LogicalKeyboardKey.space) {
      setState(() => _shown = true);
      return KeyEventResult.handled;
    }
    if (_shown) {
      final k = e.logicalKey;
      final idx = [
        LogicalKeyboardKey.digit1,
        LogicalKeyboardKey.digit2,
        LogicalKeyboardKey.digit3,
        LogicalKeyboardKey.digit4,
      ].indexOf(k);
      if (idx >= 0) {
        _grade(idx);
        return KeyEventResult.handled;
      }
    }
    return KeyEventResult.ignored;
  }

  @override
  Widget build(BuildContext context) {
    final h = Hx.of(context);
    final q = _queue;
    Widget pad(Widget c) => Padding(padding: const EdgeInsets.symmetric(horizontal: 12), child: c);
    if (_error != null) return pad(ErrorCard(error: _error!, onRetry: () => _start(_free)));
    if (q == null) return pad(const Skeleton(height: 300, radius: 22));
    final today = ref.watch(vocabStatsProvider).valueOrNull?.today ?? 0;

    if (q.isEmpty) {
      return pad(
        EmptyCard(
          title: _free ? '没有可以复习的词' : '现在没有到期要复习的词',
          body: _free ? '学习中的词会在你复习过之后出现在这里。' : '今天已经复习了 $today 个词。到期的词会在这里排队，没有到期时也可以随便复习学习中的词。',
          action: Wrap(
            spacing: 10,
            runSpacing: 8,
            alignment: WrapAlignment.center,
            children: [
              if (!_free) HxButton('随便复习学习中的词', height: 42, onTap: () => _start(true)),
              HxButton('去词表加词', kind: HxButtonKind.ghost, height: 42, onTap: widget.onGoLists),
            ],
          ),
        ),
      );
    }

    if (_i >= q.length) {
      final total = _counts.fold(0, (a, b) => a + b);
      return pad(
        HxCard(
          padding: const EdgeInsets.all(20),
          child: Column(
            children: [
              Text('复习完成', style: TextStyle(fontSize: 20, fontWeight: FontWeight.w700, color: h.ink)),
              const SizedBox(height: 4),
              Text('本轮复习了 $total 个词。', style: TextStyle(fontSize: 13, color: h.sub)),
              const SizedBox(height: 14),
              Row(
                children: [
                  for (final g in _grades) ...[
                    if (g.$1 > 0) const SizedBox(width: 8),
                    Expanded(
                      child: Column(
                        children: [
                          Text('${_counts[g.$1]}', style: TextStyle(fontSize: 20, fontWeight: FontWeight.w700, color: h.ink)),
                          Text(g.$2, style: TextStyle(fontSize: 11, color: h.sub)),
                        ],
                      ),
                    ),
                  ],
                ],
              ),
              const SizedBox(height: 16),
              Wrap(
                spacing: 10,
                runSpacing: 8,
                alignment: WrapAlignment.center,
                children: [
                  HxButton('再看看有没有到期的词', height: 42, onTap: () => _start(false)),
                  HxButton('随便复习', kind: HxButtonKind.ghost, height: 42, onTap: () => _start(true)),
                ],
              ),
            ],
          ),
        ),
      );
    }

    final cur = q[_i];
    return Focus(
      focusNode: _focus,
      autofocus: true,
      onKeyEvent: _onKey,
      child: pad(
        Column(
          crossAxisAlignment: CrossAxisAlignment.stretch,
          children: [
            Row(
              children: [
                Text('${_i + 1} / ${q.length}', style: TextStyle(fontSize: 13, color: h.sub, fontFeatures: kTabular)),
                const SizedBox(width: 12),
                Expanded(child: HxBar(_i / q.length)),
                if (_free) ...[const SizedBox(width: 12), const HxTag('随便复习')],
              ],
            ),
            const SizedBox(height: 12),
            HxCard(
              padding: const EdgeInsets.fromLTRB(18, 22, 18, 18),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.stretch,
                children: [
                  Text(
                    cur.word,
                    textAlign: TextAlign.center,
                    style: TextStyle(fontSize: 32, fontWeight: FontWeight.w700, color: h.ink),
                  ),
                  if (cur.context != null && cur.context!.isNotEmpty)
                    Padding(
                      padding: const EdgeInsets.only(top: 10),
                      child: BoldedText(
                        text: cur.context!,
                        word: cur.word,
                        style: TextStyle(fontSize: 14, height: 1.55, color: h.sub),
                      ),
                    ),
                  const SizedBox(height: 16),
                  if (_shown) ...[
                    WordCard(
                      key: ValueKey(cur.word),
                      word: cur.word,
                      sentence: cur.context,
                      course: cur.course,
                      page: cur.page,
                      showAdd: false,
                    ),
                    if (cur.note != null && cur.note!.isNotEmpty)
                      Padding(
                        padding: const EdgeInsets.only(top: 10),
                        child: Text('备注：${cur.note}', style: TextStyle(fontSize: 13, color: h.accentText)),
                      ),
                  ] else
                    HxButton('显示释义（空格）', expand: true, onTap: () => setState(() => _shown = true)),
                ],
              ),
            ),
            if (_shown) ...[
              const SizedBox(height: 12),
              Row(
                children: [
                  for (final g in _grades) ...[
                    if (g.$1 > 0) const SizedBox(width: 8),
                    Expanded(
                      child: HxButton(
                        '${g.$2} ${g.$1 + 1}',
                        kind: switch (g.$1) {
                          0 => HxButtonKind.ghost,
                          3 => HxButtonKind.soft,
                          2 => HxButtonKind.primary,
                          _ => HxButtonKind.ghost,
                        },
                        height: 46,
                        hPad: 4,
                        enabled: !_busy,
                        onTap: () => _grade(g.$1),
                      ),
                    ),
                  ],
                ],
              ),
            ],
          ],
        ),
      ),
    );
  }
}

/* ---------- 词表 ---------- */

class ListsTab extends ConsumerStatefulWidget {
  const ListsTab({super.key});

  @override
  ConsumerState<ListsTab> createState() => _ListsTabState();
}

class _ListsTabState extends ConsumerState<ListsTab> {
  WordList? _open;

  @override
  Widget build(BuildContext context) {
    final h = Hx.of(context);
    if (_open != null) {
      return WordListView(list: _open!, onBack: () => setState(() => _open = null));
    }
    final lists = ref.watch(wordListsProvider);
    return lists.when(
      loading: () => const Padding(padding: EdgeInsets.symmetric(horizontal: 12), child: Skeleton(height: 200, radius: 22)),
      error: (e, _) => Padding(
        padding: const EdgeInsets.symmetric(horizontal: 12),
        child: ErrorCard(error: e, onRetry: () => ref.invalidate(wordListsProvider)),
      ),
      data: (all) {
        if (all.isEmpty) {
          return const Padding(padding: EdgeInsets.symmetric(horizontal: 12), child: EmptyCard(title: '词表没加载出来', body: '稍后刷新再试一次。'));
        }
        final groups = [
          ('课程词汇', all.where((l) => l.group == 'course').toList()),
          ('考试词汇', all.where((l) => l.group == 'exam').toList()),
        ];
        return Column(
          crossAxisAlignment: CrossAxisAlignment.stretch,
          children: [
            for (final g in groups)
              if (g.$2.isNotEmpty) ...[
                SectionHead(g.$1),
                RowGroup(
                  children: [
                    for (final l in g.$2)
                      ListRow(
                        title: l.title,
                        subtitle: l.desc,
                        trailing: Text('${l.count} 词', style: TextStyle(fontSize: 13, color: h.sub, fontFeatures: kTabular)),
                        onTap: () => setState(() => _open = l),
                      ),
                  ],
                ),
              ],
          ],
        );
      },
    );
  }
}

/// 一张词表的详情
class WordListView extends ConsumerStatefulWidget {
  const WordListView({super.key, required this.list, required this.onBack});
  final WordList list;
  final VoidCallback onBack;

  @override
  ConsumerState<WordListView> createState() => _ListViewState();
}

class _ListViewState extends ConsumerState<WordListView> {
  static const _perPage = 100;
  List<String>? _words;
  Object? _error;
  int _page = 0;
  final _sel = <String>{};
  bool _busy = false;

  @override
  void initState() {
    super.initState();
    _load();
  }

  void _load() {
    setState(() {
      _error = null;
      _words = null;
    });
    ref.read(dictProvider).list(widget.list.id).then((w) {
      if (mounted) setState(() => _words = w);
    }, onError: (Object e) {
      if (mounted) setState(() => _error = e);
    });
  }

  Future<void> _add(List<String> ws) async {
    if (requireLogin(context, ref) || _busy || ws.isEmpty) return;
    final container = ProviderScope.containerOf(context);
    final api = ref.read(apiProvider);
    setState(() => _busy = true);
    try {
      final n = await api.addVocabBulk(ws, source: widget.list.id);
      refreshVocabIn(container);
      if (mounted) {
        setState(_sel.clear);
        showHxToast(context, '已加入 $n 个词');
      }
    } on ApiException catch (e) {
      if (mounted) showHxToast(context, e.message, error: true);
    } finally {
      if (mounted) setState(() => _busy = false);
    }
  }

  @override
  Widget build(BuildContext context) {
    final h = Hx.of(context);
    Widget pad(Widget c) => Padding(padding: const EdgeInsets.symmetric(horizontal: 12), child: c);
    if (_error != null) return pad(ErrorCard(error: _error!, onRetry: _load));
    final words = _words;
    if (words == null) return pad(const Skeleton(height: 300, radius: 22));

    final guest = ref.watch(isGuestProvider);
    final have = ref.watch(vocabWordSetProvider);
    final pages = math.max(1, (words.length / _perPage).ceil());
    final slice = words.skip(_page * _perPage).take(_perPage).toList();
    final free = slice.where((w) => !have.contains(normalizeWord(w))).toList();
    final allSelected = free.isNotEmpty && free.every(_sel.contains);
    final remaining = words.where((w) => !have.contains(normalizeWord(w))).toList();

    return Column(
      crossAxisAlignment: CrossAxisAlignment.stretch,
      children: [
        pad(
          Row(
            children: [
              HxButton('返回词表', kind: HxButtonKind.ghost, height: 36, onTap: widget.onBack),
              const SizedBox(width: 10),
              Expanded(
                child: Text(
                  '${widget.list.title} · ${words.length} 词',
                  maxLines: 1,
                  overflow: TextOverflow.ellipsis,
                  style: TextStyle(fontSize: 15, fontWeight: FontWeight.w600, color: h.ink),
                ),
              ),
            ],
          ),
        ),
        const SizedBox(height: 10),
        pad(
          Row(
            children: [
              Expanded(
                child: HxButton(
                  _sel.isEmpty ? '加入生词本' : '加入生词本（${_sel.length}）',
                  kind: HxButtonKind.soft,
                  height: 42,
                  enabled: !_busy && _sel.isNotEmpty,
                  onTap: () => _add(_sel.toList()),
                ),
              ),
              const SizedBox(width: 10),
              Expanded(
                child: HxButton(
                  guest ? '全部加入' : '全部加入（${remaining.length}）',
                  height: 42,
                  busy: _busy,
                  enabled: guest || remaining.isNotEmpty,
                  onTap: () => _add(remaining),
                ),
              ),
            ],
          ),
        ),
        const SizedBox(height: 10),
        pad(
          HxCard(
            padding: EdgeInsets.zero,
            child: Column(
              children: [
                Pressable(
                  onTap: free.isEmpty
                      ? () {}
                      : () => setState(() {
                          if (allSelected) {
                            _sel.clear();
                          } else {
                            _sel.addAll(free);
                          }
                        }),
                  enabled: free.isNotEmpty,
                  scale: 0.99,
                  semanticLabel: '选中本页未加入的词',
                  child: Padding(
                    padding: const EdgeInsets.symmetric(horizontal: 14, vertical: 8),
                    child: Row(
                      children: [
                        IgnorePointer(child: MiuixCheckbox(value: allSelected, onChanged: (_) {}, enabled: free.isNotEmpty)),
                        const SizedBox(width: 10),
                        Text('选中本页未加入的词', style: TextStyle(fontSize: 13, color: h.sub)),
                      ],
                    ),
                  ),
                ),
                for (final w in slice) _wordRow(w, have.contains(normalizeWord(w))),
              ],
            ),
          ),
        ),
        if (pages > 1) ...[
          const SizedBox(height: 12),
          Row(
            mainAxisAlignment: MainAxisAlignment.center,
            children: [
              HxButton('上一页', kind: HxButtonKind.ghost, height: 36, enabled: _page > 0, onTap: () => setState(() => _page--)),
              Padding(
                padding: const EdgeInsets.symmetric(horizontal: 14),
                child: Text('第 ${_page + 1} / $pages 页', style: TextStyle(fontSize: 13, color: h.sub, fontFeatures: kTabular)),
              ),
              HxButton('下一页', kind: HxButtonKind.ghost, height: 36, enabled: _page < pages - 1, onTap: () => setState(() => _page++)),
            ],
          ),
        ],
      ],
    );
  }

  Widget _wordRow(String w, bool has) {
    final h = Hx.of(context);
    final on = _sel.contains(w);
    return Container(
      decoration: BoxDecoration(border: Border(top: BorderSide(color: h.line, width: 0.5))),
      child: Row(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Pressable(
            onTap: has
                ? () {}
                : () => setState(() {
                    on ? _sel.remove(w) : _sel.add(w);
                  }),
            enabled: !has,
            scale: 0.9,
            semanticLabel: '选择 $w',
            child: Padding(
              padding: const EdgeInsets.fromLTRB(14, 10, 10, 10),
              child: IgnorePointer(child: MiuixCheckbox(value: on, onChanged: (_) {}, enabled: !has)),
            ),
          ),
          Expanded(
            child: Pressable(
              onTap: () => showWordSheet(context, word: w, course: null, page: null),
              scale: 0.99,
              semanticLabel: '查看 $w',
              child: Padding(
                padding: const EdgeInsets.fromLTRB(0, 10, 14, 10),
                child: LookupBuilder(
                  word: w,
                  builder: (context, r, loading) => Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      Wrap(
                        spacing: 8,
                        crossAxisAlignment: WrapCrossAlignment.center,
                        children: [
                          Text(w, style: TextStyle(fontSize: 15, fontWeight: FontWeight.w600, color: h.ink)),
                          if (r?.entry.p != null && r!.entry.p!.isNotEmpty)
                            Text('/${r.entry.p}/', style: TextStyle(fontSize: 12, color: h.sub, fontFamily: h.mono)),
                          if (has) const StateTag('已在生词本', tone: 'ok'),
                        ],
                      ),
                      Text(
                        loading ? '…' : (r == null ? '词典里没有这个词' : firstMeaning(r.entry)),
                        maxLines: 2,
                        overflow: TextOverflow.ellipsis,
                        style: TextStyle(fontSize: 13, color: h.sub),
                      ),
                    ],
                  ),
                ),
              ),
            ),
          ),
        ],
      ),
    );
  }
}
