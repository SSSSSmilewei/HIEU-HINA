import 'dart:async';

import 'package:flutter/services.dart';
import 'package:flutter/widgets.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';

import '../../app/hiana_page.dart';
import '../../app/tokens.dart';
import '../../data/api_client.dart';
import '../../data/exam.dart';
import '../../data/providers.dart';
import '../../widgets/kit.dart';
import '../../widgets/markdown_view.dart';
import '../../widgets/ui.dart';
import '../auth/guest.dart';
import '../courses/lesson_page.dart' show openHref;
import 'exam_question.dart';

enum _Save {
  saved('已保存'),
  dirty('未保存'),
  saving('保存中'),
  failed('保存失败，稍后自动重试');

  const _Save(this.label);
  final String label;
}

/// 限时测验（对照网页 ExamPage.tsx）：开考前只有说明；开考后按服务器给的截止时间倒计时，
/// 停手两秒自动保存，到时自动交卷；交卷后显示每题得分、标准答案和讲解。
class ExamPage extends ConsumerStatefulWidget {
  const ExamPage({super.key, required this.id});
  final String id;

  @override
  ConsumerState<ExamPage> createState() => _ExamPageState();
}

class _ExamPageState extends ConsumerState<ExamPage> with WidgetsBindingObserver {
  final _scroll = ScrollController();
  final _left = ValueNotifier<int>(0);
  final _saved = ValueNotifier<_Save>(_Save.saved);
  final _fields = <String, TextEditingController>{};
  late final ExamApi _api = ref.read(examApiProvider);

  ExamMeta? _meta;
  List<ExamSection> _paper = const [];
  ExamAttempt? _attempt;
  Map<String, Object?> _answers = {};
  Object? _loadError;
  String? _error;
  bool _busy = false;
  bool _askSubmit = false;
  bool _askLeave = false;

  /// 服务器时间减本机时间
  int _skew = 0;
  int _autoRetryAt = 0;
  Timer? _tick;
  Timer? _debounce;

  bool get _active => _attempt?.active ?? false;

  @override
  void initState() {
    super.initState();
    WidgetsBinding.instance.addObserver(this);
    _load();
  }

  @override
  void dispose() {
    WidgetsBinding.instance.removeObserver(this);
    _tick?.cancel();
    if (_debounce?.isActive ?? false) {
      _debounce!.cancel();
      final a = _attempt;
      // 离开页面时把还没存的作答发出去；测验继续计时，回来接着做
      if (a != null && a.active) _api.save(widget.id, a.id, _answers).catchError((_) {});
    }
    for (final c in _fields.values) {
      c.dispose();
    }
    _scroll.dispose();
    _left.dispose();
    _saved.dispose();
    super.dispose();
  }

  @override
  void didChangeAppLifecycleState(AppLifecycleState state) {
    // 切到后台前先存一次，手机可能随时结束程序
    if (state == AppLifecycleState.paused && _saved.value == _Save.dirty) _saveNow();
    if (state == AppLifecycleState.resumed) _onTick();
  }

  void _apply(ExamState s) {
    setState(() {
      _meta = s.meta ?? _meta;
      _paper = s.paper;
      _attempt = s.attempt;
      _error = null;
      final a = s.attempt;
      if (a != null) {
        _skew = a.now - DateTime.now().millisecondsSinceEpoch;
        _answers = {...a.answers};
        for (final MapEntry(:key, :value) in _fields.entries) {
          final v = _answers[key];
          value.text = v is String ? v : '';
        }
      }
    });
    _saved.value = _Save.saved;
    _debounce?.cancel();
    _tick?.cancel();
    if (_active) {
      _onTick();
      _tick = Timer.periodic(const Duration(seconds: 1), (_) => _onTick());
    }
  }

  Future<void> _load() async {
    setState(() => _loadError = null);
    try {
      final s = await _api.open(widget.id);
      if (mounted) _apply(s);
    } on ApiException catch (e) {
      if (mounted) setState(() => _loadError = e);
    }
  }

  void _onTick() {
    final a = _attempt;
    if (a == null || !a.active) return;
    final now = DateTime.now().millisecondsSinceEpoch;
    final left = a.deadline - (now + _skew);
    _left.value = left;
    if (left <= 0 && now >= _autoRetryAt) {
      _autoRetryAt = now + 5000; // 交卷没成功时每 5 秒再试一次
      _submit();
    }
  }

