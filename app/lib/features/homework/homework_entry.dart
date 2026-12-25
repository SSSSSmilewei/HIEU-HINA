import 'package:flutter/widgets.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';

import '../../app/page_transition.dart';
import '../../app/tokens.dart';
import '../../data/homework.dart';
import '../../data/providers.dart';
import '../../widgets/ui.dart';
import 'homework_page.dart';

/// 这个课程条目对应的 OJ 作业（几个版本）；还没读到时是空的
List<HomeworkBrief> watchHomework(WidgetRef ref, String course, String item) =>
    homeworkOf(ref.watch(homeworkIndexProvider).valueOrNull ?? const [], course, item);

/// 讲义页上的作业入口（对照网页 AssignmentEntry.tsx）：题数、通过数，同一份作业有几个版本时各列一行。
class HomeworkEntry extends ConsumerWidget {
  const HomeworkEntry({super.key, required this.course, required this.item});
  final String course;
  final String item;

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final list = watchHomework(ref, course, item);
    if (list.isEmpty) return const SizedBox.shrink();
    final h = Hx.of(context);
    final guest = ref.watch(isGuestProvider);
    return Padding(
      padding: const EdgeInsets.fromLTRB(12, 0, 12, 12),
      child: HxCard(
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.stretch,
          children: [
            Text(
              '这份作业由判题服务评测',
              style: TextStyle(fontSize: 16, fontWeight: FontWeight.w700, color: h.ink),
            ),
            const SizedBox(height: 6),
            Text(
              '在这里查看题目、提交记录和判题结果；写代码请在网页的作业台完成。${list.length > 1 ? '这份作业有几个版本，题目不完全一样，任选一个完成即可。' : ''}',
              style: TextStyle(fontSize: 14, height: 1.6, color: h.sub),
            ),
            for (final a in list) ...[
              const SizedBox(height: 12),
              Row(
                children: [
                  Expanded(
                    child: Text(
                      [
                        if (list.length > 1) a.version,
                        '共 ${a.problems} 道题${guest ? '' : '，已通过 ${ref.watch(homeworkSolvedProvider(a.key)).valueOrNull?.length ?? 0} 道'}',
                      ].join('\n'),
                      style: TextStyle(fontSize: 14, height: 1.5, color: h.ink, fontFeatures: kTabular),
                    ),
                  ),
                  const SizedBox(width: 10),
                  HxButton(
                    '查看作业',
                    kind: a == list.first ? HxButtonKind.primary : HxButtonKind.soft,
                    height: 40,
                    onTap: () => context.pushPage(HomeworkPage(brief: a)),
                  ),
                ],
              ),
            ],
          ],
        ),
      ),
    );
  }
}
