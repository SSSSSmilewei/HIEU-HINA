/// 查词卡片：从讲义、笔记、词库任何地方点一个英文词都弹这个底部卡片。
/// 规则和网页端 src/client/components/WordCard.tsx 一致（变形还原、标签、变形表、加入生词本）。
library;

import 'package:flutter/widgets.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:url_launcher/url_launcher.dart';

import '../../app/miuix_root.dart' show MaterialSurface;
import '../../app/tokens.dart';
import '../../data/api_client.dart';
import '../../data/dict.dart';
import '../../data/providers.dart';
import '../../data/vocab.dart';
import '../../widgets/hx_icons.dart';
import '../../widgets/ui.dart';
import '../auth/guest.dart';

export '../../data/dict.dart' show isLookupable;

/// 弹出查词卡片。[sentence] 是单词所在的句子（加生词时存作语境），[course] / [page] 是出处。
Future<void> showWordSheet(
  BuildContext context, {
  required String word,
  String? sentence,
  String? course,
  String? page,
}) {
  return showGeneralDialog<void>(
    context: context,
    barrierDismissible: true,
    barrierLabel: '关闭查词卡片',
    barrierColor: const Color(0x66000000),
    transitionDuration: const Duration(milliseconds: 280),
    pageBuilder: (ctx, _, _) => _SheetFrame(
      child: WordCard(
        word: word,
        sentence: sentence,
        course: course,
        page: page,
        onClose: () => Navigator.of(ctx).maybePop(),
      ),
    ),
    transitionBuilder: (ctx, anim, _, child) {
      final curve = CurvedAnimation(parent: anim, curve: HxMotion.ease, reverseCurve: HxMotion.easeIn);
      return FadeTransition(
        opacity: curve,
        child: SlideTransition(
          position: Tween(begin: const Offset(0, 0.12), end: Offset.zero).animate(curve),
          child: child,
        ),
      );
    },
  );
}

/// 贴底的卡片壳：手机上占满宽度，宽屏居中限宽。
class _SheetFrame extends StatelessWidget {
  const _SheetFrame({required this.child});
  final Widget child;

  @override
  Widget build(BuildContext context) {
    final h = Hx.of(context);
    final mq = MediaQuery.of(context);
    return Align(
      alignment: Alignment.bottomCenter,
      child: ConstrainedBox(
        constraints: BoxConstraints(maxWidth: 560, maxHeight: mq.size.height * 0.82),
        child: DecoratedBox(
          decoration: BoxDecoration(
            color: h.bg,
            borderRadius: const BorderRadius.vertical(top: Radius.circular(26)),
            border: Border.all(color: h.line),
          ),
          child: MaterialSurface(
            child: SingleChildScrollView(
              padding: EdgeInsets.fromLTRB(20, 18, 20, 20 + mq.padding.bottom),
              child: child,
            ),
          ),
        ),
      ),
    );
  }
}

/// 查词卡片本体：不假设自己放在哪里（底部卡片、词库页都能用）。
class WordCard extends ConsumerStatefulWidget {
  const WordCard({
    super.key,
    required this.word,
    this.sentence,
    this.course,
    this.page,
    this.onClose,
    this.showAdd = true,
  });
  final String word;
  final String? sentence;
  final String? course;
  final String? page;
  final VoidCallback? onClose;

  /// false：不显示「加入生词本」（复习卡片里，词本来就在生词本里）
  final bool showAdd;

  @override
  ConsumerState<WordCard> createState() => _WordCardState();
}

class _WordCardState extends ConsumerState<WordCard> {
  late String _word = widget.word;
  Future<Lookup?>? _future;
  bool _showDef = false;
  bool _busy = false;

  @override
  void initState() {
    super.initState();
    _load();
  }

  void _load() {
    _showDef = false;
    _future = ref.read(dictProvider).lookup(_word);
  }

  void _jump(String w) => setState(() {
    _word = w;
    _load();
  });