  void _set(String id, Object? value) {
    if (!_active) return;
    // 文字题的内容在输入框自己手里，不用重画整页
    if (value is String) {
      _answers[id] = value;
    } else {
      setState(() => _answers[id] = value);
    }
    _saved.value = _Save.dirty;
    _debounce?.cancel();
    _debounce = Timer(const Duration(seconds: 2), _saveNow);
  }

  Future<void> _saveNow() async {
    _debounce?.cancel();
    final a = _attempt;
    if (a == null || !a.active) return;
    _saved.value = _Save.saving;
    var ok = true;
    try {
      await _api.save(widget.id, a.id, {..._answers});
    } on ApiException {
      ok = false;
    }
    // 存的过程中又改了：状态已经回到「未保存」，等下一次
    if (!mounted || _saved.value != _Save.saving) return;
    _saved.value = ok ? _Save.saved : _Save.failed;
    if (!ok && _active) _debounce = Timer(const Duration(seconds: 10), _saveNow);
  }

  Future<void> _start() async {
    if (requireLogin(context, ref) || _busy) return;
    setState(() {
      _busy = true;
      _error = null;
    });
    try {
      final s = await _api.start(widget.id);
      if (!mounted) return;
      HapticFeedback.mediumImpact();
      _apply(s);
      _toTop();
    } on ApiException catch (e) {
      if (mounted) setState(() => _error = e.message);
    } finally {
      if (mounted) setState(() => _busy = false);
    }
  }

  Future<void> _submit() async {
    final a = _attempt;
    if (a == null || !a.active || _busy) return;
    _debounce?.cancel();
    setState(() {
      _busy = true;
      _askSubmit = false;
      _askLeave = false;
    });
    try {
      final s = await _api.submit(widget.id, a.id, {..._answers});
      if (!mounted) return;
      _apply(s);
      ref.invalidate(examsProvider);
      _toTop();
    } on ApiException catch (e) {
      if (!mounted) return;
      setState(() => _error = e.message);
      if (e.status == 409) {
        await _load(); // 已经在别处交过卷了
      } else {
        _saved.value = _Save.dirty;
        _debounce = Timer(const Duration(seconds: 10), _saveNow);
      }
    } finally {
      if (mounted) setState(() => _busy = false);
    }
  }

  void _toTop() => WidgetsBinding.instance.addPostFrameCallback((_) {
    if (_scroll.hasClients) _scroll.jumpTo(0);
  });

  TextEditingController _field(ExamQuestion q) => _fields.putIfAbsent(q.id, () {
    final v = _answers[q.id];
    return TextEditingController(text: v is String ? v : q.starter);
  });

  int get _answered => _paper
      .expand((s) => s.questions)
      .where((q) => switch (_answers[q.id]) {
        final String s => s.trim().isNotEmpty,
        final List<Object?> l => l.isNotEmpty,
        final v => v != null,
      })
      .length;

