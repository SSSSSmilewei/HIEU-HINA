import 'package:flutter/widgets.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';

import '../../app/hiana_page.dart';
import '../../app/page_transition.dart';
import '../../app/tokens.dart';
import '../../data/homework.dart';
import '../../data/providers.dart';
import '../../widgets/kit.dart';
import '../../widgets/markdown_view.dart';
import '../../widgets/ui.dart';
import '../auth/guest.dart';
import '../courses/lesson_page.dart' show openHref;
import '../web/web_page.dart';
import 'submission_page.dart';

/// 一份作业：说明和题目列表，标出通过了哪些题。
class HomeworkPage extends ConsumerWidget {
  const HomeworkPage({super.key, required this.brief});
  final HomeworkBrief brief;

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final h = Hx.of(context);
    final data = ref.watch(homeworkProvider(brief.key));
    final solved = ref.watch(homeworkSolvedProvider(brief.key)).valueOrNull ?? const <String>{};
    return HianaPage(
      title: brief.title,
      showBack: true,
      onRefresh: () async {
        ref.invalidate(homeworkSolvedProvider(brief.key));
        await ref.refresh(homeworkProvider(brief.key).future).then((_) {}, onError: (_) {});
      },
      children: data.when(
        loading: () => const [
          Padding(
            padding: EdgeInsets.symmetric(horizontal: 12),
            child: Skeleton(height: 320, radius: 22),
          ),
        ],
        error: (e, _) => [
          Padding(
            padding: const EdgeInsets.symmetric(horizontal: 12),
            child: ErrorCard(error: e, onRetry: () => ref.invalidate(homeworkProvider(brief.key))),
          ),
        ],
        data: (a) => [
          Padding(
            padding: const EdgeInsets.fromLTRB(24, 0, 24, 12),
            child: Text(
              '${brief.version} · 共 ${a.problems.length} 道题${ref.watch(isGuestProvider) ? '' : '，已通过 ${solved.length} 道'}',
              style: TextStyle(fontSize: 14, color: h.sub, fontFeatures: kTabular),
            ),
          ),
          if (a.intro.isNotEmpty)
            Padding(
              padding: const EdgeInsets.fromLTRB(20, 0, 20, 8),
              child: MarkdownView(source: a.intro, onLink: (href) => openHref(context, href)),
            ),
          const SectionHead('题目'),
          RowGroup(
            children: [
              for (final p in a.problems)
                ListRow(
                  title: p.title,
                  subtitle: p.kindLabel,
                  trailing: solved.contains(p.id) ? const StateTag('已通过', tone: 'ok') : null,
                  onTap: () => context.pushPage(ProblemPage(brief: brief, problem: p)),
                ),
            ],
          ),
          if (a.license.isNotEmpty) FootNote(a.license),
        ],
      ),
    );
  }
}

/// 一道题：题面（中文 / 英文）、我的提交记录，写代码跳到网页的作业台。
class ProblemPage extends ConsumerStatefulWidget {
  const ProblemPage({super.key, required this.brief, required this.problem});
  final HomeworkBrief brief;
  final HomeworkProblem problem;

  @override
  ConsumerState<ProblemPage> createState() => _ProblemPageState();
}

class _ProblemPageState extends ConsumerState<ProblemPage> {
  late bool _en = widget.brief.language == 'en' && widget.problem.statementEn.isNotEmpty;

  String get _key => '${widget.brief.key}/${widget.problem.id}';

  void _refresh() {
    ref.invalidate(submissionsProvider(_key));
    ref.invalidate(homeworkSolvedProvider(widget.brief.key));
  }

  Future<void> _write() async {
    if (requireLogin(context, ref)) return;
    final path = '/courses/${widget.brief.course}/hw/${widget.brief.id}';
    await context.pushPage(
      WebPage(title: widget.problem.title, path: '$path/${widget.problem.id}', stayPrefix: path),
    );
    if (mounted) _refresh();
  }

  @override
  Widget build(BuildContext context) {
    final p = widget.problem;
    final guest = ref.watch(isGuestProvider);
    final both = p.statement.isNotEmpty && p.statementEn.isNotEmpty && p.statement != p.statementEn;
    final subs = ref.watch(submissionsProvider(_key));
    return HianaPage(
      title: p.title,
      showBack: true,
      onRefresh: () async => _refresh(),
      children: [
        if (both)
          Padding(
            padding: const EdgeInsets.fromLTRB(12, 0, 12, 12),
            child: HxSeg<bool>(
              options: const [(false, '中文'), (true, '英文')],
              value: _en,
              onChanged: (v) => setState(() => _en = v),
            ),
          ),
        Padding(
          padding: const EdgeInsets.fromLTRB(20, 0, 20, 8),
          child: MarkdownView(
            source: (_en && p.statementEn.isNotEmpty) || p.statement.isEmpty ? p.statementEn : p.statement,
            onLink: (href) => openHref(context, href),
          ),
        ),
        Padding(
          padding: const EdgeInsets.fromLTRB(12, 8, 12, 0),
          child: HxButton('在作业台写代码', expand: true, onTap: _write),
        ),
        const SectionHead('提交记录'),
        if (guest)
          const Padding(
            padding: EdgeInsets.symmetric(horizontal: 12),
            child: EmptyCard(title: '登录后显示你的提交记录'),
          )
        else
          ...subs.when(
            loading: () => const [
              Padding(
                padding: EdgeInsets.symmetric(horizontal: 12),
                child: Skeleton(height: 80, radius: 22),
              ),
            ],
            error: (e, _) => [
              Padding(
                padding: const EdgeInsets.symmetric(horizontal: 12),
                child: ErrorCard(error: e, onRetry: _refresh),
              ),
            ],
            data: (list) => [
              if (list.isEmpty)
                const Padding(
                  padding: EdgeInsets.symmetric(horizontal: 12),
                  child: EmptyCard(title: '还没有提交过', body: '在作业台提交后，这里会列出每次的判题结果。'),
                )
              else
                RowGroup(
                  children: [
                    for (final s in list)
                      ListRow(
                        title: '通过 ${s.passed} / ${s.total} 个用例',
                        subtitle: '${dayTime(s.createdAt)} · ${s.timeMs} 毫秒',
                        trailing: StateTag(verdictText(s.verdict), tone: s.ok ? 'ok' : 'bad'),
                        onTap: () => context.pushPage(SubmissionPage(id: s.id)),
                      ),
                  ],
                ),
            ],
          ),
      ],
    );
  }
}