  Future<void> _save(String key) async {
    if (requireLogin(context, ref) || _busy) return;
    final api = ref.read(apiProvider);
    final container = ProviderScope.containerOf(context); // 卡片可能在请求返回前就被关掉
    setState(() => _busy = true);
    try {
      await api.addVocab(
        key,
        context: widget.sentence,
        course: widget.course,
        page: widget.page,
      );
      refreshVocabIn(container);
      if (mounted) showHxToast(context, '已加入生词本');
    } on ApiException catch (e) {
      if (mounted) showHxToast(context, e.message, error: true);
    } finally {
      if (mounted) setState(() => _busy = false);
    }
  }

  @override
  Widget build(BuildContext context) {
    final saved = ref.watch(vocabWordSetProvider);
    return FutureBuilder<Lookup?>(
      future: _future,
      builder: (context, snap) {
        if (snap.connectionState != ConnectionState.done) {
          return const Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Skeleton(height: 28, width: 160),
              SizedBox(height: 10),
              Skeleton(height: 16, width: 110),
              SizedBox(height: 14),
              Skeleton(height: 60),
            ],
          );
        }
        if (snap.hasError) return _failed(snap.error!);
        final res = snap.data;
        if (res == null) return _notFound(saved);
        return _found(res, saved);
      },
    );
  }

  Widget _close() => widget.onClose == null
      ? const SizedBox.shrink()
      : Pressable(
          onTap: widget.onClose!,
          scale: 0.9,
          semanticLabel: '关闭',
          child: Container(
            width: 32,
            height: 32,
            decoration: BoxDecoration(color: Hx.of(context).well, shape: BoxShape.circle),
            child: Center(child: HxIconView(HxIcon.close, size: 14, color: Hx.of(context).ink, stroke: 2)),
          ),
        );

  Widget _link(String text, VoidCallback onTap) => Pressable(
    onTap: onTap,
    scale: 0.96,
    semanticLabel: text,
    child: Text(
      text,
      style: TextStyle(color: Hx.of(context).accentText, fontSize: 14, fontWeight: FontWeight.w600),
    ),
  );

  Widget _addButton(String key, Set<String> saved) {
    final has = saved.contains(key);
    return HxButton(
      has ? '已在生词本' : '加入生词本',
      icon: has ? HxIcon.check : HxIcon.plus,
      kind: has ? HxButtonKind.soft : HxButtonKind.primary,
      height: 44,
      expand: true,
      enabled: !has,
      busy: _busy,
      onTap: () => _save(key),
    );
  }

  /// 取词典文件失败（断网等）：说清楚原因，给「再试一次」，不说成「词典里没有这个词」
  Widget _failed(Object error) {
    final h = Hx.of(context);
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Row(
          children: [
            Expanded(
              child: Text(
                normalizeWord(_word).isEmpty ? _word : normalizeWord(_word),
                style: TextStyle(fontSize: 24, fontWeight: FontWeight.w700, color: h.ink),
              ),
            ),
            _close(),
          ],
        ),
        const SizedBox(height: 8),
        Text(friendlyError(error), style: TextStyle(fontSize: 14, color: h.sub)),
        const SizedBox(height: 12),
        HxButton('再试一次', kind: HxButtonKind.ghost, height: 40, onTap: () => setState(_load)),
      ],
    );
  }

  Widget _notFound(Set<String> saved) {
    final h = Hx.of(context);
    final shown = normalizeWord(_word).isEmpty ? _word : normalizeWord(_word);
    final q = Uri.encodeComponent(shown);
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Row(
          children: [
            Expanded(
              child: Text(shown, style: TextStyle(fontSize: 24, fontWeight: FontWeight.w700, color: h.ink)),
            ),
            _close(),
          ],
        ),
        const SizedBox(height: 8),
        Text('词典里没有这个词。', style: TextStyle(fontSize: 14, color: h.sub)),
        const SizedBox(height: 12),
        Wrap(
          spacing: 10,
          runSpacing: 8,
          children: [
            HxButton(
              '有道词典',
              kind: HxButtonKind.ghost,
              height: 38,
              icon: HxIcon.external,
              onTap: () => launchUrl(
                Uri.parse('https://www.youdao.com/result?word=$q&lang=en'),
                mode: LaunchMode.externalApplication,
              ),
            ),
            HxButton(
              '剑桥词典',
              kind: HxButtonKind.ghost,
              height: 38,
              icon: HxIcon.external,
              onTap: () => launchUrl(
                Uri.parse('https://dictionary.cambridge.org/dictionary/english-chinese-simplified/$q'),
                mode: LaunchMode.externalApplication,
              ),
            ),
          ],
        ),
        if (normalizeWord(_word).isNotEmpty) ...[
          const SizedBox(height: 14),
          _addButton(normalizeWord(_word), saved),
        ],
      ],
    );
  }

  Widget _found(Lookup res, Set<String> saved) {
    final h = Hx.of(context);
    final e = res.entry;
    final lemma = lemmaOf(e);
    final rank = rankLabel(e.r);
    final tags = tagLabels(e.g);
    final forms = parseForms(e.x);
    final trans = splitTranslation(e.t);
    final defs = (e.d ?? '').split('\n').map((s) => s.trim()).where((s) => s.isNotEmpty).toList();
    final note = res.formNote ?? (lemma != null ? '${e.w} 是 ${lemma.lemma} 的${lemma.label}' : null);
    final key = normalizeWord(e.w);
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Row(
          children: [
            Expanded(
              child: Text(
                e.w,
                style: TextStyle(fontSize: 26, fontWeight: FontWeight.w700, color: h.ink, height: 1.2),
              ),
            ),
            _close(),
          ],
        ),
        if (e.p != null || rank != null || tags.isNotEmpty) ...[
          const SizedBox(height: 8),
          Wrap(
            spacing: 8,
            runSpacing: 6,
            crossAxisAlignment: WrapCrossAlignment.center,
            children: [
              if (e.p != null && e.p!.isNotEmpty)
                Text('/${e.p}/', style: TextStyle(fontSize: 14, color: h.sub, fontFamily: h.mono)),
              if (rank != null) HxTag(rank),
              for (final t in tags) HxTag(t, bg: h.tint, fg: h.accentText),
            ],
          ),
        ],
        if (note != null) ...[
          const SizedBox(height: 10),
          Wrap(
            spacing: 10,
            crossAxisAlignment: WrapCrossAlignment.center,
            children: [
              Text(note, style: TextStyle(fontSize: 13, color: h.sub)),
              if (lemma != null) _link('查看 ${lemma.lemma}', () => _jump(lemma.lemma)),
            ],
          ),
        ],
        const SizedBox(height: 12),
        for (final t in trans)
          Padding(
            padding: const EdgeInsets.only(bottom: 4),
            child: Row(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                if (t.pos.isNotEmpty)
                  SizedBox(
                    width: 46,
                    child: Text(
                      t.pos,
                      style: TextStyle(fontSize: 14, color: h.accentText, fontStyle: FontStyle.italic, height: 1.5),
                    ),
                  ),
                Expanded(child: Text(t.text, style: TextStyle(fontSize: 15, color: h.ink, height: 1.5))),
              ],
            ),
          ),
        if (defs.isNotEmpty) ...[
          const SizedBox(height: 6),
          _link(_showDef ? '收起英文释义' : '英文释义', () => setState(() => _showDef = !_showDef)),
          if (_showDef)
            Padding(
              padding: const EdgeInsets.only(top: 6),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  for (final d in defs)
                    Padding(
                      padding: const EdgeInsets.only(bottom: 4),
                      child: Text(d, style: TextStyle(fontSize: 13, color: h.sub, height: 1.5)),
                    ),
                ],
              ),
            ),
        ],
        if (forms.isNotEmpty) ...[
          const SizedBox(height: 10),
          Wrap(
            spacing: 14,
            runSpacing: 4,
            children: [
              for (final f in forms)
                Row(
                  mainAxisSize: MainAxisSize.min,
                  children: [
                    Text('${f.label} ', style: TextStyle(fontSize: 12, color: h.sub)),
                    _link(f.word, () => _jump(f.word)),
                  ],
                ),
            ],
          ),
        ],
        if (widget.showAdd) ...[
          const SizedBox(height: 16),
          _addButton(key, saved),
        ],
      ],
    );
  }
}