  @override
  Widget build(BuildContext context) {
    final meta = _meta;
    final count = _paper.fold(0, (n, s) => n + s.questions.length);
    void link(String href) => openHref(context, href);
    return PopScope(
      canPop: !_active,
      onPopInvokedWithResult: (didPop, _) {
        if (!didPop) setState(() => _askLeave = true);
      },
      child: HianaPage(
        title: '限时测验',
        showBack: true,
        controller: _scroll,
        overlays: [
          if (_active)
            Positioned(
              left: 12,
              right: 12,
              bottom: MediaQuery.paddingOf(context).bottom + 12,
              child: _TimerBar(left: _left, saved: _saved, busy: _busy, onSubmit: () => setState(() => _askSubmit = true)),
            ),
          ConfirmDialog(
            show: _askSubmit,
            title: '确定交卷？',
            summary: _answered < count ? '还有 ${count - _answered} 道题没有作答。交卷后不能再改。' : '交卷后不能再改。',
            okText: '交卷',
            onCancel: () => setState(() => _askSubmit = false),
            onOk: _submit,
          ),
          ConfirmDialog(
            show: _askLeave,
            title: '离开测验页面？',
            summary: '测验还在计时，离开页面不会暂停。已作答的内容会保存，回来可以接着做。',
            okText: '离开',
            onCancel: () => setState(() => _askLeave = false),
            onOk: () => Navigator.of(context).pop(),
          ),
        ],
        children: [
          if (meta == null)
            Padding(
              padding: const EdgeInsets.symmetric(horizontal: 12),
              child: _loadError == null
                  ? const Skeleton(height: 320, radius: 22)
                  : ErrorCard(error: _loadError!, onRetry: _load),
            )
          else ...[
            // 测验名称较长，大标题放不下，另起一行写全
            Padding(
              padding: const EdgeInsets.fromLTRB(24, 0, 24, 12),
              child: Text(
                meta.title,
                style: TextStyle(fontSize: 15, height: 1.5, color: Hx.of(context).sub),
              ),
            ),
            if (_error != null) _Notice(_error!),
            if (_attempt case final a? when !a.active && a.score != null) ...[
              _Result(a: a, meta: meta, busy: _busy, onAgain: _start),
              if (meta.certificate && a.passed) _Certificate(a: a, meta: meta),
            ],
            if (_paper.isEmpty && !_active) _Intro(meta: meta, busy: _busy, onStart: _start, onLink: link),
            for (final s in _paper) ...[
              if (s.title.isNotEmpty) SectionHead(s.title),
              if (s.intro.isNotEmpty)
                Padding(
                  padding: const EdgeInsets.fromLTRB(20, 0, 20, 12),
                  child: MarkdownView(source: s.intro, onLink: link),
                ),
              for (final q in s.questions)
                ExamQuestionCard(
                  key: ValueKey('${_attempt?.id}/${q.id}'),
                  q: q,
                  value: _answers[q.id],
                  field: q.type == 'text' || q.type == 'code' ? _field(q) : null,
                  active: _active,
                  result: _attempt?.detail[q.id],
                  onChanged: (v) => _set(q.id, v),
                  onLink: link,
                ),
            ],
            // 最后一题要能滚到计时条上方
            if (_active) const SizedBox(height: 88),
          ],
        ],
      ),
    );
  }
}

/// 剩余时间，用时和分秒：「1:05:09」「4:32」
String clockText(int ms) {
  final s = ms <= 0 ? 0 : ms ~/ 1000;
  String two(int n) => n.toString().padLeft(2, '0');
  final h = s ~/ 3600;
  return h > 0 ? '$h:${two(s % 3600 ~/ 60)}:${two(s % 60)}' : '${s ~/ 60}:${two(s % 60)}';
}

/// 底部的计时条：剩余时间（最后五分钟变红）、保存状态、交卷
class _TimerBar extends StatelessWidget {
  const _TimerBar({required this.left, required this.saved, required this.busy, required this.onSubmit});
  final ValueNotifier<int> left;
  final ValueNotifier<_Save> saved;
  final bool busy;
  final VoidCallback onSubmit;

  @override
  Widget build(BuildContext context) {
    final h = Hx.of(context);
    return Glass(
      strong: true,
      padding: const EdgeInsets.fromLTRB(18, 10, 10, 10),
      child: Row(
        children: [
          Expanded(
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              mainAxisSize: MainAxisSize.min,
              children: [
                ValueListenableBuilder(
                  valueListenable: left,
                  builder: (_, ms, _) => Text(
                    clockText(ms),
                    semanticsLabel: '剩余时间 ${clockText(ms)}',
                    style: TextStyle(
                      fontSize: 22,
                      height: 1.2,
                      fontWeight: FontWeight.w700,
                      color: ms < 5 * 60000 ? h.badInk : h.ink,
                      fontFeatures: kTabular,
                    ),
                  ),
                ),
                ValueListenableBuilder(
                  valueListenable: saved,
                  builder: (_, s, _) => Text(
                    s.label,
                    style: TextStyle(fontSize: 12, color: s == _Save.failed ? h.badInk : h.sub),
                  ),
                ),
              ],
            ),
          ),
          HxButton('交卷', height: 44, busy: busy, onTap: onSubmit),
        ],
      ),
    );
  }
}

class _Intro extends ConsumerWidget {
  const _Intro({required this.meta, required this.busy, required this.onStart, required this.onLink});
  final ExamMeta meta;
  final bool busy;
  final VoidCallback onStart;
  final ValueChanged<String> onLink;

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final h = Hx.of(context);
    return Padding(
      padding: const EdgeInsets.symmetric(horizontal: 12),
      child: HxCard(
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.stretch,
          children: [
            Wrap(
              spacing: 8,
              runSpacing: 8,
              children: [
                HxTag('限时 ${meta.minutes} 分钟'),
                HxTag('${meta.questions} 道题，共 ${scoreText(meta.total)} 分'),
                HxTag('及格线 ${(meta.pass * 100).round()}%'),
              ],
            ),
            const SizedBox(height: 14),
            MarkdownView(source: meta.intro, onLink: onLink),
            const SizedBox(height: 16),
            HxButton(
              ref.watch(isGuestProvider) ? '登录后开始' : '开始测验（开始后计时）',
              expand: true,
              busy: busy,
              onTap: onStart,
            ),
            const SizedBox(height: 14),
            Text(
              [meta.source, meta.license].where((s) => s.isNotEmpty).join('\n'),
              style: TextStyle(fontSize: 12, height: 1.6, color: h.sub),
            ),
          ],
        ),
      ),
    );
  }
}

class _Result extends StatelessWidget {
  const _Result({required this.a, required this.meta, required this.busy, required this.onAgain});
  final ExamAttempt a;
  final ExamMeta meta;
  final bool busy;
  final VoidCallback onAgain;

  @override
  Widget build(BuildContext context) {
    final h = Hx.of(context);
    return Padding(
      padding: const EdgeInsets.fromLTRB(12, 0, 12, 12),
      child: HxCard(
        child: Row(
          children: [
            Expanded(
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Text.rich(
                    TextSpan(
                      text: scoreText(a.score!),
                      children: [
                        TextSpan(
                          text: ' / ${scoreText(a.maxScore ?? meta.total)}',
                          style: TextStyle(fontSize: 18, color: h.sub),
                        ),
                      ],
                    ),
                    style: TextStyle(
                      fontSize: 34,
                      height: 1.2,
                      fontWeight: FontWeight.w700,
                      color: h.ink,
                      fontFeatures: kTabular,
                    ),
                  ),
                  const SizedBox(height: 6),
                  Row(
                    children: [
                      StateTag(a.passed ? '及格' : '未及格', tone: a.passed ? 'ok' : 'bad'),
                      const SizedBox(width: 8),
                      Text('及格线 ${(meta.pass * 100).round()}%', style: TextStyle(fontSize: 13, color: h.sub)),
                    ],
                  ),
                ],
              ),
            ),
            HxButton('再考一次', kind: HxButtonKind.soft, height: 42, busy: busy, onTap: onAgain),
          ],
        ),
      ),
    );
  }
}

class _Certificate extends ConsumerWidget {
  const _Certificate({required this.a, required this.meta});
  final ExamAttempt a;
  final ExamMeta meta;

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final h = Hx.of(context);
    final name = ref.watch(sessionProvider).valueOrNull?.member?.name ?? '';
    return Padding(
      padding: const EdgeInsets.fromLTRB(12, 0, 12, 12),
      child: HxCard(
        color: h.tint,
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Text(
              '海纳协会 · 课程完成凭证',
              style: TextStyle(fontSize: 13, fontWeight: FontWeight.w600, color: h.accentText),
            ),
            const SizedBox(height: 8),
            Text(
              '$name 通过了「${meta.title}」',
              style: TextStyle(fontSize: 16, height: 1.5, fontWeight: FontWeight.w600, color: h.ink),
            ),
            const SizedBox(height: 4),
            Text(
              '成绩 ${scoreText(a.score!)} / ${scoreText(a.maxScore ?? meta.total)} · ${dayTime(a.submittedAt!)}。已记入协会完成凭证，打印版请在网页中打开。',
              style: TextStyle(fontSize: 13, height: 1.6, color: h.sub),
            ),
          ],
        ),
      ),
    );
  }
}

class _Notice extends StatelessWidget {
  const _Notice(this.text);
  final String text;

  @override
  Widget build(BuildContext context) {
    final h = Hx.of(context);
    return Padding(
      padding: const EdgeInsets.fromLTRB(12, 0, 12, 12),
      child: Container(
        padding: const EdgeInsets.symmetric(horizontal: 14, vertical: 10),
        decoration: BoxDecoration(color: h.badBg, borderRadius: BorderRadius.circular(14)),
        child: Text(text, style: TextStyle(fontSize: 14, height: 1.5, color: h.badInk)),
      ),
    );
  }
}
